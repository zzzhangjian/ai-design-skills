#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""design-evolution 每日增量自进化工具。

命令:
  sources                                列出来源与抓取状态
  fetch   [--source ID] [--limit N] [--dry-run]
                                         抓取 RSS / Atom / sitemap / JSON 源，新条目写入 data/inbox.csv
  add     --source ID --title T --url U [--summary S] [--tags a,b] [--kind K] [--date D]
                                         把 agent 浏览到的条目写入 inbox（URL 重复则拒绝）
  promote --no N --domain D --keywords "a, b" [--category C] [--stack] [--techniques] [--description]
          [--install] [--trigger] [--access] [--why] [--style] [--prompt] [--variant] [--chart-type]
                                         把 inbox 条目提炼进领域目录，并把 inbox 行标为 curated
  learn   --pattern P --why W [--source ID] [--url U] [--category C] [--keywords "a, b"]
                                         记录一条设计经验到 data/playbook.csv 与日志
  random  [--domain D] [--source ID] [--limit N]
                                         随机抽取条目（设计前热身）
  stats                                   各目录条数、inbox 待提炼数、近 7 天新增、来源状态
  summary                                 重新生成 data/catalog-summary.json
  journal [--lines N] [--note TEXT] [--date D]
                                         查看最近 N 行 / 回看某日记录（--date）/ 追加 data/journal.md

