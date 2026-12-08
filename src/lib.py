#!/usr/bin/env python3
"""Shared helpers, layout shell and components for the Xinpu Drying static site."""
import datetime
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'src', 'content')
DOCS = os.path.join(ROOT, 'docs')
BUILD_DATE = datetime.date.today().isoformat()


def load(name):
    with open(os.path.join(CONTENT, name), encoding='utf-8') as fh:
        return json.load(fh)


site = load('site.json')
media = load('media.json')
products = load('products.json')
solutions = load('solutions.json')
news = load('news.json')
pages = load('pages.json')
honors = load('honors.json')
equipment = load('equipment.json')
redirects = load('redirects.json')

BASE = site['base_url'].rstrip('/')
# Optional absolute base for images (overseas server or CDN). Empty = keep the images next to the site.
IMAGE_BASE = (site.get('image_base') or '').rstrip('/')
PRODUCT_BY_SLUG = {p['slug']: p for p in products['items']}
CATEGORY_BY_SLUG = {c['slug']: c for c in products['categories']}
PROJECT_BY_SLUG = {p['slug']: p for p in solutions['items']}
INDUSTRY_BY_SLUG = {i['slug']: i for i in solutions['industries']}
ARTICLE_BY_SLUG = {a['slug']: a for a in news['items']}
NEWS_CAT_BY_SLUG = {c['slug']: c for c in news['categories']}
projects_by_industry = {i['slug']: [PROJECT_BY_SLUG[s] for s in i['projects']] for i in solutions['industries']}

FEATURED_PRODUCTS = [
    'centrifugal-spray-dryer', 'rotary-flash-dryer', 'rotary-drum-dryer', 'hollow-paddle-dryer',
    'continuous-rotary-kiln', 'mesh-belt-calcination-oven', 'closed-loop-spray-drying-system',
    'baghouse-dust-collector',
]


# ------------------------------------------------------------------ helpers

def esc(text):
    return html.escape('' if text is None else str(text), quote=True)


def clip(text, limit=200):
    text = re.sub(r'\s+', ' ', text or '').strip()
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(' ', 1)[0].rstrip(',;:') + '...'


def root_for(depth):
    return '../' * depth


def url(root, path):
    return root + path.lstrip('/')


def abs_url(path):
    return BASE + '/' + path.lstrip('/')


def img_abs(path):
    """Absolute URL of an image path, honouring image_base."""
    if IMAGE_BASE:
        return IMAGE_BASE + '/' + path.lstrip('/')
    return abs_url(path)


def asset(root, path):
    return root + path.lstrip('/')


def img_url(original, variant='main'):
    entry = media.get(original)
    if not entry:
        if original.startswith('assets/'):
            return original  # local upload, not listed in media.json
        raise KeyError('no media entry for %s' % original)
    return entry.get(variant) or entry['main']


def img_tag(root, original, alt, variant='main', cls='', lazy=True, sizes=None, priority=False):
    entry = media.get(original)
    if entry:
        path = entry.get(variant) or entry['main']
        w, h = entry.get('w', 0), entry.get('h', 0)
    elif original.startswith('assets/'):
        path = original  # local upload, not listed in media.json
        w, h = 0, 0
    else:
        raise KeyError('no media entry for %s' % original)
    src = (IMAGE_BASE + '/' + path) if IMAGE_BASE else asset(root, path)
    attrs = ['src="%s"' % esc(src), 'alt="%s"' % esc(alt)]
    if w and h and variant == 'main':
        attrs.append('width="%d" height="%d"' % (w, h))
    if cls:
        attrs.append('class="%s"' % cls)
    if lazy and not priority:
        attrs.append('loading="lazy"')
    if priority:
        attrs.append('fetchpriority="high"')
    attrs.append('decoding="async"')
    return '<img %s>' % ' '.join(attrs)


def localize(root, body_html):
    """Rewrite remote image sources in rich text to the local optimised files."""
    def repl(match):
        original = html.unescape(match.group(1))
        if not original.startswith(('http://', 'https://')):
            if original.startswith('assets/'):
                src = (IMAGE_BASE + '/' + original) if IMAGE_BASE else asset(root, original)
                return 'src="%s"' % esc(src)
            return match.group(0)
        entry = media.get(original)
        if not entry:
            raise KeyError('no media entry for %s' % original)
        src = (IMAGE_BASE + '/' + entry['main']) if IMAGE_BASE else asset(root, entry['main'])
        return 'src="%s"' % esc(src)
    return re.sub(r'src="([^"]+)"', repl, body_html)


