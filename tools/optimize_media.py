#!/usr/bin/env python3
"""Optimise the downloaded source images for the web and build src/content/media.json.

Usage:  python3 tools/optimize_media.py [SOURCE_DIR]

SOURCE_DIR (default ./source) must contain the original downloads in images/.
Requires Pillow.  Output: docs/assets/img/* and src/content/media.json
"""
import json
import os
import re
import sys
from html import unescape
from urllib.parse import urlparse

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'source')
CONTENT = os.path.join(ROOT, 'src', 'content')
OUT = os.path.join(ROOT, 'docs', 'assets', 'img')
os.makedirs(OUT, exist_ok=True)


def load(name):
    return json.load(open(os.path.join(CONTENT, name), encoding='utf-8'))


products = load('products.json')
solutions = load('solutions.json')
news = load('news.json')
honors = load('honors.json')
equipment = load('equipment.json')
site = load('site.json')


def source_file(url):
    url = unescape(url)
    name = re.sub(r'^https?://', '', url).replace('/', '__')
    for candidate in (name, name.split('?')[0], name.split('#')[0]):
        path = os.path.join(SRC, 'images', candidate)
        if os.path.exists(path):
            return path
    raise SystemExit('missing source image for %s' % url)


media = {}
plan = []  # (url, name, max_width, quality)
main_name = {}  # url -> name of the full-size variant


def add(url, name, max_width=1200, quality=80, card=False):
    if not url:
        return
    entry = media.setdefault(url, {})
    if 'main' not in entry:
        plan.append((url, name, max_width, quality))
        entry['main'] = 'assets/img/%s.webp' % name
        main_name[url] = name
    if card and 'card' not in entry:
        plan.append((url, name + '-card', 640, 76))
        entry['card'] = 'assets/img/%s-card.webp' % name


# brand assets -------------------------------------------------------------
BRAND = [
    ('https://img03.71360.com/w3/6p80ex/20260901/450ce34c2d5798d9da407701d17a0eec.png', 'logo-white', None, None),
    ('https://img03.71360.com/w3/6p80ex/20260811/048ca8de80f5033c8c7decfaa44c5cce.png', 'favicon', None, None),
    ('https://img03.71360.com/w3/6p80ex/20260901/f0e76cc070633d7d9f9d9e7198c72090.png', 'wechat-qr', 400, None),
]
for url, name, max_width, quality in BRAND:
    entry = media.setdefault(url, {})
    entry['main'] = 'assets/img/%s.png' % name

# hero banners -------------------------------------------------------------
for i, url in enumerate(site['hero']['slides']):
    add(url['image'], 'hero-%d' % (i + 1), 1910, 80)

# product categories -------------------------------------------------------
for c in products['categories']:
    add(c['image'], 'category-%s' % c['slug'], 1200, 80)

# industries ---------------------------------------------------------------
for ind in solutions['industries']:
    add(ind['image'], 'industry-%s' % ind['slug'], 1200, 80)

# products -----------------------------------------------------------------
for p in products['items']:
    for i, url in enumerate(p['gallery']):
        add(url, '%s-%d' % (p['slug'], i + 1), 1200, 80, card=(i == 0))
    for k, url in enumerate(p['body_images']):
        add(url, '%s-fig-%d' % (p['slug'], k + 1), 1200, 80)

# solutions ----------------------------------------------------------------
for p in solutions['items']:
    add(p['thumb'], p['slug'], 1200, 80, card=True)
    for k, url in enumerate(p['body_images']):
        add(url, '%s-fig-%d' % (p['slug'], k + 1), 1200, 80)

# news ---------------------------------------------------------------------
for a in news['items']:
    add(a['thumb'], a['slug'], 1200, 80, card=True)
    for k, url in enumerate(a['body_images']):
        add(url, '%s-fig-%d' % (a['slug'], k + 1), 1200, 80)

# galleries ----------------------------------------------------------------
for i, h in enumerate(honors):
    add(h['image'], 'honor-%02d' % (i + 1), 900, 80)
for i, e in enumerate(equipment):
    add(e['image'], 'equipment-%02d' % (i + 1), 1200, 80)

# -------------------------------------------------------------------------

total_before = 0
total_after = 0
for url, name, max_width, quality in plan:
    src = source_file(url)
    total_before += os.path.getsize(src)
    im = Image.open(src)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        im = bg.convert('RGB')
    else:
        im = im.convert('RGB')
    if max_width and im.width > max_width:
        ratio = max_width / im.width
        im = im.resize((max_width, max(1, round(im.height * ratio))), Image.LANCZOS)
    dst = os.path.join(OUT, '%s.webp' % name)
    im.save(dst, 'WEBP', quality=quality, method=6)
    total_after += os.path.getsize(dst)
    if main_name.get(url) == name:  # dimensions describe the full-size variant only
        media[url]['w'] = im.width
        media[url]['h'] = im.height
    media[url].setdefault('main', 'assets/img/%s.webp' % name)

for url, name, max_width, quality in BRAND:
    src = source_file(url)
    dst = os.path.join(OUT, '%s.png' % name)
    im = Image.open(src)
    if max_width and im.width > max_width:
        ratio = max_width / im.width
        im = im.resize((max_width, max(1, round(im.height * ratio))), Image.LANCZOS)
    im.save(dst, 'PNG', optimize=True)
    total_before += os.path.getsize(src)
    total_after += os.path.getsize(dst)
    media[url]['w'] = im.width
    media[url]['h'] = im.height

json.dump(media, open(os.path.join(CONTENT, 'media.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
print('images written: %d webp + %d png' % (len(plan), len(BRAND)))
print('source %.1f MB -> optimised %.1f MB' % (total_before / 1048576, total_after / 1048576))
print('urls mapped: %d' % len(media))
