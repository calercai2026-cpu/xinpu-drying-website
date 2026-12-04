#!/usr/bin/env python3
"""Validate the built site in docs/: internal links, assets, titles and structured data.

Usage:  python3 tools/check_site.py
"""
import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, 'docs')

problems = []
stats = {'html': 0, 'links': 0, 'images': 0, 'external': 0, 'jsonld': 0}


class Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []
        self.title = ''
        self.h1 = 0
        self.description = ''
        self.canonical = ''
        self.jsonld = []
        self._in_title = False
        self._in_ld = False
        self._buf = ''

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'title':
            self._in_title = True
        elif tag == 'h1':
            self.h1 += 1
        elif tag == 'meta' and a.get('name') == 'description':
            self.description = a.get('content', '')
        elif tag == 'link' and a.get('rel') == 'canonical':
            self.canonical = a.get('href', '')
        elif tag == 'script' and a.get('type') == 'application/ld+json':
            self._in_ld = True
            self._buf = ''
        for key in ('href', 'src'):
            if tag in ('a', 'link', 'img', 'script', 'source') and a.get(key):
                self.refs.append((tag, key, a[key]))

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._in_ld:
            self._buf += data

    def handle_endtag(self, tag):
        if tag == 'title':
            self._in_title = False
        elif tag == 'script' and self._in_ld:
            self._in_ld = False
            self.jsonld.append(self._buf)


def resolve(base_dir, ref):
    ref = unquote(ref.split('#')[0].split('?')[0])
    if not ref:
        return None
    if ref.endswith('/'):
        ref += 'index.html'
    return os.path.normpath(os.path.join(base_dir, ref))


html_files = []
for folder, _dirs, files in os.walk(DOCS):
    for name in files:
        if name.endswith('.html'):
            html_files.append(os.path.join(folder, name))

canonicals = {}
for full in sorted(html_files):
    rel = os.path.relpath(full, DOCS).replace(os.sep, '/')
    stats['html'] += 1
    with open(full, encoding='utf-8') as fh:
        text = fh.read()
    parser = Collector()
    parser.feed(text)
    base_dir = os.path.dirname(full)
    is_redirect = 'http-equiv="refresh"' in text
    if is_redirect:
        continue
    if not parser.title.strip():
        problems.append('%s: missing <title>' % rel)
    if parser.h1 != 1:
        problems.append('%s: %d <h1> elements' % (rel, parser.h1))
    if not parser.description:
        problems.append('%s: missing meta description' % rel)
    if not parser.canonical:
        problems.append('%s: missing canonical' % rel)
    else:
        canonicals.setdefault(parser.canonical, []).append(rel)
    for block in parser.jsonld:
        stats['jsonld'] += 1
        try:
            json.loads(block)
        except ValueError as exc:
            problems.append('%s: invalid JSON-LD (%s)' % (rel, exc))
    for tag, key, ref in parser.refs:
        parsed = urlparse(ref)
        if parsed.scheme in ('http', 'https', 'mailto', 'tel', 'data'):
            stats['external'] += 1
            continue
        if ref.startswith('//'):
            continue
        stats['links' if tag == 'a' else 'images'] += 1
        target = resolve(base_dir, ref)
        if target and not os.path.exists(target):
            problems.append('%s: broken %s %s' % (rel, key, ref))

for url, files in canonicals.items():
    if len(files) > 1:
        problems.append('duplicate canonical %s: %s' % (url, ', '.join(files)))

for name in ('robots.txt', 'sitemap.xml', 'llms.txt', 'llms-full.txt', '404.html', '.nojekyll'):
    if not os.path.exists(os.path.join(DOCS, name)):
        problems.append('missing %s' % name)

print('html files: %(html)d | internal links: %(links)d | local assets: %(images)d | '
      'external refs: %(external)d | json-ld blocks: %(jsonld)d' % stats)
if problems:
    print('\n%d problem(s):' % len(problems))
    for line in problems[:80]:
        print(' - ' + line)
    if len(problems) > 80:
        print(' ... and %d more' % (len(problems) - 80))
    sys.exit(1)
print('OK: no problems found')
