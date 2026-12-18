#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""design-evolution 检索工具：在本地设计知识目录中按关键词检索。

用法（与 ui-ux-pro-max 的 search.py 保持同一调用约定）:
  python3 search.py "<query>" --domain <domain> [-n N] [--source ID] [--full] [--json]
  python3 search.py "<query>"                 # 不指定 domain 时检索全部目录并分组输出
  python3 search.py --list-domains            # 列出目录、条数与代表列

Domain: sources / inspiration / components / motion / shaders / charts / prompts / playbook / inbox
仅依赖 Python 3.8+ 标准库。查询用 2–5 个有意义的关键词；0 结果时换更窄的关键词或显式 --domain 重试一次。
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402

TRUNCATE = 140


def _t(text, full=False):
    text = ' '.join((text or '').split())
    return text if full or len(text) <= TRUNCATE else text[:TRUNCATE - 1] + '…'


def print_rows(domain, rows, query, full=False):
    spec = core.CATALOGS[domain]
    if not rows:
        print('[%s] 0 条匹配 "%s"' % (domain, query))
        return
    print('[%s] %d 条匹配 "%s"' % (domain, len(rows), query))
    for r in rows:
        head = ' · '.join(_t(r.get(c, ''), full) for c in spec['title'] if r.get(c))
        print('  #%-4s %s' % (r.get('No'), head))
        if r.get('URL'):
            print('        %s' % r['URL'])
        for c in spec['detail']:
            if r.get(c):
                print('        %s: %s' % (c, _t(r[c], full)))


def cmd_search(args):
    domains = [args.domain] if args.domain else list(core.CATALOGS)
    if args.json:
        out = {}
        for d in domains:
            rows = core.search_rows(d, args.query, args.source, args.max_results)
            if rows:
                out[d] = rows
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return
    total = 0
    for d in domains:
        rows = core.search_rows(d, args.query, args.source, args.max_results)
        total += len(rows)
        if rows or args.domain:
            print_rows(d, rows, args.query, args.full)
    if total == 0 and not args.domain:
        print('所有目录均无匹配 "%s"。请用更窄的关键词或显式 --domain 重试一次；仍无结果时明确说明这是通用默认建议而非目录数据。' % args.query)


def cmd_list_domains(args):
    counts = core.counts()
    print('%-12s %-8s %6s  %s' % ('domain', '名称', '条数', '身份列'))
    for d, spec in core.CATALOGS.items():
        print('%-12s %-8s %6d  %s' % (d, spec['name'], counts.get(d, 0), ', '.join(spec['title'])))


def main(argv=None):
    p = argparse.ArgumentParser(prog='search.py', description='design-evolution 知识目录检索')
    p.add_argument('query', nargs='?', help='搜索关键词，2–5 个词')
    p.add_argument('--domain', '-d', choices=list(core.CATALOGS), help='限定目录；省略时检索全部')
    p.add_argument('--max-results', '-n', type=int, default=10, help='每个目录最多输出条数（默认 10）')
    p.add_argument('--source', help='按来源 ID 过滤，如 awwwards、21st-dev')
    p.add_argument('--full', action='store_true', help='不截断长字段')
    p.add_argument('--json', action='store_true', help='输出 JSON')
    p.add_argument('--list-domains', action='store_true', help='列出目录与条数')
    args = p.parse_args(argv)
    if args.list_domains:
        cmd_list_domains(args)
        return
    if not args.query:
        p.error('缺少 query，或使用 --list-domains')
    cmd_search(args)


if __name__ == '__main__':
    try:
        main()
    except BrokenPipeError:
        # 输出管道被提前关闭（如接 head）时静默退出，不打印回溯
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