def strip_tags(text):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', text or '')).strip()


def html_to_text(body_html):
    """Plain-text rendering of rich text for llms-full.txt and meta fallbacks."""
    out = []
    for block in re.findall(r'<(h2|p|li|tr|img)[^>]*>(.*?)</\1>|<img[^>]*alt="([^"]*)"[^>]*>', body_html, flags=re.S):
        tag, inner, img_alt = block
        if img_alt:
            out.append('[image: %s]' % html.unescape(img_alt))
            continue
        text = html.unescape(strip_tags(inner))
        if not text:
            continue
        if tag == 'h2':
            out.append('## ' + text)
        elif tag == 'li':
            out.append('- ' + text)
        elif tag == 'tr':
            cells = [html.unescape(strip_tags(c)) for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', inner, flags=re.S)]
            out.append(' | '.join(cells))
        else:
            out.append(text)
    return '\n\n'.join(out)


def write(path, text):
    full = os.path.join(DOCS, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as fh:
        fh.write(text)


# ------------------------------------------------------------------ icons

ICONS = {
    'experience': '<path d="M3 21h18V9l-6 4V9l-6 4V5H3v16z"/><path d="M7 21v-4h4v4"/>',
    'team': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6"/><path d="M16 4.4a3.5 3.5 0 0 1 0 6.4"/><path d="M18 14.4c2.1.8 3.5 2.6 3.5 5.6"/>',
    'certificate': '<circle cx="12" cy="9" r="6"/><path d="M8.5 14.5 7 22l5-2.6 5 2.6-1.5-7.5"/><path d="m9.4 9 1.9 1.9 3.3-3.6"/>',
    'service': '<path d="M4 13v-1a8 8 0 0 1 16 0v1"/><rect x="3" y="13" width="4" height="6" rx="1"/><rect x="17" y="13" width="4" height="6" rx="1"/><path d="M20 19v1a2 2 0 0 1-2 2h-3"/>',
    'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="1"/><path d="m3 7 9 6 9-6"/>',
    'pin': '<path d="M12 21s-7-5.6-7-11a7 7 0 0 1 14 0c0 5.4-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    'user': '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6.5 8-6.5s8 2.5 8 6.5"/>',
    'check': '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    'arrow': '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'external': '<path d="M14 4h6v6"/><path d="M20 4 10 14"/><path d="M19 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h5"/>',
}


def icon(name, cls='icon'):
    return ('<svg class="%s" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" '
            'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">%s</svg>'
            % (cls, ICONS[name]))


# solid brand marks for the footer social buttons
BRAND_ICONS = {
    'facebook': '<path d="M15.6 21v-7.5h2.5l.4-2.9h-2.9V8.8c0-.85.24-1.43 1.45-1.43h1.55V4.7c-.27-.04-1.19-.12-2.26-.12-2.24 0-3.77 1.36-3.77 3.87v2.15H9.9v2.9h2.68V21h3.02z"/>',
    'x': '<path d="M18.24 2.25h3.31l-7.23 8.26 8.5 11.24h-6.66l-5.21-6.82-5.96 6.82H1.68l7.73-8.84L1.25 2.25h6.83l4.71 6.23 5.45-6.23zm-1.16 17.52h1.83L7.08 4.13H5.12l11.96 15.64z"/>',
    'youtube': '<path d="M23.5 6.19a3.02 3.02 0 0 0-2.12-2.14C19.5 3.55 12 3.55 12 3.55s-7.5 0-9.38.5A3.02 3.02 0 0 0 .5 6.19C0 8.07 0 12 0 12s0 3.93.5 5.81a3.02 3.02 0 0 0 2.12 2.14c1.88.5 9.38.5 9.38.5s7.5 0 9.38-.5a3.02 3.02 0 0 0 2.12-2.14C24 15.93 24 12 24 12s0-3.93-.5-5.81zM9.55 15.57V8.43L15.82 12l-6.27 3.57z"/>',
}


def brand_icon(name, cls='icon'):
    """A filled brand mark, drawn in currentColor."""
    return ('<svg class="%s" viewBox="0 0 24 24" width="24" height="24" fill="currentColor" '
            'aria-hidden="true" focusable="false">%s</svg>'
            % (cls, BRAND_ICONS[name]))


# ------------------------------------------------------------------ navigation

def nav_items():
    return [
        {'key': 'about', 'label': 'About', 'href': 'about/', 'children': [
            ('Company Profile', 'about/'), ('Company Culture', 'about/culture/'),
            ('Honors & Qualifications', 'about/honors/'), ('Development History', 'about/history/')]},
        {'key': 'products', 'label': 'Products', 'href': 'products/',
         'children': [(c['name'], 'products/%s/' % c['slug']) for c in products['categories']]},
        {'key': 'solutions', 'label': 'Solutions', 'href': 'solutions/',
         'children': [(i['name'], 'solutions/%s/' % i['slug']) for i in solutions['industries']]},
        {'key': 'news', 'label': 'News', 'href': 'news/', 'children': [
            ('Company News', 'news/company-news/'), ('Industry News', 'news/industry-news/')]},
        {'key': 'service', 'label': 'Service', 'href': 'service/'},
        {'key': 'contact', 'label': 'Contact', 'href': 'contact/'},
    ]


def header(root, active, overlay=False):
    items = []
    for item in nav_items():
        is_active = ' is-active' if item['key'] == active else ''
        if item.get('children'):
            children = ''.join('<li><a href="%s">%s</a></li>' % (esc(url(root, href)), esc(label))
                               for label, href in item['children'])
            items.append(
                '<li class="nav-item has-children%s"><a class="nav-link" href="%s">%s</a>'
                '<button class="sub-toggle" type="button" aria-expanded="false" aria-label="%s submenu"></button>'
                '<ul class="sub-menu">%s</ul></li>'
                % (is_active, esc(url(root, item['href'])), esc(item['label']), esc(item['label']), children))
        else:
            items.append('<li class="nav-item%s"><a class="nav-link" href="%s">%s</a></li>'
                         % (is_active, esc(url(root, item['href'])), esc(item['label'])))
    contact = site['contact']
    return '''<header class="site-header%s" data-header>
  <div class="container header-inner">
    <a class="brand" href="%s" aria-label="%s - home">
      <img src="%s" width="328" height="114" alt="%s" decoding="async">
    </a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Toggle navigation">
      <span></span><span></span><span></span>
    </button>
    <nav class="site-nav" id="site-nav" aria-label="Main navigation">
      <ul class="nav-list">%s</ul>
      <div class="nav-extra">
        <a class="nav-phone" href="tel:%s">%s %s</a>
        <a class="btn btn-primary btn-sm" href="%s">Request a quote</a>
        <a class="lang-switch" href="%s" lang="zh-CN" hreflang="zh-CN">中文</a>
      </div>
    </nav>
    <div class="header-actions">
      <a class="header-phone" href="tel:%s">%s</a>
      <a class="btn btn-primary btn-sm" href="%s">Request a quote</a>
    </div>
  </div>
</header>''' % (
        ' header--overlay' if overlay else '',
        esc(url(root, '')), esc(site['short_name']),
        esc(asset(root, 'assets/img/logo-white.png')), esc(site['name']),
        ''.join(items),
        esc(contact['phone_href']), icon('phone', 'icon icon-sm'), esc(contact['phone_display']),
        esc(url(root, 'contact/#inquiry')),
        esc(site['cn_site']),
        esc(contact['phone_href']), esc(contact['phone_display']),
        esc(url(root, 'contact/#inquiry')),
    )


def footer(root):
    contact = site['contact']
    product_links = ''.join('<li><a href="%s">%s</a></li>' % (esc(url(root, 'products/%s/' % c['slug'])), esc(c['name']))
                            for c in products['categories'])
    company_links = ''.join(
        '<li><a href="%s">%s</a></li>' % (esc(url(root, href)), esc(label)) for label, href in [
            ('About us', 'about/'), ('Company Culture', 'about/culture/'),
            ('Honors & Qualifications', 'about/honors/'), ('Development History', 'about/history/'),
            ('News', 'news/'), ('Service Support', 'service/'), ('Contact us', 'contact/')])
    emails = ''.join('<li><a href="mailto:%s">%s</a></li>' % (esc(e), esc(e)) for e in contact['emails'])
    social_links = ''.join(
        '<li><a class="social-link social-link--%s" href="%s" target="_blank" rel="noopener noreferrer" '
        'aria-label="%s" title="%s">%s</a></li>'
        % (esc(s['icon']), esc(s['url']), esc(s['name']), esc(s['name']),
           brand_icon(s['icon'], 'icon social-icon'))
        for s in site.get('social', []))
    year = BUILD_DATE[:4]
    return '''<footer class="site-footer">
  <div class="container footer-grid">
    <div class="footer-brand">
      <a class="brand" href="%s" aria-label="%s - home">
        <img src="%s" width="328" height="114" alt="%s" loading="lazy" decoding="async">
      </a>
      <p>%s</p>
      <ul class="footer-certs">%s</ul>
    </div>
    <div class="footer-col">
      <h2>Products</h2>
      <ul>%s</ul>
    </div>
    <div class="footer-col">
      <h2>Company</h2>
      <ul>%s</ul>
    </div>
    <div class="footer-col footer-contact">
      <h2>Contact</h2>
      <ul>
        <li><span class="contact-label">Service hotline</span><a href="tel:%s">%s</a></li>
        <li><span class="contact-label">Contact person</span><span>%s</span></li>
        %s
        <li><span class="contact-label">Sales office</span><span>%s</span></li>
        <li><span class="contact-label">Production base</span><span>%s</span></li>
      </ul>
    </div>
    <div class="footer-col footer-social">
      <h2>Follow us</h2>
      <ul class="social-list">%s</ul>
    </div>
  </div>
  <div class="container footer-bottom">
    <p>&copy; %s %s. All rights reserved.</p>
    <p class="footer-links">
      <a href="%s" lang="zh-CN" hreflang="zh-CN">中文站</a>
      <a href="%s">Sitemap</a>
      <a href="%s">llms.txt</a>
      <a href="%s">llms-full.txt</a>
    </p>
  </div>
</footer>''' % (
        esc(url(root, '')), esc(site['short_name']),
        esc(asset(root, 'assets/img/logo-white.png')), esc(site['name']),
        esc(site['description']),
        ''.join('<li>%s</li>' % esc(c) for c in site['certifications']),
        product_links, company_links,
        esc(contact['phone_href']), esc(contact['phone_display']), esc(contact['person']), emails,
        esc(contact['office']), esc(contact['factory']),
        social_links,
        year, esc(site['name']),
        esc(site['cn_site']), esc(url(root, 'sitemap.xml')), esc(url(root, 'llms.txt')), esc(url(root, 'llms-full.txt')),
    )


# ------------------------------------------------------------------ components

def breadcrumb(root, crumbs):
    items = []
    for i, (label, href) in enumerate(crumbs):
        if i == len(crumbs) - 1:
            items.append('<li aria-current="page">%s</li>' % esc(label))
        else:
            items.append('<li><a href="%s">%s</a></li>' % (esc(url(root, href)), esc(label)))
    return '<nav class="breadcrumb" aria-label="Breadcrumb"><ol>%s</ol></nav>' % ''.join(items)


def page_head(root, crumbs, eyebrow, title, lead=None, cls=''):
    if not title:
        # compact head: breadcrumb only, the visible H1 lives in the page body
        return '''<section class="page-head page-head--compact">
  <div class="container">
    %s
  </div>
</section>''' % breadcrumb(root, crumbs)
    return '''<section class="page-head%s">
  <div class="container">
    %s
    <p class="eyebrow">%s</p>
    <h1>%s</h1>
    %s
  </div>
</section>''' % ((' ' + cls) if cls else '', breadcrumb(root, crumbs), esc(eyebrow), esc(title),
                 '<p class="lead">%s</p>' % esc(lead) if lead else '')


def section_head(eyebrow, title, lead=None, link=None, level='h2'):
    link_html = ''
    if link:
        link_html = '<a class="section-link" href="%s">%s %s</a>' % (esc(link[0]), esc(link[1]), icon('arrow', 'icon icon-sm'))
    return '''<header class="section-head">
  <div class="section-head-text">
    <p class="eyebrow">%s</p>
    <%s>%s</%s>
    %s
  </div>
  %s
</header>''' % (esc(eyebrow), level, esc(title), level,
                 '<p class="section-lead">%s</p>' % esc(lead) if lead else '', link_html)


def product_card(root, product, show_category=True):
    category = CATEGORY_BY_SLUG[product['category']]
    kicker = '<p class="card-kicker">%s</p>' % esc(category['name']) if show_category else ''
    return '''<article class="card product-card">
  <a class="card-media" href="%s" tabindex="-1" aria-hidden="true">%s</a>
  <div class="card-body">
    %s
    <h3 class="card-title"><a href="%s">%s</a></h3>
    <p class="card-text">%s</p>
    <span class="card-link">View details %s</span>
  </div>
</article>''' % (
        esc(url(root, 'products/%s/%s/' % (product['category'], product['slug']))),
        img_tag(root, product['gallery'][0], product['title'], variant='card', cls='card-img'),
        kicker,
        esc(url(root, 'products/%s/%s/' % (product['category'], product['slug']))), esc(product['title']),
        esc(clip(product['summary'], 120)),
        icon('arrow', 'icon icon-sm'),
    )


def project_card(root, project):
    industry = INDUSTRY_BY_SLUG[project['industry']]
    media_html = ''
    if project.get('thumb'):
        media_html = '<a class="card-media" href="%s" tabindex="-1" aria-hidden="true">%s</a>' % (
            esc(url(root, 'solutions/%s/%s/' % (project['industry'], project['slug']))),
            img_tag(root, project['thumb'], project['title'], variant='card', cls='card-img'))
    return '''<article class="card project-card">
  %s
  <div class="card-body">
    <p class="card-kicker">%s</p>
    <h3 class="card-title"><a href="%s">%s</a></h3>
    <p class="card-text">%s</p>
    <span class="card-link">View project %s</span>
  </div>
</article>''' % (
        media_html, esc(industry['name']),
        esc(url(root, 'solutions/%s/%s/' % (project['industry'], project['slug']))), esc(project['title']),
        esc(clip(project['summary'], 130)),
        icon('arrow', 'icon icon-sm'),
    )


def news_card(root, article, show_category=True):
    cat = NEWS_CAT_BY_SLUG[article['category']]
    media_html = ''
    if article.get('thumb'):
        media_html = '<a class="card-media" href="%s" tabindex="-1" aria-hidden="true">%s</a>' % (
            esc(url(root, 'news/%s/' % article['slug'])),
            img_tag(root, article['thumb'], article['title'], variant='card', cls='card-img'))
    kicker = '<p class="card-kicker">%s</p>' % esc(cat['name']) if show_category else ''
    return '''<article class="card news-card">
  %s
  <div class="card-body">
    <p class="card-meta"><time datetime="%s">%s</time>%s</p>
    <h3 class="card-title"><a href="%s">%s</a></h3>
    <p class="card-text">%s</p>
    <span class="card-link">Read article %s</span>
  </div>
</article>''' % (
        media_html, esc(article['date']), esc(article['date']),
        (' <span class="card-cat">%s</span>' % esc(cat['name'])) if show_category else '',
        esc(url(root, 'news/%s/' % article['slug'])), esc(article['title']),
        esc(clip(article['summary'], 130)),
        icon('arrow', 'icon icon-sm'),
    )


def stats_grid(stats, cls='stats'):
    cells = []
    for s in stats:
        unit = '<span class="stat-unit">%s</span>' % esc(s['unit']) if s.get('unit') else ''
        cells.append('<div class="stat"><p class="stat-value">%s%s</p><p class="stat-label">%s</p></div>'
                     % (esc(s['value']), unit, esc(s['label'])))
    return '<div class="%s">%s</div>' % (cls, ''.join(cells))


def cta_band(root, title='Need a drying or calcination line?', text=None):
    contact = site['contact']
    text = text or 'Tell us about your material, capacity and moisture targets. Our engineers will prepare a technical proposal and quotation.'
    return '''<section class="cta-band">
  <div class="container cta-inner">
    <div class="cta-text">
      <h2>%s</h2>
      <p>%s</p>
    </div>
    <div class="cta-actions">
      <a class="btn btn-light" href="%s">Request a quote</a>
      <a class="btn btn-outline-light" href="tel:%s">%s %s</a>
    </div>
  </div>
</section>''' % (esc(title), esc(text), esc(url(root, 'contact/#inquiry')),
                 esc(contact['phone_href']), icon('phone', 'icon icon-sm'), esc(contact['phone_display']))


# ------------------------------------------------------------------ structured data

def org_jsonld():
    contact = site['contact']
    return {
        '@type': 'Organization',
        '@id': BASE + '/#organization',
        'name': site['name'],
        'alternateName': [site['short_name'], site['cn_name']],
        'url': BASE + '/',
        'description': site['description'],
        'logo': {'@type': 'ImageObject', 'url': abs_url('assets/img/logo-white.png')},
        'email': contact['emails'][0],
        'telephone': contact['phone_display'],
        'address': {'@type': 'PostalAddress', 'streetAddress': '20th Floor, Building 2, Bubugao Plaza, Wujin District',
                    'addressLocality': 'Changzhou', 'addressRegion': 'Jiangsu', 'addressCountry': 'CN'},
        'contactPoint': [{
            '@type': 'ContactPoint',
            'telephone': contact['phone_display'],
            'email': contact['sales_email'],
            'contactType': 'sales',
            'availableLanguage': ['en', 'zh-CN'],
        }],
        'sameAs': [site['cn_site']],
    }


def breadcrumb_jsonld(crumbs):
    return {
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': label, 'item': abs_url(href)}
            for i, (label, href) in enumerate(crumbs)
        ],
    }


def jsonld_block(entities):
    if not entities:
        return ''
    if len(entities) == 1:
        data = dict(entities[0])
        data['@context'] = 'https://schema.org'
    else:
        data = {'@context': 'https://schema.org', '@graph': entities}
    return '<script type="application/ld+json">%s</script>' % json.dumps(data, ensure_ascii=False, separators=(',', ':'))


# ------------------------------------------------------------------ page shell

def layout(*, title, description, path, depth, body, active='', overlay=False, body_class='',
           og_type='website', og_image=None, jsonld=(), keywords=None, preload=None):
    root = root_for(depth)
    canonical = abs_url(path)
    og_image = og_image or abs_url('assets/img/hero-1.webp')
    head = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>document.documentElement.classList.add('js');</script>
<title>%s</title>
<meta name="description" content="%s">
%s<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<link rel="canonical" href="%s">
<link rel="icon" href="%s" sizes="32x32">
<link rel="apple-touch-icon" href="%s">
<meta property="og:type" content="%s">
<meta property="og:site_name" content="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:url" content="%s">
<meta property="og:image" content="%s">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="%s">
<meta name="twitter:description" content="%s">
<meta name="twitter:image" content="%s">
<meta name="theme-color" content="#0b2545">
<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin>
%s<link rel="stylesheet" href="%s">
%s</head>
<body%s>
<a class="skip-link" href="#main">Skip to content</a>
%s
<main id="main">
%s
</main>
%s
<script src="%s" defer></script>
</body>
</html>
''' % (
        esc(title), esc(description),
        '<meta name="keywords" content="%s">\n' % esc(keywords or site['keywords']),
        esc(canonical),
        esc(asset(root, 'assets/img/favicon.png')), esc(asset(root, 'assets/img/favicon.png')),
        esc(og_type), esc(site['short_name']),
        esc(title), esc(description), esc(canonical), esc(og_image),
        esc(title), esc(description), esc(og_image),
        esc(asset(root, 'assets/fonts/ibm-plex-sans-latin-400-normal.woff2')),
        '<link rel="preload" as="image" href="%s" fetchpriority="high">\n' % esc(preload) if preload else '',
        esc(asset(root, 'assets/css/site.css')),
        jsonld_block(list(jsonld)),
        (' class="%s"' % body_class) if body_class else '',
        header(root, active, overlay=overlay),
        body,
        footer(root),
        esc(asset(root, 'assets/js/site.js')),
    )
    return head
