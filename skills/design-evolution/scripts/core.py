#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""design-evolution 共享核心：目录 schema、CSV 读写与关键词检索。

目录约定与 ui-ux-pro-max 一致：data/*.csv，首列 No，每个目录都有 Keywords 列供检索。

三层进化管线:
  inbox.csv        自动抓取 / agent 浏览到的原始条目（Status = new）
  领域目录          inspiration / components / motion / shaders / charts / prompts（从 inbox 提炼）
  playbook.csv     从条目和自身设计实践中蒸馏出的经验（Origin = seed / learned / distilled）

仅依赖 Python 3.8+ 标准库。
"""
import csv
import datetime as dt
import json
import os
import re
import urllib.parse

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(SKILL_DIR, 'data')

NON_SEARCHABLE = {'No', 'URL', 'Date', 'Date Added', 'Access', 'Install', 'Daily URL', 'Feeds',
                  'Priority', 'Status', 'Catalog', 'Origin'}

CATALOGS = {
    'sources': {
        'file': 'sources.csv', 'name': '来源目录',
        'columns': ['No', 'Source ID', 'Name', 'URL', 'Type', 'Stack', 'Scale', 'Access', 'Install',
                    'Categories', 'Update Cadence', 'Daily URL', 'Feeds', 'Keywords', 'What to Extract',
                    'Priority'],
        'title': ['Source ID', 'Name', 'Type'], 'detail': ['Scale', 'Access', 'What to Extract'],
    },
    'inspiration': {
        'file': 'inspiration.csv', 'name': '灵感与模板',
        'columns': ['No', 'Name', 'Source', 'URL', 'Category', 'Keywords', 'Style / Mood', 'Techniques',
                    'Stack', 'Why It Works', 'Access', 'Date Added'],
        'title': ['Name', 'Source', 'Category'], 'detail': ['Style / Mood', 'Techniques', 'Why It Works'],
    },
    'components': {
        'file': 'components.csv', 'name': '组件',
        'columns': ['No', 'Name', 'Source', 'URL', 'Category', 'Stack', 'Install', 'Keywords',
                    'Description', 'Techniques', 'Access', 'Date Added'],
        'title': ['Name', 'Source', 'Category'], 'detail': ['Description', 'Techniques', 'Install'],
    },
    'motion': {
        'file': 'motion.csv', 'name': '动效与交互',
        'columns': ['No', 'Name', 'Source', 'URL', 'Category', 'Trigger', 'Technique',
                    'Duration / Easing', 'Keywords', 'Description', 'Do', 'Don\'t', 'Access',
                    'Date Added'],
        'title': ['Name', 'Source', 'Category', 'Trigger'], 'detail': ['Description', 'Technique',
                                                                        'Duration / Easing', 'Do', 'Don\'t'],
    },
    'shaders': {
        'file': 'shaders.csv', 'name': '3D 与着色器',
        'columns': ['No', 'Name', 'Source', 'URL', 'Category', 'Technique', 'Stack', 'Keywords',
                    'Description', 'Access', 'Date Added'],
        'title': ['Name', 'Source', 'Category'], 'detail': ['Description', 'Technique', 'Stack'],
    },
    'charts': {
        'file': 'charts.csv', 'name': '图表',
        'columns': ['No', 'Name', 'Source', 'URL', 'Chart Type', 'Visual Variant', 'Stack', 'Keywords',
                    'Description', 'Install', 'Access', 'Date Added'],
        'title': ['Name', 'Source', 'Chart Type', 'Visual Variant'], 'detail': ['Description', 'Install'],
    },
    'prompts': {
        'file': 'prompts.csv', 'name': '提示词模式',
        'columns': ['No', 'Name', 'Source', 'URL', 'Category', 'Prompt Structure', 'Keywords',
                    'Description', 'Access', 'Date Added'],
        'title': ['Name', 'Source', 'Category'], 'detail': ['Prompt Structure', 'Description'],
    },
    'playbook': {
        'file': 'playbook.csv', 'name': '经验手册',
        'columns': ['No', 'Category', 'Lesson', 'Rule', 'Why', 'Source', 'URL', 'Keywords', 'Date',
                    'Origin'],
        'title': ['Category', 'Lesson'], 'detail': ['Rule', 'Why', 'Source'],
    },
    'inbox': {
        'file': 'inbox.csv', 'name': '收件箱',
        'columns': ['No', 'Date', 'Source', 'Kind', 'Title', 'URL', 'Summary', 'Tags', 'Status',
                    'Catalog', 'Note'],
        'title': ['Title', 'Source', 'Kind', 'Status'], 'detail': ['Summary', 'Tags'],
    },
}
for _c in CATALOGS.values():
    _c['search'] = [c for c in _c['columns'] if c not in NON_SEARCHABLE]

CURATED = [d for d in CATALOGS if d not in ('sources', 'inbox')]


def catalog_path(domain):
    return os.path.join(DATA_DIR, CATALOGS[domain]['file'])


def read_rows(domain):
    """读取目录，返回 list[dict]；文件不存在时返回 []。"""
    path = catalog_path(domain)
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8', newline='') as f:
        return [dict(r) for r in csv.DictReader(f)]


def write_rows(domain, rows):
    os.makedirs(DATA_DIR, exist_ok=True)
    cols = CATALOGS[domain]['columns']
    with open(catalog_path(domain), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow({c: (r.get(c) or '') for c in cols})


def append_row(domain, values):
    """追加一行，自动补 No 与 Date Added，返回完整行。"""
    rows = read_rows(domain)
    row = {c: '' for c in CATALOGS[domain]['columns']}
    row.update({k: v for k, v in values.items() if v})
    nums = [int(r['No']) for r in rows if str(r.get('No', '')).isdigit()]
    row['No'] = nums[-1] + 1 if nums else 1
    if 'Date Added' in row and not row['Date Added']:
        row['Date Added'] = dt.date.today().isoformat()
    if 'Date' in row and not row['Date']:
        row['Date'] = dt.date.today().isoformat()
    rows.append(row)
    write_rows(domain, rows)
    return row


def update_row(domain, no, changes):
    rows = read_rows(domain)
    for r in rows:
        if str(r.get('No')) == str(no):
            r.update(changes)
            write_rows(domain, rows)
            return r
    return None


def normalize_url(url):
    url = (url or '').strip()
    if not url:
        return ''
    parts = urllib.parse.urlsplit(url)
    query = [(k, v) for k, v in urllib.parse.parse_qsl(parts.query)
             if not k.lower().startswith(('utm_', 'ref', 'fbclid', 'gclid'))]
    return urllib.parse.urlunsplit((parts.scheme.lower(), parts.netloc.lower(),
                                    parts.path.rstrip('/'), urllib.parse.urlencode(query), ''))


def find_by_url(url, domains=None):
    """在 inbox 与各目录中按 URL 查重，返回 (domain, row) 或 (None, None)。"""
    target = normalize_url(url)
    for domain in (domains or CATALOGS):
        for r in read_rows(domain):
            if normalize_url(r.get('URL', '')) == target:
                return domain, r
    return None, None


def terms_of(query):
    return [t for t in re.split(r'[\s,，、;；]+', (query or '').strip().lower()) if t]


def score_row(row, domain, terms):
    """关键词打分：Keywords 列权重 3，身份列权重 2，其余检索列权重 1；任一命中即候选。"""
    spec = CATALOGS[domain]
    score = 0
    for col in spec['search']:
        text = (row.get(col) or '').lower()
        weight = 3 if col == 'Keywords' else (2 if col in spec['title'] else 1)
        for t in terms:
            if t in text:
                score += weight
    return score


def search_rows(domain, query, source=None, max_results=10):
    terms = terms_of(query)
    hits = []
    for r in read_rows(domain):
        if source and r.get('Source', r.get('Source ID', '')).lower() != source.lower():
            continue
        s = score_row(r, domain, terms)
        if s > 0:
            hits.append((s, r))
    hits.sort(key=lambda x: (-x[0], int(x[1].get('No') or 0)))
    return [r for _, r in hits[:max_results]]


def counts():
    return {d: len(read_rows(d)) for d in CATALOGS if os.path.exists(catalog_path(d))}


def read_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write('\n')
