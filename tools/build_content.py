#!/usr/bin/env python3
"""Turn the raw extraction (source/content.json) into the site's content files.

Usage:  python3 tools/build_content.py [SOURCE_DIR]

SOURCE_DIR defaults to ./source and must contain content.json, honor_urls.json
and equipment_urls.json produced by tools/extract_source.py.

Output: src/content/{products,solutions,news,honors,equipment,redirects}.json
The editorial copy that is not derived from the source site lives in
src/content/site.json and src/content/pages.json (hand maintained).
"""
import json
import os
import re
import sys

from bs4 import BeautifulSoup, NavigableString

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'source')
OUT = os.path.join(ROOT, 'src', 'content')

data = json.load(open(os.path.join(SRC, 'content.json'), encoding='utf-8'))

# ---------------------------------------------------------------- helpers

SMALL = {'a', 'an', 'and', 'as', 'at', 'but', 'by', 'for', 'from', 'in', 'into', 'nor', 'of', 'on', 'onto',
         'or', 'over', 'per', 'the', 'to', 'up', 'via', 'with', 'vs'}
ACRONYMS = {'LFP', 'PVDF', 'PTFE', 'SCR', 'GMP', 'DCS', 'ASME', 'LPG', 'DMF', 'NB', 'CE', 'EAC', 'ISO', 'PLC',
            'R&D', '3D', 'A2', 'U', 'S', 'II', 'III', 'IV'}


def title_case(text):
    words = text.split(' ')
    out = []
    for i, word in enumerate(words):
        parts = word.split('-')
        new_parts = []
        for j, part in enumerate(parts):
            core = part.strip('()')
            if core.upper() in ACRONYMS:
                new_parts.append(part.replace(core, core.upper()))
            elif core.lower() in SMALL and i not in (0, len(words) - 1) and j == 0 and not part.startswith('('):
                new_parts.append(part.lower())
            elif part:
                new_parts.append(part[:1].upper() + part[1:])
            else:
                new_parts.append(part)
        out.append('-'.join(new_parts))
    return ' '.join(out)


def slugify(text, max_len=70):
    text = text.replace('Φ', ' phi ').replace('φ', ' phi ')
    text = re.sub(r"['’]s\b", 's', text)
    slug = re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')
    if len(slug) > max_len:
        slug = slug[:max_len].rsplit('-', 1)[0]
        while slug.split('-')[-1] in SMALL:
            slug = slug.rsplit('-', 1)[0]
    return slug.strip('-')


def clean_spaces(text):
    return re.sub(r'\s+', ' ', text or '').strip()


def clip(text, limit=155):
    text = clean_spaces(text)
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(' ', 1)[0]
    return cut.rstrip(',;:') + '...'


def is_unavailable(url):
    """WeChat CDN images return a 'not allowed' placeholder and cannot be reused."""
    return not url or 'qpic.cn' in url


BULLET = re.compile(r'^\s*[◎●•★◆▶√※]\s*')
ARTIFACT_PARAS = {
    'END', 'Follow us', 'Contact number: 13337886008', 'Read more',
    'END Follow us Contact number: 13337886008', 'END Follow us', 'Contact number: 13337886008 END',
    'www.jsxpdrying.com', 'END Follow us Contact number: 13337886008.',
}
ARTIFACT_TAIL = re.compile(r'\s*END\s*Follow us\s*Contact number:\s*13337886008\.?\s*$', re.I)


def strip_bullet(p):
    """Remove the leading bullet glyph from a paragraph, in place."""
    for node in p.descendants:
        if isinstance(node, NavigableString):
            stripped = BULLET.sub('', str(node), count=1)
            if stripped != str(node):
                node.replace_with(stripped)
                return True
            if str(node).strip():
                return False
    return False


