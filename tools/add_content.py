#!/usr/bin/env python3
"""Add a news article or a solution case to the site content.

News:
  python3 tools/add_content.py --type news --title "Title" --date 2026-12-05 \
      --category company-news --summary "One or two sentences" --body body.md \
      [--image photo.jpg ...] [--thumb cover.jpg]

Case:
  python3 tools/add_content.py --type case --title "Title" \
      --industry lithium-battery-materials --summary "..." --body body.md [--image photo.jpg]

--body takes a Markdown (.md) or HTML (.html) file; plain text becomes paragraphs.
Images are converted to WebP inside docs/assets/img/ and referenced from the body.
"""
import argparse
import datetime
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'src', 'content')
IMAGES = os.path.join(ROOT, 'docs', 'assets', 'img')


def load(name):
    with open(os.path.join(CONTENT, name), encoding='utf-8') as fh:
        return json.load(fh)


def save(name, data):
    with open(os.path.join(CONTENT, name), 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
        fh.write('\n')


def slugify(text):
    slug = re.sub(r'[^a-z0-9]+', '-', (text or '').lower()).strip('-')
    return slug or 'item-' + datetime.date.today().strftime('%Y%m%d')


def md_to_html(text):
    """Small Markdown subset: headings, lists, quotes, images, links, bold, italic."""
    out = []
    for block in re.split(r'\n{2,}', text.strip()):
        block = block.strip()
        if not block:
            continue
        lines = block.split('\n')
        if all(line.startswith('- ') for line in lines):
            items = ''.join('<li>%s</li>' % inline(line[2:].strip()) for line in lines)
            out.append('<ul>%s</ul>' % items)
        elif all(re.match(r'^\d+[.)]\s', line) for line in lines):
            items = ''.join('<li>%s</li>' % inline(re.sub(r'^\d+[.)]\s+', '', line).strip()) for line in lines)
            out.append('<ol>%s</ol>' % items)
        elif all(line.startswith('> ') for line in lines):
            out.append('<blockquote><p>%s</p></blockquote>' % inline(' '.join(line[2:].strip() for line in lines)))
        elif re.match(r'^#{1,4}\s', lines[0]) and len(lines) == 1:
            level = len(lines[0]) - len(lines[0].lstrip('#'))
            out.append('<h%d>%s</h%d>' % (min(level + 1, 4), inline(lines[0].lstrip('#').strip()), min(level + 1, 4)))
        else:
            out.append('<p>%s</p>' % inline(' '.join(line.strip() for line in lines)))
    return '\n'.join(out)


def inline(text):
    text = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)\)', r'<img src="\2" alt="\1" loading="lazy" decoding="async">', text)
    text = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', r'<a href="\2">\1</a>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', text)
    return text


def optimize_image(path, kind, name):
    from PIL import Image
    im = Image.open(path)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        im = bg.convert('RGB')
    else:
        im = im.convert('RGB')
    if im.width > 1600:
        ratio = 1600 / im.width
        im = im.resize((1600, max(1, round(im.height * ratio))), Image.LANCZOS)
    folder = os.path.join(IMAGES, kind)
    os.makedirs(folder, exist_ok=True)
    rel = 'assets/img/%s/%s.webp' % (kind, name)
    im.save(os.path.join(ROOT, 'docs', rel), 'WEBP', quality=82, method=6)
    return rel


def collect_images(paths, kind, slug):
    mapping = {}
    made = []
    for i, path in enumerate(paths, start=1):
        rel = optimize_image(path, kind, '%s-%d-%s' % (kind, i, slug))
        mapping[os.path.basename(path)] = rel
        mapping[path] = rel
        made.append(rel)
    return mapping, made


def apply_image_map(body_html, mapping):
    def repl(match):
        src = match.group(1)
        if src in mapping:
            return 'src="%s"' % mapping[src]
        return match.group(0)
    return re.sub(r'src="([^"]+)"', repl, body_html)


def body_of(args):
    text = open(args.body, encoding='utf-8').read() if args.body else args.text
    if not text:
        raise SystemExit('no body given')
    if args.body and args.body.lower().endswith('.html'):
        return text
    return md_to_html(text)


def unique_slug(data, wanted):
    used = {item['slug'] for item in data['items']}
    slug, i = wanted, 2
    while slug in used:
        slug = '%s-%d' % (wanted, i)
        i += 1
    return slug


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--type', choices=['news', 'case'], required=True)
    ap.add_argument('--title', required=True)
    ap.add_argument('--summary', required=True)
    ap.add_argument('--body')
    ap.add_argument('--text', help='body text instead of a file')
    ap.add_argument('--date', default=datetime.date.today().isoformat())
    ap.add_argument('--category', default='company-news', help='news category slug')
    ap.add_argument('--industry', default='lithium-battery-materials', help='solution industry slug')
    ap.add_argument('--image', action='append', default=[])
    ap.add_argument('--thumb')
    args = ap.parse_args()

    kind = 'news' if args.type == 'news' else 'case'
    body_html = body_of(args)
    mapping, made = collect_images(args.image, kind, slugify(args.title))
    if args.thumb:
        thumb_rel = optimize_image(args.thumb, kind, '%s-thumb-%s' % (kind, slugify(args.title)))
    elif made:
        thumb_rel = made[0]
    else:
        thumb_rel = ''
    body_html = apply_image_map(body_html, mapping)

    if args.type == 'news':
        data = load('news.json')
        cat = next((c for c in data['categories'] if c['slug'] == args.category), None)
        if not cat:
            raise SystemExit('unknown news category %r' % args.category)
        slug = unique_slug(data, slugify(args.title))
        item = {
            'id': str(max([int(a['id']) for a in data['items']] + [0]) + 1),
            'slug': slug,
            'title': args.title,
            'category': cat['slug'],
            'date': args.date,
            'summary': args.summary,
            'thumb': thumb_rel,
            'body_html': body_html,
            'body_images': made,
            'meta_title': '%s | Xinpu Drying' % args.title,
            'meta_description': args.summary[:155],
            'source_url': 'https://calercai2026-cpu.github.io/xinpu-drying-website/news/%s/' % slug,
        }
        data['items'].insert(0, item)
        cat['articles'].insert(0, slug)
        save('news.json', data)
        print('news added -> docs/news/%s/index.html' % slug)
    else:
        data = load('solutions.json')
        ind = next((x for x in data['industries'] if x['slug'] == args.industry), None)
        if not ind:
            raise SystemExit('unknown industry %r' % args.industry)
        slug = unique_slug(data, slugify(args.title))
        item = {
            'id': str(max([int(p['id']) for p in data['items']] + [0]) + 1),
            'slug': slug,
            'title': args.title,
            'source_title': args.title,
            'industry': ind['slug'],
            'summary': args.summary,
            'thumb': thumb_rel,
            'body_html': body_html,
            'body_images': made,
            'meta_title': '%s | Xinpu Drying' % args.title,
            'meta_description': args.summary[:155],
            'source_url': 'https://calercai2026-cpu.github.io/xinpu-drying-website/solutions/%s/%s/' % (ind['slug'], slug),
        }
        data['items'].insert(0, item)
        ind['projects'].insert(0, slug)
        save('solutions.json', data)
        print('case added -> docs/solutions/%s/%s/index.html' % (ind['slug'], slug))

    if made:
        print('new images: %s' % ', '.join(made))
    print('next: python3 src/build.py && python3 tools/check_site.py && python3 tools/sync_assets.py --push')


if __name__ == '__main__':
    main()