退出码: 0 成功（部分来源抓取失败会在输出里列出）；1 参数或写入错误。
仅依赖 Python 3.8+ 标准库。
"""
import argparse
import datetime as dt
import html
import json
import os
import random
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from xml.etree import ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402

DATA_DIR = core.DATA_DIR
SOURCES_FILE = os.path.join(core.SKILL_DIR, 'sources.json')
STATE_FILE = os.path.join(DATA_DIR, 'state.json')
JOURNAL_FILE = os.path.join(DATA_DIR, 'journal.md')
SUMMARY_FILE = os.path.join(DATA_DIR, 'catalog-summary.json')
BASELINE_DIR = os.path.join(DATA_DIR, 'baselines')
UA = 'Mozilla/5.0 (compatible; design-evolution/1.0; +local design knowledge updater)'
SITEMAP_WINDOW_DAYS = 7  # sitemap 条目只收录 lastmod 在此天数内的


# ---------- 基础 ----------

def now_iso():
    return dt.datetime.now().replace(microsecond=0).isoformat(timespec='seconds')


def load_sources():
    return core.read_json(SOURCES_FILE, {'version': 1, 'sources': []})


def load_state():
    return core.read_json(STATE_FILE, {'per_source': {}})


def strip_html(text):
    text = html.unescape(re.sub(r'<[^>]+>', ' ', text or ''))
    return re.sub(r'\s+', ' ', text).strip()


def title_from_url(url):
    path = urllib.parse.urlsplit(url or '').path.rstrip('/')
    seg = path.split('/')[-1] if path else (url or '')
    seg = re.sub(r'[-_]+', ' ', seg).strip()
    return seg[:80] or url


def parse_date(value):
    value = (value or '').strip()
    if not value:
        return None
    for fmt in ('%Y-%m-%dT%H:%M:%S%z', '%Y-%m-%dT%H:%M:%S.%f%z', '%Y-%m-%dT%H:%M:%SZ', '%Y-%m-%d',
                '%a, %d %b %Y %H:%M:%S %z', '%a, %d %b %Y %H:%M:%S %Z', '%d %b %Y %H:%M:%S %z'):
        try:
            return dt.datetime.strptime(value, fmt).replace(tzinfo=None)
        except ValueError:
            continue
    return None


# ---------- 抓取与解析 ----------

def http_get(url, timeout=20):
    req = urllib.request.Request(url, headers={
        'User-Agent': UA,
        'Accept': 'application/rss+xml, application/atom+xml, application/xml, text/xml, '
                  'application/json, text/html;q=0.8, */*;q=0.5'})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode('utf-8', errors='replace')


def _entry(title, url, summary, date):
    url = (url or '').strip()
    return {'title': strip_html(title) or title_from_url(url), 'url': url,
            'summary': strip_html(summary), 'date': (date or '').strip()}


def parse_feed(text):
    """解析 RSS 2.0 / Atom / sitemap / sitemapindex，返回 (kind, entries)。"""
    root = ET.fromstring(text.encode('utf-8'))
    for el in root.iter():  # 去命名空间，统一按本地标签名处理
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    kind, entries = root.tag.lower(), []
    if kind == 'rss':
        for it in root.iter('item'):
            entries.append(_entry(it.findtext('title'), it.findtext('link'),
                                  it.findtext('description'), it.findtext('pubDate')))
    elif kind == 'feed':
        for e in root.iter('entry'):
            link = ''
            for l in e.iter('link'):
                href = l.get('href', '')
                if l.get('rel', 'alternate') == 'alternate':
                    link = href
                    break
                link = link or href
            entries.append(_entry(e.findtext('title'), link,
                                  e.findtext('summary') or e.findtext('content'),
                                  e.findtext('updated') or e.findtext('published')))
    elif kind == 'sitemapindex':
        for loc in root.iter('loc'):
            if loc.text:
                entries.append(_entry(None, loc.text, None, None))
    elif kind == 'urlset':
        for u in root.iter('url'):
            entries.append(_entry(None, u.findtext('loc'), None, u.findtext('lastmod')))
    return kind, entries


def get_path(obj, path):
    cur = obj
    for part in (path or '').split('.'):
        if not part:
            continue
        if isinstance(cur, list):
            try:
                cur = cur[int(part)]
            except (ValueError, IndexError):
                return None
        elif isinstance(cur, dict):
            cur = cur.get(part)
        else:
            return None
    return cur


def parse_json_feed(text, feed):
    data = json.loads(text)
    raw_items = get_path(data, feed['items']) if feed.get('items') else data
    if not isinstance(raw_items, list):
        return []
    fields = feed.get('fields', {})
    out = []
    for raw in raw_items:
        if isinstance(raw, dict):
            out.append(_entry(get_path(raw, fields.get('title', 'title')),
                              get_path(raw, fields.get('url', 'url')),
                              get_path(raw, fields.get('summary', 'summary')),
                              get_path(raw, fields.get('date', 'date'))))
    return out


def fetch_source(source):
    """抓取一个来源的所有机器可读源，返回 (entries, errors)。"""
    entries, errors = [], []
    for feed in source.get('feeds', []):
        try:
            text = http_get(feed['url'])
            if feed.get('type') == 'json':
                parsed, kind = parse_json_feed(text, feed), 'json'
            else:
                kind, parsed = parse_feed(text)
                if kind == 'urlset':
                    kind = 'sitemap'
                if kind == 'sitemapindex':  # 只展开前 5 个子 sitemap
                    children, parsed = parsed[:5], []
                    for child in children:
                        try:
                            parsed.extend(parse_feed(http_get(child['url']))[1])
                        except Exception as e:  # noqa: BLE001
                            errors.append('%s: %s' % (child['url'], e))
            if feed.get('pattern'):
                parsed = [p for p in parsed if re.search(feed['pattern'], p['url'])]
            if feed.get('title_exclude'):
                parsed = [p for p in parsed if not re.search(feed['title_exclude'], p['title'])]
            for p in parsed:
                p['feed_type'] = kind
            entries.extend(parsed)
        except (urllib.error.URLError, urllib.error.HTTPError, ET.ParseError, ValueError, OSError) as e:
            errors.append('%s: %s' % (feed['url'], e))
    return entries, errors


def process_baseline(sid, urls, limit, dry_run):
    """无 lastmod 的 sitemap：首次运行记录全部 URL 作为基线，之后把不在基线里的 URL 视为新增。"""
    os.makedirs(BASELINE_DIR, exist_ok=True)
    path = os.path.join(BASELINE_DIR, sid + '.txt')
    if not os.path.exists(path):
        if not dry_run:
            with open(path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(urls) + '\n')
        return [], '无日期 sitemap，共 %d 个 URL：%s基线，下次运行起检测新增' % (
            len(urls), '（dry-run）未写入' if dry_run else '已建立')
    with open(path, encoding='utf-8') as f:
        known = {line.strip() for line in f if line.strip()}
    new = [u for u in urls if u not in known]
    picked = new[:limit]
    if not dry_run and picked:
        with open(path, 'a', encoding='utf-8') as f:
            f.write('\n'.join(picked) + '\n')
    return picked, '无日期 sitemap，%d 个 URL 中 %d 个为新 URL%s' % (
        len(urls), len(new), '，取前 %d' % len(picked) if picked else '')


# ---------- 日志 ----------

def _section_bounds(lines, heading):
    """返回 heading 小节的 [start, end) 行范围；找不到 heading 时 start = -1。"""
    start = next((i for i, line in enumerate(lines) if line.strip() == heading), -1)
    if start == -1:
        return -1, -1
    end = start + 1
    while end < len(lines) and not lines[end].startswith('## '):
        end += 1
    return start, end


def append_journal(text, date_str=None):
    """追加一条记录；同一日期的记录归在同一个 ``## YYYY-MM-DD`` 小节下。"""
    os.makedirs(DATA_DIR, exist_ok=True)
    heading = '## %s' % (date_str or dt.date.today().isoformat())
    lines = []
    if os.path.exists(JOURNAL_FILE):
        with open(JOURNAL_FILE, encoding='utf-8') as f:
            lines = f.read().splitlines()
    start, end = _section_bounds(lines, heading)
    entry = '- %s' % text
    if start == -1:
        # 新日期：另起一个小节追加到文件末尾
        while lines and not lines[-1].strip():
            lines.pop()
        lines += ['', heading, entry]
    else:
        # 已有该日期的小节：插到小节内最后一条记录之后（补写往日记录时不串到别的日期）
        insert = end
        while insert > start + 1 and not lines[insert - 1].strip():
            insert -= 1
        lines.insert(insert, entry)
    with open(JOURNAL_FILE, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')


# ---------- 命令 ----------

def cmd_sources(args):
    sources = load_sources()['sources']
    state = load_state()['per_source']
    inbox = core.read_rows('inbox')
    print('%-14s %-24s %-6s %5s %5s  %s' % ('ID', '名称', '模式', 'inbox', '上次', '日报入口'))
    for s in sources:
        st = state.get(s['id'], {})
        print('%-14s %-24s %-6s %5d %5s  %s' % (
            s['id'], s['name'][:24], st.get('mode', 'feed' if s.get('feeds') else 'agent'),
            sum(1 for r in inbox if r.get('Source') == s['id']), st.get('last_new', '-'),
            s.get('daily_url', s['url'])))
    print('\n合计 %d 个来源；机器可读源 %d 个，需 agent 浏览 %d 个' % (
        len(sources), sum(1 for s in sources if s.get('feeds')),
        sum(1 for s in sources if not s.get('feeds'))))


def cmd_fetch(args):
    sources = load_sources()['sources']
    state = load_state()
    by_url = {core.normalize_url(r.get('URL')) for d in core.CATALOGS for r in core.read_rows(d)}
    selected = [s for s in sources if not args.source or s['id'] == args.source]
    if args.source and not selected:
        sys.exit('未知来源: %s（用 sources 命令查看）' % args.source)

    report, total_new, total_err, per_source_new = [], 0, 0, []
    cutoff = dt.datetime.now() - dt.timedelta(days=SITEMAP_WINDOW_DAYS)
    for source in selected:
        sid = source['id']
        st = state['per_source'].setdefault(sid, {})
        st['last_fetch'] = now_iso()
        if not source.get('feeds'):
            st['mode'] = 'agent'
            report.append('%-14s 无机器可读源，需 agent 浏览: %s' % (sid, source.get('daily_url', source['url'])))
            continue
        st['mode'] = 'feed'
        entries, errors = fetch_source(source)
        candidates, nodate = [], []
        for e in entries:
            nurl = core.normalize_url(e['url'])
            if not nurl or nurl in by_url:
                continue
            if e.get('feed_type') == 'sitemap':
                d = parse_date(e.get('date'))
                if d is None:  # 无 lastmod：交给基线对比
                    nodate.append(e['url'])
                    continue
                if d < cutoff:
                    continue
            candidates.append(e)
        if nodate:
            picked, msg = process_baseline(sid, nodate, args.limit, args.dry_run)
            candidates.extend({'title': title_from_url(u), 'url': u, 'summary': 'sitemap 新增页面',
                               'date': ''} for u in picked)
            report.append('%-14s %s' % (sid, msg))
        candidates = candidates[:args.limit]
        for e in candidates:
            by_url.add(core.normalize_url(e['url']))
            if not args.dry_run:
                core.append_row('inbox', {
                    'Date': dt.date.today().isoformat(), 'Source': sid,
                    'Kind': source.get('item_kind', 'item'), 'Title': e['title'], 'URL': e['url'],
                    'Summary': e['summary'][:300], 'Tags': ','.join(source.get('tags', [])),
                    'Status': 'new', 'Note': 'fetch'})
        st.update({'last_new': len(candidates), 'errors': errors})
        if not errors:
            st['last_success'] = now_iso()
        total_new += len(candidates)
        total_err += len(errors)
        if candidates:
            per_source_new.append('%s +%d' % (sid, len(candidates)))
        for err in errors:
            report.append('%-14s 错误 %s' % (sid, err))
        report.append('%-14s %d 条目 → %d 新增%s' % (sid, len(entries), len(candidates),
                                                   '（dry-run）' if args.dry_run else ''))
        for e in candidates[:5]:
            report.append('    + %-62s %s' % (e['title'][:62], e['url']))
    if not args.dry_run:
        core.write_json(STATE_FILE, state)
        if total_new:
            append_journal('[fetch] 新增 %d 条到 inbox：%s' % (total_new, ', '.join(per_source_new)))
    print('\n'.join(report))
    print('合计：%d 新增，%d 个错误%s' % (total_new, total_err, '（dry-run，未写入）' if args.dry_run else ''))


def cmd_add(args):
    source = next((s for s in load_sources()['sources'] if s['id'] == args.source), None)
    if not source:
        sys.exit('未知来源: %s（用 sources 命令查看）' % args.source)
    domain, existing = core.find_by_url(args.url)
    if existing:
        sys.exit('已存在于 %s #%s，未添加：%s' % (domain, existing.get('No'), args.url))
    tags = ','.join(sorted(set(source.get('tags', [])) | {t.strip().lower() for t in args.tags.split(',') if t.strip()}))
    row = core.append_row('inbox', {
        'Date': args.date or dt.date.today().isoformat(), 'Source': source['id'],
        'Kind': args.kind or source.get('item_kind', 'item'), 'Title': args.title.strip(),
        'URL': args.url.strip(), 'Summary': args.summary, 'Tags': tags, 'Status': 'new', 'Note': args.note})
    print('已加入 inbox #%s [%s] %s  %s' % (row['No'], row['Source'], row['Title'], row['URL']))


PROMOTE_FIELDS = {  # 命令行参数 → 目录列
    'category': 'Category', 'stack': 'Stack', 'techniques': 'Techniques', 'description': 'Description',
    'install': 'Install', 'trigger': 'Trigger', 'access': 'Access', 'why': 'Why It Works',
    'style': 'Style / Mood', 'prompt': 'Prompt Structure', 'variant': 'Visual Variant',
    'chart_type': 'Chart Type', 'duration': 'Duration / Easing',
}


def cmd_promote(args):
    if args.domain not in core.CURATED:
        sys.exit('--domain 必须是领域目录: %s' % ', '.join(core.CURATED))
    if not args.keywords.strip():
        sys.exit('提炼条目必须提供 --keywords（检索依赖它）')
    inbox_row = next((r for r in core.read_rows('inbox') if r.get('No') == str(args.no)), None)
    if not inbox_row:
        sys.exit('inbox 中没有 #%s' % args.no)
    domain, existing = core.find_by_url(inbox_row['URL'], core.CURATED)
    if existing:
        sys.exit('该 URL 已在 %s #%s' % (domain, existing.get('No')))
    values = {'Name': inbox_row['Title'], 'Source': inbox_row['Source'], 'URL': inbox_row['URL'],
              'Keywords': args.keywords.strip()}
    for flag, col in PROMOTE_FIELDS.items():
        val = getattr(args, flag)
        if val:
            values[col] = val
    values.setdefault('Description', inbox_row.get('Summary', ''))
    values.setdefault('Category', inbox_row.get('Kind', ''))
    row = core.append_row(args.domain, values)
    core.update_row('inbox', args.no, {'Status': 'curated', 'Catalog': args.domain})
    append_journal('[promote] inbox #%s → %s #%s: %s' % (args.no, args.domain, row['No'], row['Name']))
    print('已提炼到 %s #%s: %s' % (args.domain, row['No'], row['Name']))


def cmd_learn(args):
    keywords = (args.keywords or '').strip() or (args.category or '').strip() or 'practice'
    row = core.append_row('playbook', {
        'Category': args.category or 'General', 'Lesson': args.pattern, 'Rule': args.pattern, 'Why': args.why,
        'Source': args.source, 'URL': args.url, 'Keywords': keywords, 'Origin': 'learned'})
    append_journal('[learn] %s — %s' % (args.pattern, args.why))
    print('已记录经验 playbook #%s' % row['No'])


def cmd_random(args):
    domains = [args.domain] if args.domain else core.CURATED
    pool = []
    for d in domains:
        pool += [(d, r) for r in core.read_rows(d) if not args.source or r.get('Source', '').lower() == args.source.lower()]
    if not pool:
        sys.exit('没有符合条件的条目')
    for d, r in random.sample(pool, min(args.limit, len(pool))):
        print('  [%s] #%s %s' % (d, r.get('No'), ' · '.join(r.get(c, '') for c in core.CATALOGS[d]['title'] if r.get(c))))
        print('        %s' % r.get('URL', ''))


def cmd_stats(args):
    counts = core.counts()
    print('目录条数：' + '  '.join('%s %d' % (d, counts.get(d, 0)) for d in core.CATALOGS if d in counts))
    inbox = core.read_rows('inbox')
    pending = [r for r in inbox if r.get('Status') == 'new']
    print('inbox 待提炼：%d 条（new）' % len(pending))
    days = [(dt.date.today() - dt.timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
    print('近 7 天新增（inbox）：' + '  '.join('%s:%d' % (d[5:], sum(1 for r in inbox if r.get('Date') == d)) for d in days))
    src_counts = Counter(r.get('Source', '') for d in core.CURATED for r in core.read_rows(d))
    print('领域目录按来源：' + ', '.join('%s(%d)' % kv for kv in src_counts.most_common()))
    state = load_state()['per_source']
    print('来源状态：' + '  '.join('%s[%s %s +%s]' % (s['id'], state.get(s['id'], {}).get('mode', '-'),
                                                (state.get(s['id'], {}).get('last_success') or '-')[:10],
                                                state.get(s['id'], {}).get('last_new', '-'))
                                for s in load_sources()['sources']))


def cmd_summary(args):
    counts = core.counts()
    inbox = core.read_rows('inbox')
    state = load_state()['per_source']
    summary = {
        'schemaVersion': 1,
        'updatedAt': dt.date.today().isoformat(),
        'counts': counts,
        'inboxNew': sum(1 for r in inbox if r.get('Status') == 'new'),
        'sources': {sid: {'mode': st.get('mode'), 'lastSuccess': st.get('last_success'),
                          'lastNew': st.get('last_new')} for sid, st in state.items()},
    }
    core.write_json(SUMMARY_FILE, summary)
    print('已写入 %s' % os.path.relpath(SUMMARY_FILE, core.SKILL_DIR))


def cmd_journal(args):
    if args.note:
        append_journal(args.note, args.date)
        print('已记录到 %s' % os.path.relpath(JOURNAL_FILE, core.SKILL_DIR))
        return
    if not os.path.exists(JOURNAL_FILE):
        print('（日志为空）')
        return
    with open(JOURNAL_FILE, encoding='utf-8') as f:
        lines = f.read().splitlines()
    if args.date:
        # 回看某一天的记录
        start, end = _section_bounds(lines, '## %s' % args.date)
        if start == -1:
            print('%s 没有日志记录' % args.date)
            return
        print('\n'.join(lines[start:end]).rstrip())
        return
    print('\n'.join(lines[-args.lines:]))


# ---------- 入口 ----------

def build_parser():
    p = argparse.ArgumentParser(prog='evolve.py', description='design-evolution 每日增量自进化工具')
    sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('sources', help='列出来源与状态').set_defaults(func=cmd_sources)

    f = sub.add_parser('fetch', help='增量抓取机器可读源 → inbox')
    f.add_argument('--source')
    f.add_argument('--limit', type=int, default=20, help='每个来源最多新增条数（默认 20）')
    f.add_argument('--dry-run', action='store_true')
    f.set_defaults(func=cmd_fetch)

    a = sub.add_parser('add', help='添加条目到 inbox')
    a.add_argument('--source', required=True)
    a.add_argument('--title', required=True)
    a.add_argument('--url', required=True)
    a.add_argument('--summary', default='')
    a.add_argument('--tags', default='', help='逗号分隔')
    a.add_argument('--kind', help='site / template / component / motion / shader / chart / prompt / release / page')
    a.add_argument('--date', help='YYYY-MM-DD')
    a.add_argument('--note', default='', help='备注，如发现途径')
    a.set_defaults(func=cmd_add)

    pr = sub.add_parser('promote', help='把 inbox 条目提炼进领域目录')
    pr.add_argument('--no', required=True, help='inbox 行号')
    pr.add_argument('--domain', required=True, choices=core.CURATED)
    pr.add_argument('--keywords', default='', help='检索关键词，逗号分隔（必填）')
    pr.add_argument('--category')
    pr.add_argument('--stack')
    pr.add_argument('--techniques')
    pr.add_argument('--description')
    pr.add_argument('--install')
    pr.add_argument('--trigger')
    pr.add_argument('--access')
    pr.add_argument('--why')
    pr.add_argument('--style')
    pr.add_argument('--prompt')
    pr.add_argument('--variant')
    pr.add_argument('--chart-type')
    pr.add_argument('--duration')
    pr.set_defaults(func=cmd_promote)

    l = sub.add_parser('learn', help='记录设计经验 → playbook')
    l.add_argument('--pattern', required=True, help='经验本身，一句话，可执行')
    l.add_argument('--why', required=True, help='为什么有效 / 依据')
    l.add_argument('--source')
    l.add_argument('--url')
    l.add_argument('--category')
    l.add_argument('--keywords')
    l.set_defaults(func=cmd_learn)

    r = sub.add_parser('random', help='随机抽取条目')
    r.add_argument('--domain', choices=core.CURATED)
    r.add_argument('--source')
    r.add_argument('--limit', type=int, default=5)
    r.set_defaults(func=cmd_random)

    sub.add_parser('stats', help='统计').set_defaults(func=cmd_stats)
    sub.add_parser('summary', help='生成 catalog-summary.json').set_defaults(func=cmd_summary)

    j = sub.add_parser('journal', help='查看 / 追加日志')
    j.add_argument('--lines', type=int, default=30)
    j.add_argument('--note')
    j.add_argument('--date')
    j.set_defaults(func=cmd_journal)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    args.func(args)


if __name__ == '__main__':
    try:
        main()
    except BrokenPipeError:
        # 输出管道被提前关闭（如接 head）时静默退出，不打印回溯
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