def trim_ws(el):
    texts = el.find_all(string=True)
    for t in texts:
        new = re.sub(r'\s+', ' ', str(t))
        if new != str(t):
            t.replace_with(new)
    texts = el.find_all(string=True)
    if texts:
        if str(texts[0]) != str(texts[0]).lstrip():
            texts[0].replace_with(str(texts[0]).lstrip())
        texts = el.find_all(string=True)
    if texts:
        if str(texts[-1]) != str(texts[-1]).rstrip():
            texts[-1].replace_with(str(texts[-1]).rstrip())


def drop_empty_inline(el):
    for tag in el.find_all(['strong', 'b', 'em', 'i', 'span']):
        if not tag.get_text(strip=True) and not tag.find('img'):
            tag.decompose()


def para_is_bullet(p):
    return bool(BULLET.match(p.get_text(' ', strip=True)))


def para_is_heading(p):
    if p.find('img') or p.find('br'):
        return False
    text = p.get_text(' ', strip=True)
    if not text or len(text) > 70 or BULLET.match(text):
        return False
    strongs = p.find_all(['strong', 'b'])
    if len(strongs) != 1:
        return False
    if clean_spaces(strongs[0].get_text(' ', strip=True)) != clean_spaces(text):
        return False
    return True


def enhance_body(body_html, title):
    """Return (html, image_urls) with semantic headings, lists and alt text."""
    soup = BeautifulSoup(body_html or '', 'lxml')
    root = soup.body or soup
    # drop artifact paragraphs
    for p in root.find_all(['p', 'section', 'div']):
        text = p.get_text(' ', strip=True)
        if text in ARTIFACT_PARAS:
            p.decompose()
            continue
        if ARTIFACT_TAIL.search(text) and len(text) < 260:
            for node in p.descendants:
                if isinstance(node, NavigableString) and ARTIFACT_TAIL.search(str(node)):
                    node.replace_with(ARTIFACT_TAIL.sub('', str(node)))
    # top level transformation
    nodes = [n for n in root.children if getattr(n, 'name', None) or (isinstance(n, NavigableString) and str(n).strip())]
    bullet_run = []

    def flush():
        if not bullet_run:
            return
        ul = soup.new_tag('ul')
        bullet_run[0].insert_before(ul)
        for p in bullet_run:
            li = soup.new_tag('li')
            strip_bullet(p)
            for child in list(p.contents):
                li.append(child)
            drop_empty_inline(li)
            ul.append(li)
            p.extract()
        bullet_run.clear()

    for st in root.find_all('strong'):
        if len(st.find_all('strong')) == 1 and not st.get_text(' ', strip=True).replace(st.find('strong').get_text(' ', strip=True), '').strip():
            st.find('strong').unwrap()
    for idx, node in enumerate(nodes):
        if getattr(node, 'name', None) == 'p' and not node.find_parent('table'):
            if para_is_bullet(node):
                bullet_run.append(node)
                continue
            flush()
            label = clean_spaces(node.get_text(' ', strip=True))
            nxt = nodes[idx + 1] if idx + 1 < len(nodes) else None
            if re.match(r'^(NO\.?\s*\d+|\d+\.)$', label, re.I) and nxt is not None and getattr(nxt, 'name', None) == 'p' \
                    and not para_is_bullet(nxt) and 0 < len(nxt.get_text(' ', strip=True)) <= 70 and not nxt.find('img'):
                heading = soup.new_tag('h2')
                heading.string = '%s %s' % (label.rstrip('.'), clean_spaces(nxt.get_text(' ', strip=True)))
                node.insert_before(heading)
                node.extract()
                nxt.extract()
                continue
            if para_is_heading(node):
                node.name = 'h2'
                for st in node.find_all(['strong', 'b']):
                    st.unwrap()
                node.string = clean_spaces(node.get_text(' ', strip=True))
        else:
            flush()
    flush()
    # the page template supplies the single H1, so body headings start at H2
    def norm_heading(text):
        return re.sub(r'[^a-z0-9]+', '', (text or '').lower())

    norm_title = norm_heading(title)
    for el in root.find_all('h1'):
        text = clean_spaces(el.get_text(' ', strip=True))
        if norm_title and norm_title in norm_heading(text):
            el.decompose()  # repeats the page title
        else:
            el.name = 'h2'
    # tidy paragraphs and images
    for img in root.find_all('img'):
        if is_unavailable(img.get('src')):
            img.decompose()
    last_heading = ''
    images = []
    for el in root.find_all(['h2', 'p', 'img', 'li']):
        if el.name == 'h2':
            last_heading = el.get_text(' ', strip=True)
        elif el.name == 'img':
            url = el.get('src')
            images.append(url)
            caption = last_heading or 'figure %d' % len(images)
            el.attrs = {'src': url, 'alt': '%s - %s' % (title, caption.lower()), 'loading': 'lazy', 'decoding': 'async'}
    for el in root.find_all(['h2', 'p', 'li', 'td', 'th']):
        if el.name in ('h2', 'p', 'li'):
            trim_ws(el)
    for el in root.find_all(['p', 'li', 'h2']):
        if not el.get_text(strip=True) and not el.find('img'):
            el.decompose()
    # tables get a scroll wrapper
    for table in root.find_all('table'):
        wrap = soup.new_tag('div', attrs={'class': 'table-scroll'})
        table.insert_before(wrap)
        wrap.append(table)
    html_out = ''.join(str(c) for c in root.children).strip()
    html_out = re.sub(r'(<h2>[^<]{1,70})</h2>', r'\1</h2>', html_out)
    return html_out, images


