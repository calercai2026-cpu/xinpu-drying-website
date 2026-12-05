#!/usr/bin/env python3
"""Add a news article or a solution case to the site content.

Every uploaded picture is turned into two derivatives:
  cover  a uniform crop used by the list pages (news 16:10, cases 4:3)
  body   the full picture, width limited, used inside the article

Both derivatives are written as WebP inside a byte budget, so the original
upload is never stored and never shipped to the server.

News:
  python3 tools/add_content.py --type news --title "Title" --date 2026-12-05 \
      --category company-news --summary "One or two sentences" --body body.md \
      [--image photo.jpg ...] [--thumb cover.jpg] [--focus 0.5,0.4]

Case:
  python3 tools/add_content.py --type case --title "Title" \
      --industry lithium-battery-materials --summary "..." --body body.md [--image photo.jpg]
"""
import argparse
import datetime
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'src', 'content')
IMAGES = os.path.join(ROOT, 'docs', 'assets', 'img')

# role -> (ratio, pixel width, pixel height, byte budget)
COVER_RULES = {
    'news': ((16, 10), 800, 500, 80 * 1024),
    'case': ((4, 3), 800, 600, 90 * 1024),
}
BODY_RULE = {'max_width': 1600, 'max_bytes': 250 * 1024}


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


def open_image(path):
    from PIL import Image
    im = Image.open(path)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        im = bg.convert('RGB')
    else:
        im = im.convert('RGB')
    return im


def encode(im, quality):
    buf = io.BytesIO()
    im.save(buf, 'WEBP', quality=quality, method=6)
    return buf.getvalue()


def encode_budget(im, max_bytes, quality=80, floor=52):
    """Encode as WebP and lower the quality until the file fits the budget."""
    data = encode(im, quality)
    while len(data) > max_bytes and quality > floor:
        quality -= 8
        data = encode(im, quality)
    return data, quality


def write(rel, data):
    target = os.path.join(ROOT, 'docs', rel)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, 'wb') as fh:
        fh.write(data)
    return len(data)


def make_cover(path, rel, rule, focus=(0.5, 0.5)):
    from PIL import Image, ImageOps
    (rw, rh), width, height, budget = rule
    im = open_image(path)
    cropped = ImageOps.fit(im, (width, height), method=Image.LANCZOS, centering=focus)
    data, quality = encode_budget(cropped, budget)
    size = write(rel, data)
    return size, quality, cropped.size


def make_body(path, rel):
    from PIL import Image
    im = open_image(path)
    if im.width > BODY_RULE['max_width']:
        ratio = BODY_RULE['max_width'] / im.width
        im = im.resize((BODY_RULE['max_width'], max(1, round(im.height * ratio))), Image.LANCZOS)
    data, quality = encode_budget(im, BODY_RULE['max_bytes'])
    while len(data) > BODY_RULE['max_bytes'] and im.width > 900:
        im = im.resize((int(im.width * 0.85), int(im.height * 0.85)), Image.LANCZOS)
        data, quality = encode_budget(im, BODY_RULE['max_bytes'])
    size = write(rel, data)
    return size, quality, im.size


def body_of(args):
    text = open(args.body, encoding='utf-8').read() if args.body else args.text
    if not text:
        raise SystemExit('no body given')
    if args.body and args.body.lower().endswith('.html'):
        return text
    return md_to_html(text)


def apply_image_map(body_html, mapping):
    def repl(match):
        src = match.group(1)
        if src in mapping:
            return 'src="%s"' % mapping[src]
        return match.group(0)
    return re.sub(r'src="([^"]+)"', repl, body_html)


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
    ap.add_argument('--focus', default='0.5,0.5', help='crop focus of the cover, e.g. 0.5,0.4')
    args = ap.parse_args()

    kind = 'news' if args.type == 'news' else 'case'
    rule = COVER_RULES[kind]
    slug = slugify(args.title)
    focus = tuple(float(x) for x in args.focus.split(','))

    body_html = body_of(args)
    mapping = {}
    body_files = []
    report = []
    for i, path in enumerate(args.image, start=1):
        body_rel = 'assets/img/%s/%s-%d.webp' % (kind, slug, i)
        size, quality, dims = make_body(path, body_rel)
        mapping[os.path.basename(path)] = body_rel
        mapping[path] = body_rel
        body_files.append(body_rel)
        report.append('body  %-46s %6.0f KB  q%d  %dx%d' % (body_rel, size / 1024, quality, dims[0], dims[1]))

    cover_rel = ''
    if args.thumb:
        cover_rel = 'assets/img/%s/%s-cover.webp' % (kind, slug)
        size, quality, dims = make_cover(args.thumb, cover_rel, rule, focus)
        report.append('cover %-46s %6.0f KB  q%d  %dx%d' % (cover_rel, size / 1024, quality, dims[0], dims[1]))
    elif args.image:
        cover_rel = 'assets/img/%s/%s-cover.webp' % (kind, slug)
        size, quality, dims = make_cover(args.image[0], cover_rel, rule, focus)
        report.append('cover %-46s %6.0f KB  q%d  %dx%d' % (cover_rel, size / 1024, quality, dims[0], dims[1]))

    body_html = apply_image_map(body_html, mapping)

    if args.type == 'news':
        data = load('news.json')
        cat = next((c for c in data['categories'] if c['slug'] == args.category), None)
        if not cat:
            raise SystemExit('unknown news category %r' % args.category)
        slug = unique_slug(data, slug)
        item = {
            'id': str(max([int(a['id']) for a in data['items']] + [0]) + 1),
            'slug': slug,
            'title': args.title,
            'category': cat['slug'],
            'date': args.date,
            'summary': args.summary,
            'thumb': cover_rel,
            'body_html': body_html,
            'body_images': body_files,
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
        slug = unique_slug(data, slug)
        item = {
            'id': str(max([int(p['id']) for p in data['items']] + [0]) + 1),
            'slug': slug,
            'title': args.title,
            'source_title': args.title,
            'industry': ind['slug'],
            'summary': args.summary,
            'thumb': cover_rel,
            'body_html': body_html,
            'body_images': body_files,
            'meta_title': '%s | Xinpu Drying' % args.title,
            'meta_description': args.summary[:155],
            'source_url': 'https://calercai2026-cpu.github.io/xinpu-drying-website/solutions/%s/%s/' % (ind['slug'], slug),
        }
        data['items'].insert(0, item)
        ind['projects'].insert(0, slug)
        save('solutions.json', data)
        print('case added -> docs/solutions/%s/%s/index.html' % (ind['slug'], slug))

    for line in report:
        print(line)
    print('next: python3 src/build.py && python3 tools/check_site.py && python3 tools/sync_assets.py')


if __name__ == '__main__':
    main()