# ---------------------------------------------------------------- products

CATEGORY_BY_SOURCE = {
    'Drying equipment series': 'drying-equipment',
    'Rotary & Mesh-Belt Calcination Equipment': 'calcination-equipment',
    'Closed-loop drying equipment series': 'closed-loop-drying',
    'Combustion equipment': 'combustion-equipment',
    'Auxiliary equipment': 'auxiliary-equipment',
}

PRODUCT_SLUGS = {
    2: 'centrifugal-spray-dryer', 3: 'rotary-flash-dryer', 4: 'rotary-drum-dryer',
    5: 'single-layer-belt-dryer', 6: 'hollow-paddle-dryer', 7: 'pressure-spray-dryer',
    8: 'vibrating-fluidized-bed-dryer', 9: 'airflow-dryer', 10: 'spray-cooling-granulation',
    11: 'horizontal-fluidized-bed-dryer', 12: 'vertical-fluidized-bed-dryer', 13: 'spiral-vibration-dryer',
    14: 'hot-air-circulating-oven', 15: 'barrel-heating-insulation-oven', 16: 'multi-layer-belt-dryer',
    17: 'continuous-rotary-kiln', 18: 'continuous-rotary-atmosphere-furnace',
    19: 'mesh-belt-calcination-oven', 20: 'box-type-calcination-oven',
    21: 'closed-loop-spray-drying-system', 22: 'closed-loop-flash-drying-system',
    23: 'closed-loop-rotary-kiln-drying-system', 24: 'closed-loop-fluidized-bed-drying-system',
    25: 'baghouse-dust-collector', 26: 'hot-air-furnace', 27: 'finned-radiator',
    28: 'reciprocating-grate', 29: 'scale-type-chain-grate', 30: 'ordinary-chain-grate',
    31: 'live-core-chain-grate',
}

CATEGORIES = [
    {
        'slug': 'drying-equipment',
        'name': 'Drying Equipment',
        'source_name': 'Drying equipment series',
        'title': 'Drying Equipment - Spray Dryers, Flash Dryers, Paddle Dryers',
        'description': "Jiangsu Xinpu's drying equipment series covers spray dryers such as centrifugal spray dryers, flash dryers and paddle dryers, with complete models and stable performance. Customization on demand is available.",
        'image': 'https://img03.71360.com/w3/6p80ex/20260811/eb7c17c3d06676d9a8ab34b53fe1c3c6.png',
        'source_url': 'https://en.jsxpdrying.com/product-200000.html',
    },
    {
        'slug': 'calcination-equipment',
        'name': 'Rotary & Mesh-Belt Calcination Equipment',
        'source_name': 'Rotary & Mesh-Belt Calcination Equipment',
        'title': 'Rotary Kiln & Mesh-Belt Calcination Equipment',
        'description': 'Jiangsu Xinpu Drying supplies rotary kiln calcination equipment such as rotary kilns, mesh belt kiln calcination furnaces and rotary calcination furnaces, serving lithium battery material and catalyst calcination processes with low energy consumption. Customization is supported.',
        'image': 'https://img03.71360.com/w3/6p80ex/20260811/e22ffe4fa7cb5ca398a494b118303db5.png',
        'source_url': 'https://en.jsxpdrying.com/product-200001.html',
    },
    {
        'slug': 'closed-loop-drying',
        'name': 'Closed-Loop Drying Systems',
        'source_name': 'Closed-loop drying equipment series',
        'title': 'Closed-Loop Drying Equipment - Closed-Circuit Spray Dryers',
        'description': 'Jiangsu Xinpu Drying supplies closed-circuit drying equipment. The closed-circuit spray dryer is suitable for solvent recovery drying and the drying of easily oxidized materials, offering sealed and energy-efficient operation. Customization is supported.',
        'image': 'https://img03.71360.com/w3/6p80ex/20260818/2d67438ee9d26283695ab0835c8c31dc.png',
        'source_url': 'https://en.jsxpdrying.com/product-200002.html',
    },
    {
        'slug': 'combustion-equipment',
        'name': 'Combustion Equipment',
        'source_name': 'Combustion equipment',
        'title': 'Combustion Equipment - Grates for Drying & Calcination Lines',
        'description': 'Jiangsu Xinpu Drying Engineering Technology Co., Ltd. supplies combustion equipment for drying systems, compatible with rotary kilns and dryer heat sources. Non-standard customization, combustion equipment solutions and quotations are available for the chemical, new energy and environmental protection industries.',
        'image': 'https://img03.71360.com/w3/6p80ex/20260818/c25bc0a021cabd5305f697af14b38b24.png',
        'source_url': 'https://en.jsxpdrying.com/product-200005.html',
    },
    {
        'slug': 'auxiliary-equipment',
        'name': 'Auxiliary Equipment',
        'source_name': 'Auxiliary equipment',
        'title': 'Drying Auxiliary Equipment - Hot Air Furnaces, Bag Filters',
        'description': 'Jiangsu Xinpu Drying supplies drying auxiliary equipment and supporting products such as hot air furnaces and bag filters, available in complete specifications and highly compatible with drying mainframes. Customization is supported.',
        'image': 'https://img03.71360.com/w3/6p80ex/20260811/9013d79a170cc0aabaab2b458ef6c756.png',
        'source_url': 'https://en.jsxpdrying.com/product-200004.html',
    },
    {
        'slug': 'non-standard-equipment',
        'name': 'Non-Standard & Special Equipment',
        'source_name': 'Non-standard Drying Equipment',
        'title': 'Non-Standard Drying Equipment & Custom Pressure Vessels',
        'description': 'Jiangsu Xinpu Drying focuses on the R&D and production of custom drying equipment and special drying equipment, providing non-standard drying equipment designed on demand according to material working conditions, with reliable quality and complete after-sales service.',
        'image': 'https://img03.71360.com/w3/6p80ex/20260818/c25bc0a021cabd5305f697af14b38b24.png',
        'source_url': 'https://en.jsxpdrying.com/product-200003.html',
        'built_to_order': [
            {
                'name': 'Industrial Boilers',
                'description': 'Industrial boilers of various specifications to match the heat source of drying systems. Boiler models can be selected according to your needs, with non-standard customized complete solutions and quotations.',
                'source_url': 'https://en.jsxpdrying.com/product-200006.html',
            },
            {
                'name': 'Vacuum Cookers',
                'description': 'Vacuum cookers are supplied as part of Xinpu\'s non-standard equipment range and are built to order to match the process and heat source of your drying system.',
                'source_url': 'https://en.jsxpdrying.com/product-200007.html',
            },
            {
                'name': 'Autoclaves',
                'description': 'Horizontal pressure vessels for the autoclaving and curing of new materials and chemical building materials, with temperature-controlled, pressure-stabilized and vacuum control systems. Custom specifications are available.',
                'source_url': 'https://en.jsxpdrying.com/product-200008.html',
            },
        ],
    },
]

products = []
for p in data['products']:
    pid = p['id']
    src_cat = p['category']['name'] if p['category'] else ''
    cat = CATEGORY_BY_SOURCE.get(src_cat)
    if not cat:
        raise SystemExit('unknown category %r for product %s' % (src_cat, pid))
    title = title_case(p['title'])
    slug = PRODUCT_SLUGS[pid]
    body, body_images = enhance_body(p['body_html'], title)
    gallery = [u for u in p['gallery'] if not is_unavailable(u)]
    gallery_alt = [title] + ['%s - view %d' % (title, i + 1) for i in range(1, len(gallery))]
    summary = clean_spaces(p['summary'])
    products.append({
        'id': pid,
        'slug': slug,
        'title': title,
        'source_title': p['title'],
        'category': cat,
        'summary': summary,
        'gallery': gallery,
        'gallery_alt': gallery_alt,
        'body_html': body,
        'body_images': body_images,
        'meta_title': '%s | Xinpu Drying' % title,
        'meta_description': clip(summary or title),
        'source_url': 'https://en.jsxpdrying.com/' + p['src'],
    })

for c in CATEGORIES:
    c['products'] = [p['slug'] for p in products if p['category'] == c['slug']]

products.sort(key=lambda p: p['id'])
json.dump({'categories': CATEGORIES, 'items': products}, open(os.path.join(OUT, 'products.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- solutions

INDUSTRIES = [
    {
        'slug': 'lithium-battery-materials',
        'name': 'Lithium Battery Materials',
        'source_name': 'Lithium battery materials industry',
        'title': 'Drying & Calcination Solutions for Lithium Battery Materials',
        'description': 'Drying and calcination lines for lithium iron phosphate, ferric phosphate, lithium carbonate and battery recycling, from electrolyte removal to high-temperature calcination.',
        'image': 'https://img03.71360.com/w3/6p80ex/20260811/a51890bc90664e5c84ce6081d002d94f.png',
        'source_url': 'https://en.jsxpdrying.com/case-8.html',
    },
    {
        'slug': 'catalyst',
        'name': 'Catalyst',
        'source_name': 'Catalyst industry',
        'title': 'Drying & Calcination Solutions for the Catalyst Industry',
        'description': 'Spray drying, flash drying and rotary kiln calcination lines for SCR catalysts, petrochemical catalysts, hydrogenation catalysts and molecular sieve catalysts.',
        'image': 'https://img03.71360.com/w3/6p80ex/20260811/7d2de6ac19d281f35958d426cae3f66f.png',
        'source_url': 'https://en.jsxpdrying.com/case-9.html',
    },
    {
        'slug': 'environmental-protection',
        'name': 'Environmental Protection',
        'source_name': 'Environmental protection industry',
        'title': 'Drying & Calcination Solutions for Environmental Protection',
        'description': 'Rotary kilns for the hot desorption of oily sludge and for the resource utilization of waste salt, turning industrial waste into recoverable material.',
        'image': 'https://img03.71360.com/w3/6p80ex/20260811/23e8efcb4e2e1e3718104d6ca07ef94e.png',
        'source_url': 'https://en.jsxpdrying.com/case-10.html',
    },
    {
        'slug': 'fluorochemical',
        'name': 'Fluorochemical',
        'source_name': 'Fluorochemical industry',
        'title': 'Drying Solutions for the Fluorochemical Industry',
        'description': 'Dedicated flash dryers and ovens for PVDF, PTFE and other fluoropolymers, engineered for high purity, low residual moisture and clean-room grade air filtration.',
        'image': 'https://img03.71360.com/w3/6p80ex/20260811/70c8e61f1af38be296a9a9077d3440d7.png',
        'source_url': 'https://en.jsxpdrying.com/case-11.html',
    },
]

PROJECT_SLUGS = {
    19: 'pvdf-flash-dryer', 20: 'ptfe-oven', 21: 'oily-sludge-hot-desorption-rotary-kiln',
    22: 'waste-salt-recycling-rotary-kiln', 23: 'hydrogenation-catalyst-spray-drying-rotary-kiln-line',
    24: 'molecular-sieve-catalyst-flash-drying-rotary-kiln-line', 25: 'electrolyte-removal-rotary-drying',
    26: 'lithium-carbonate-drying-rotary-kiln', 27: 'lithium-iron-phosphate-spray-dryer-unit',
    28: 'ferric-phosphate-flash-drying-rotary-calcination-line',
}
PROJECT_TITLES = {
    19: 'PVDF Dedicated Flash Dryer', 20: 'PTFE Oven', 21: 'Rotary Kiln for Hot Desorption of Oily Sludge',
    22: 'Rotary Kiln for Waste Salt Resource Utilization',
    23: 'Hydrogenation Catalyst Spray Drying + Rotary Kiln Production Line',
    24: 'Molecular Sieve Catalyst Flash Drying + Rotary Kiln Production Line',
    25: 'Electrolyte Removal Rotary Drying', 26: 'Lithium Carbonate Drying Rotary Kiln',
    27: 'Lithium Iron Phosphate Spray Dryer Unit',
    28: 'Ferric Phosphate Rotary Flash Drying + Rotary Calcination Furnace Production Line',
}
INDUSTRY_BY_SOURCE = {i['source_name']: i['slug'] for i in INDUSTRIES}

list_thumbs = {}
for page, items in data['lists'].items():
    for it in items:
        if it.get('img'):
            list_thumbs[it['href'].lstrip('/')] = it['img']

projects = []
for c in data['cases']:
    cid = c['id']
    ind = INDUSTRY_BY_SOURCE.get(c['group'])
    if not ind:
        raise SystemExit('unknown industry %r for case %s' % (c['group'], cid))
    title = PROJECT_TITLES[cid]
    body, body_images = enhance_body(c['body_html'], title)
    summary = clean_spaces(c['summary'])
    thumb = list_thumbs.get(c['src'])
    projects.append({
        'id': cid,
        'slug': PROJECT_SLUGS[cid],
        'title': title,
        'source_title': c['title'],
        'industry': ind,
        'summary': summary,
        'thumb': thumb,
        'body_html': body,
        'body_images': body_images,
        'meta_title': '%s | Xinpu Drying' % title,
        'meta_description': clip(summary or title),
        'source_url': 'https://en.jsxpdrying.com/' + c['src'],
    })
for i in INDUSTRIES:
    i['projects'] = [p['slug'] for p in projects if p['industry'] == i['slug']]
projects.sort(key=lambda p: p['id'])
json.dump({'industries': INDUSTRIES, 'items': projects}, open(os.path.join(OUT, 'solutions.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- news

NEWS_CATEGORIES = [
    {'slug': 'company-news', 'name': 'Company News', 'source_name': 'Company News',
     'description': 'Project deliveries, exhibitions, technology milestones and partnerships from Jiangsu Xinpu Drying Engineering Technology Co., Ltd.'},
    {'slug': 'industry-news', 'name': 'Industry News', 'source_name': 'Industry News',
     'description': 'Operating guidance and application notes on industrial drying and calcination equipment.'},
]
NEWS_CAT_BY_SOURCE = {c['source_name']: c['slug'] for c in NEWS_CATEGORIES}

articles = []
used_slugs = set()
for a in data['articles']:
    aid = a['id']
    cat = NEWS_CAT_BY_SOURCE.get(a['group'])
    if not cat:
        raise SystemExit('unknown news category %r for article %s' % (a['group'], aid))
    title = clean_spaces(a['title'])
    slug = slugify(title)
    while slug in used_slugs:
        slug += '-' + str(aid)
    used_slugs.add(slug)
    body, body_images = enhance_body(a['body_html'], title)
    summary = clean_spaces(a['summary'])
    date = (a['info'][0][:10] if a['info'] else '')
    thumb = a['meta'].get('og_image') or list_thumbs.get(a['src'])
    if is_unavailable(thumb):
        thumb = None
    articles.append({
        'id': aid,
        'slug': slug,
        'title': title,
        'category': cat,
        'date': date,
        'summary': summary,
        'thumb': thumb,
        'body_html': body,
        'body_images': body_images,
        'meta_title': '%s | Xinpu Drying' % clip(title, 60),
        'meta_description': clip(summary or title),
        'source_url': 'https://en.jsxpdrying.com/' + a['src'],
    })
articles.sort(key=lambda a: a['date'], reverse=True)
for c in NEWS_CATEGORIES:
    c['articles'] = [a['slug'] for a in articles if a['category'] == c['slug']]
json.dump({'categories': NEWS_CATEGORIES, 'items': articles}, open(os.path.join(OUT, 'news.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- honors & equipment galleries

honor_urls = json.load(open(os.path.join(SRC, 'honor_urls.json'), encoding='utf-8'))
HONOR_CAPTIONS = [
    ('Changzhou High-Tech Product Certificate', 'Issued by the Changzhou Science and Technology Bureau for a high-tech product of Jiangsu Xinpu Drying Engineering Technology Co., Ltd.', 'enterprise'),
    ('National High-Tech Enterprise Certificate', 'Jiangsu Xinpu Drying Engineering Technology Co., Ltd., 2022.', 'enterprise'),
    ('ISO 9001 Quality Management System Certificate', 'Quality management system certification for the design and manufacture of drying equipment.', 'iso'),
    ('ISO 45001 Occupational Health and Safety Management System Certificate', 'Occupational health and safety management system certification.', 'iso'),
    ('ISO 14001 Environmental Management System Certificate', 'Environmental management system certification.', 'iso'),
    ('ISO 9001 Quality Management System Certificate (English)', 'Quality management system certification, English version.', 'iso'),
    ('ISO 45001 Occupational Health and Safety Management System Certificate (English)', 'Occupational health and safety management system certification, English version.', 'iso'),
    ('ISO 14001 Environmental Management System Certificate (English)', 'Environmental management system certification, English version.', 'iso'),
    ('Utility Model Patent Certificate', 'Stirring device for a flash dryer. Patentee: Jiangsu Xinpu Drying Engineering Technology Co., Ltd.', 'ip'),
    ('Invention Patent Certificate', 'Invention patent held by Jiangsu Xinpu Drying Engineering Technology Co., Ltd.', 'ip'),
    ('Utility Model Patent Certificate', 'Utility model patent held by Jiangsu Xinpu Drying Engineering Technology Co., Ltd.', 'ip'),
    ('Utility Model Patent Certificate', 'Utility model patent held by Jiangsu Xinpu Drying Engineering Technology Co., Ltd.', 'ip'),
    ('Utility Model Patent Certificate', 'Utility model patent held by Jiangsu Xinpu Drying Engineering Technology Co., Ltd.', 'ip'),
    ('Invention Patent Certificate', 'Invention patent held by Jiangsu Xinpu Drying Engineering Technology Co., Ltd.', 'ip'),
    ('Computer Software Copyright Registration Certificate', 'Centralized monitoring system for complete drying, calcination and cooling production lines, V1.0.', 'ip'),
    ('Computer Software Copyright Registration Certificate', 'Software copyright held by Jiangsu Xinpu Drying Engineering Technology Co., Ltd.', 'ip'),
    ('Computer Software Copyright Registration Certificate', 'Software copyright held by Jiangsu Xinpu Drying Engineering Technology Co., Ltd.', 'ip'),
    ('After-Sales Service Certification (Five-Star)', 'GB/T 27922-2011 after-sales service evaluation, five-star rating for drying equipment after-sales service.', 'enterprise'),
    ('ISO 9001:2015 Quality Management System Certificate', 'Quality management system certification issued by CQM.', 'iso'),
    ('ISO 14001:2015 Environmental Management System Certificate', 'Environmental management system certification issued by CQM.', 'iso'),
    ('ISO 45001:2018 Occupational Health and Safety Management System Certificate', 'Occupational health and safety management system certification issued by CQM.', 'iso'),
    ('TÜV SÜD Certificate of Conformity (EU Pressure Equipment Directive 2014/68/EU)', 'Module G conformity certificate Z-PRC-22-09-5010840881-001, issued to Anhui Jinma Heat Energy Equipment Co., Ltd., Langxi, Anhui.', 'pressure'),
    ('EAC Certificate of Conformity (Eurasian Economic Union)', 'Issued to Anhui Jinma Thermal Energy Equipment Co., Ltd., Langxi, Anhui.', 'pressure'),
    ('NB Certificate of Authorization to Register', 'The National Board of Boiler & Pressure Vessel Inspectors, issued to Anhui Jinma Thermal Energy Equipment Co., Ltd.', 'pressure'),
    ('ASME Certificate of Authorization (U Stamp)', 'The American Society of Mechanical Engineers, issued to Anhui Jinma Thermal Energy Equipment Co., Ltd.', 'pressure'),
    ('ASME Certificate of Authorization (S Stamp)', 'The American Society of Mechanical Engineers, issued to Anhui Jinma Thermal Energy Equipment Co., Ltd.', 'pressure'),
]
if len(honor_urls) != len(HONOR_CAPTIONS):
    raise SystemExit('honor caption count %d != url count %d' % (len(HONOR_CAPTIONS), len(honor_urls)))
honors = [{'title': c[0], 'caption': c[1], 'group': c[2], 'image': u} for c, u in zip(HONOR_CAPTIONS, honor_urls)]
json.dump(honors, open(os.path.join(OUT, 'honors.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

equipment_urls = json.load(open(os.path.join(SRC, 'equipment_urls.json'), encoding='utf-8'))
equipment = [{'title': 'Manufacturing equipment %02d' % (i + 1), 'image': u} for i, u in enumerate(equipment_urls)]
json.dump(equipment, open(os.path.join(OUT, 'equipment.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- redirects

redirects = {}
for p in products:
    redirects[p['source_url'].split('/')[-1]] = '/products/%s/%s/' % (p['category'], p['slug'])
for p in projects:
    redirects[p['source_url'].split('/')[-1]] = '/solutions/%s/%s/' % (p['industry'], p['slug'])
for a in articles:
    redirects[a['source_url'].split('/')[-1]] = '/news/%s/' % a['slug']
for c in CATEGORIES:
    redirects[c['source_url'].split('/')[-1]] = '/products/%s/' % c['slug']
for i in INDUSTRIES:
    redirects[i['source_url'].split('/')[-1]] = '/solutions/%s/' % i['slug']
redirects.update({
    'product.html': '/products/',
    'case.html': '/solutions/',
    'article.html': '/news/',
    'article-2.html': '/news/company-news/',
    'article-3.html': '/news/industry-news/',
    'p-about.html': '/about/',
    'p-culture.html': '/about/culture/',
    'p-honor.html': '/about/honors/',
    'p-develop.html': '/about/history/',
    'p-fwzx.html': '/service/',
    'p-zlbz.html': '/service/#quality-assurance',
    'p-khfw.html': '/service/#customer-service',
    'p-faqym.html': '/service/#faq',
    'p-contact.html': '/contact/',
    'p-message.html': '/contact/#inquiry',
})
json.dump(redirects, open(os.path.join(OUT, 'redirects.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)

print('products', len(products), '| solutions', len(projects), '| news', len(articles), '| honors', len(honors),
      '| equipment', len(equipment), '| redirects', len(redirects))
for p in products:
    print('  %-4s %-46s %-24s imgs=%d body=%d' % (p['id'], p['slug'], p['category'], len(p['gallery']), len(p['body_html'])))
for a in articles:
    print('  news %-4s %s %s' % (a['id'], a['date'], a['slug']))
