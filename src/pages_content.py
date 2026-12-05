#!/usr/bin/env python3
"""Page builders: solutions, news, service, contact and the machine-readable files."""
import json

from lib import (ARTICLE_BY_SLUG, BASE, BUILD_DATE, INDUSTRY_BY_SLUG, NEWS_CAT_BY_SLUG, PROJECT_BY_SLUG,
                 abs_url, asset, breadcrumb_jsonld, clip, cta_band, esc, honors, html_to_text, icon, img_tag, img_url,
                 img_abs, layout, localize, news, news_card, org_jsonld, page_head, pages, product_card, products,
                 project_card, redirects, root_for, section_head, site, solutions, strip_tags, url, write)


# ------------------------------------------------------------------ solutions

def solutions_index():
    root = root_for(1)
    blocks = []
    for ind in solutions['industries']:
        cards = ''.join(project_card(root, PROJECT_BY_SLUG[s]) for s in ind['projects'])
        blocks.append('''<section class="industry-block">
  <div class="industry-head">
    <a class="industry-media" href="%s" tabindex="-1" aria-hidden="true">%s</a>
    <div class="industry-intro">
      <p class="eyebrow">%d projects</p>
      <h2><a href="%s">%s</a></h2>
      <p>%s</p>
      <a class="section-link" href="%s">View %s %s</a>
    </div>
  </div>
  <div class="grid grid-2">%s</div>
</section>''' % (
            esc(url(root, 'solutions/%s/' % ind['slug'])), img_tag(root, ind['image'], ind['name']),
            len(ind['projects']), esc(url(root, 'solutions/%s/' % ind['slug'])), esc(ind['name']),
            esc(ind['description']), esc(url(root, 'solutions/%s/' % ind['slug'])), esc(ind['name']),
            icon('arrow', 'icon icon-sm'), cards))
    body = '''%s
<section class="section">
  <div class="container">
    %s
  </div>
</section>
%s''' % (
        page_head(root, [('Home', ''), ('Solutions', 'solutions/')], 'Solutions', 'Drying & Calcination Solutions',
                  'Production lines for lithium battery materials, catalysts, environmental protection and fluorochemicals, from pilot lines to 100,000 t/y plants.'),
        ''.join(blocks), cta_band(root))
    item_list = {
        '@type': 'ItemList', 'name': 'Drying and calcination solutions', 'numberOfItems': len(solutions['items']),
        'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': p['title'],
             'url': abs_url('solutions/%s/%s/' % (p['industry'], p['slug']))} for i, p in enumerate(solutions['items'])],
    }
    return layout(title='Drying & Calcination Solutions | Xinpu Drying',
                  description='Drying and calcination production lines for lithium battery materials, catalysts, environmental protection and fluorochemicals by Jiangsu Xinpu Drying.',
                  path='solutions/', depth=1, body=body, active='solutions',
                  jsonld=[org_jsonld(), breadcrumb_jsonld([('Home', ''), ('Solutions', 'solutions/')]), item_list])


def industry_page(ind):
    root = root_for(2)
    path = 'solutions/%s/' % ind['slug']
    items = [PROJECT_BY_SLUG[s] for s in ind['projects']]
    others = ''.join('<li><a href="%s">%s</a></li>' % (esc(url(root, 'solutions/%s/' % o['slug'])), esc(o['name']))
                     for o in solutions['industries'] if o['slug'] != ind['slug'])
    body = '''%s
<section class="section">
  <div class="container">
    %s
    <div class="grid grid-2">%s</div>
  </div>
</section>
<section class="section section--mist">
  <div class="container">
    %s
    <ul class="pill-list">%s</ul>
  </div>
</section>
%s''' % (
        page_head(root, [('Home', ''), ('Solutions', 'solutions/'), (ind['name'], path)], 'Solutions', ind['name'], ind['description']),
        section_head('Projects', '%s projects' % ind['name'], '%d reference projects in this industry.' % len(items)),
        ''.join(project_card(root, p) for p in items),
        section_head('Explore', 'Other industries'), others, cta_band(root))
    item_list = {
        '@type': 'ItemList', 'name': ind['name'], 'numberOfItems': len(items),
        'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': p['title'],
             'url': abs_url('solutions/%s/%s/' % (ind['slug'], p['slug']))} for i, p in enumerate(items)],
    }
    return layout(title='%s | Xinpu Drying' % ind['title'], description=clip(ind['description'], 155), path=path, depth=2,
                  body=body, active='solutions', og_image=abs_url(img_url(ind['image'])),
                  jsonld=[org_jsonld(), breadcrumb_jsonld([('Home', ''), ('Solutions', 'solutions/'), (ind['name'], path)]), item_list])


def project_detail(p):
    root = root_for(3)
    ind = INDUSTRY_BY_SLUG[p['industry']]
    path = 'solutions/%s/%s/' % (ind['slug'], p['slug'])
    crumbs = [('Home', ''), ('Solutions', 'solutions/'), (ind['name'], 'solutions/%s/' % ind['slug']), (p['title'], path)]
    hero = '<figure class="project-hero">%s</figure>' % img_tag(root, p['thumb'], p['title']) if p.get('thumb') else ''
    related = [PROJECT_BY_SLUG[s] for s in ind['projects'] if s != p['slug']][:4]
    related_html = ''
    if related:
        related_html = '''<section class="section section--mist">
  <div class="container">
    %s
    <div class="grid grid-2">%s</div>
  </div>
</section>''' % (section_head('Related', 'More %s projects' % ind['name'].lower()),
                  ''.join(project_card(root, r) for r in related))
    body = '''%s
<section class="section">
  <div class="container project-layout">
    <div class="project-main">
      %s
      <p class="project-summary">%s</p>
      <div class="prose">%s</div>
    </div>
    <aside class="project-side">
      <div class="side-card">
        <h2>Project facts</h2>
        <dl class="spec-list">
          <div><dt>Industry</dt><dd><a href="%s">%s</a></dd></div>
          <div><dt>Equipment</dt><dd>Engineered to order</dd></div>
        </dl>
        <a class="btn btn-primary btn-block" href="%s">Discuss a similar line</a>
        <p class="side-note">%s %s</p>
      </div>
    </aside>
  </div>
</section>
%s
%s''' % (
        page_head(root, crumbs[:-1], 'Solutions', p['title'], None, cls='page-head--compact'),
        hero, esc(p['summary']), localize(root, p['body_html']),
        esc(url(root, 'solutions/%s/' % ind['slug'])), esc(ind['name']),
        esc(url(root, 'contact/?product=%s#inquiry' % p['slug'])),
        icon('phone', 'icon icon-sm'), esc(site['contact']['phone_display']),
        related_html, cta_band(root))
    article_ld = {
        '@type': 'Article', 'headline': p['title'], 'description': p['summary'],
        'image': [img_abs(img_url(p['thumb']))] if p.get('thumb') else [],
        'author': {'@id': BASE + '/#organization'}, 'publisher': {'@id': BASE + '/#organization'},
        'mainEntityOfPage': abs_url(path), 'inLanguage': 'en',
    }
    return layout(title=p['meta_title'], description=p['meta_description'], path=path, depth=3, body=body,
                  active='solutions', og_image=img_abs(img_url(p['thumb'])) if p.get('thumb') else None,
                  jsonld=[org_jsonld(), breadcrumb_jsonld(crumbs), article_ld])


# ------------------------------------------------------------------ news

def news_tabs(root, current):
    links = [('All news', 'news/')] + [(c['name'], 'news/%s/' % c['slug']) for c in news['categories']]
    return '<nav class="tabs" aria-label="News categories"><ul>%s</ul></nav>' % ''.join(
        '<li><a href="%s"%s>%s</a></li>' % (esc(url(root, href)), ' aria-current="page"' if href == current else '', esc(label))
        for label, href in links)


def news_index(category=None):
    if category:
        cat = NEWS_CAT_BY_SLUG[category]
        path = 'news/%s/' % cat['slug']
        depth = 2
        items = [a for a in news['items'] if a['category'] == cat['slug']]
        title = '%s | Xinpu Drying' % cat['name']
        description = clip(cat['description'], 155)
        heading = cat['name']
        lead = cat['description']
        crumbs = [('Home', ''), ('News', 'news/'), (cat['name'], path)]
    else:
        path = 'news/'
        depth = 1
        items = news['items']
        title = 'News Center | Xinpu Drying'
        description = 'Company news, project deliveries, exhibitions and industry notes on drying and calcination equipment from Jiangsu Xinpu Drying Engineering Technology Co., Ltd.'
        heading = 'News Center'
        lead = 'Project deliveries, exhibitions, technology milestones and operating notes.'
        crumbs = [('Home', ''), ('News', 'news/')]
    root = root_for(depth)
    body = '''%s
<section class="section">
  <div class="container">
    %s
    <div class="grid grid-3">%s</div>
  </div>
</section>
%s''' % (page_head(root, crumbs, 'News', heading, lead), news_tabs(root, path),
              ''.join(news_card(root, a, show_category=(category is None)) for a in items), cta_band(root))
    item_list = {
        '@type': 'ItemList', 'name': heading, 'numberOfItems': len(items),
        'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': a['title'], 'url': abs_url('news/%s/' % a['slug'])}
            for i, a in enumerate(items)],
    }
    return layout(title=title, description=description, path=path, depth=depth, body=body, active='news',
                  jsonld=[org_jsonld(), breadcrumb_jsonld(crumbs), item_list])


def article_detail(a):
    root = root_for(2)
    path = 'news/%s/' % a['slug']
    cat = NEWS_CAT_BY_SLUG[a['category']]
    crumbs = [('Home', ''), ('News', 'news/'), (cat['name'], 'news/%s/' % cat['slug']), (a['title'], path)]
    hero = '<figure class="article-hero">%s</figure>' % img_tag(root, a['thumb'], a['title']) if a.get('thumb') else ''
    related = [x for x in news['items'] if x['slug'] != a['slug']][:3]
    related_html = ''.join(news_card(root, r) for r in related)
    body = '''%s
<article class="article">
  <div class="container article-layout">
    <div class="article-main">
      %s
      <div class="prose">%s</div>
    </div>
    <aside class="article-side">
      <div class="side-card">
        <h2>About Xinpu Drying</h2>
        <p>%s</p>
        <a class="btn btn-primary btn-block" href="%s">Request a quote</a>
      </div>
    </aside>
  </div>
</article>
<section class="section section--mist">
  <div class="container">
    %s
    <div class="grid grid-3">%s</div>
  </div>
</section>
%s''' % (
        page_head(root, crumbs[:-1], cat['name'], a['title'],
                  'Published %s by %s' % (a['date'], site['name']), cls='page-head--article'),
        hero, localize(root, a['body_html']),
        esc(clip(site['description'], 190)), esc(url(root, 'contact/#inquiry')),
        section_head('Related', 'More news'), related_html, cta_band(root))
    article_ld = {
        '@type': 'NewsArticle', 'headline': a['title'], 'description': a['summary'],
        'datePublished': a['date'], 'dateModified': a['date'],
        'image': [img_abs(img_url(a['thumb']))] if a.get('thumb') else [],
        'author': {'@id': BASE + '/#organization'}, 'publisher': {'@id': BASE + '/#organization'},
        'articleSection': cat['name'], 'mainEntityOfPage': abs_url(path), 'inLanguage': 'en',
    }
    return layout(title=a['meta_title'], description=a['meta_description'], path=path, depth=2, body=body,
                  active='news', og_type='article', og_image=img_abs(img_url(a['thumb'])) if a.get('thumb') else None,
                  jsonld=[org_jsonld(), breadcrumb_jsonld(crumbs), article_ld])


# ------------------------------------------------------------------ service

def service_page():
    root = root_for(1)
    p = pages['service']
    q = p['quality']
    c = p['customer']
    steps = ''.join(
        '<li class="process-step"><p class="process-num">%s</p><h3>%s</h3><p>%s</p></li>'
        % (esc(s['step']), esc(s['title']), esc(s['text'])) for s in site['process'])
    faq = ''.join(
        '<details class="faq-item"><summary>%s</summary><div class="faq-answer"><p>%s</p></div></details>'
        % (esc(f['q']), esc(f['a'])) for f in site['faq'])
    body = '''%s
<section class="section" id="quality-assurance">
  <div class="container service-grid">
    <div>
      <p class="eyebrow">Quality assurance</p>
      <h2>%s</h2>
      %s
    </div>
    <ul class="check-list">%s</ul>
  </div>
</section>
<section class="section section--mist" id="customer-service">
  <div class="container service-grid">
    <div>
      <p class="eyebrow">Customer service</p>
      <h2>%s</h2>
      %s
    </div>
    <ul class="check-list">%s</ul>
  </div>
</section>
<section class="section" id="ordering-process">
  <div class="container">
    %s
    <ol class="process">%s</ol>
  </div>
</section>
<section class="section section--mist" id="faq">
  <div class="container faq-layout">
    <div class="faq-intro">
      %s
      <h3>%s</h3>
      <ul class="check-list">%s</ul>
      <a class="btn btn-primary" href="%s">Send an inquiry</a>
    </div>
    <div class="faq-list">%s</div>
  </div>
</section>
%s''' % (
        page_head(root, [('Home', ''), ('Service Support', 'service/')], 'Service', p['title'], p['lead']),
        esc(q['title']), ''.join('<p>%s</p>' % esc(t) for t in q['paragraphs']),
        ''.join('<li>%s %s</li>' % (icon('check', 'icon icon-sm'), esc(t)) for t in q['points']),
        esc(c['title']), ''.join('<p>%s</p>' % esc(t) for t in c['paragraphs']),
        ''.join('<li>%s %s</li>' % (icon('check', 'icon icon-sm'), esc(t)) for t in c['points']),
        section_head('Process', p['process_title']), steps,
        section_head('FAQ', p['faq_title'], 'Answers to the questions we are asked most often about equipment, customization, certifications and service.'),
        esc(p['quote_title']),
        ''.join('<li>%s %s</li>' % (icon('check', 'icon icon-sm'), esc(t)) for t in p['quote_points']),
        esc(url(root, 'contact/#inquiry')), faq, cta_band(root))
    faq_ld = {'@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': f['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': f['a']}} for f in site['faq']]}
    return layout(title=p['meta_title'], description=p['meta_description'], path='service/', depth=1, body=body,
                  active='service',
                  jsonld=[org_jsonld(), breadcrumb_jsonld([('Home', ''), ('Service Support', 'service/')]), faq_ld])


# ------------------------------------------------------------------ contact

def contact_page():
    root = root_for(1)
    p = pages['contact']
    c = site['contact']
    emails = ''.join('<li><a href="mailto:%s">%s</a></li>' % (esc(e), esc(e)) for e in c['emails'])
    body = '''%s
<section class="section">
  <div class="container contact-grid">
    <div class="contact-info">
      <div class="contact-card">
        <span class="contact-icon">%s</span>
        <h2>Service hotline</h2>
        <p><a href="tel:%s">%s</a></p>
        <p class="muted">%s</p>
      </div>
      <div class="contact-card">
        <span class="contact-icon">%s</span>
        <h2>Email</h2>
        <ul class="plain-list">%s</ul>
      </div>
      <div class="contact-card">
        <span class="contact-icon">%s</span>
        <h2>%s</h2>
        <p>%s</p>
        <p><a class="text-link" href="%s" rel="noopener">View on Google Maps</a></p>
      </div>
      <div class="contact-card">
        <span class="contact-icon">%s</span>
        <h2>%s</h2>
        <p>%s</p>
        <p><a class="text-link" href="%s" rel="noopener">View on Google Maps</a></p>
      </div>
      <div class="contact-card contact-card--qr">
        <img src="%s" width="400" height="400" alt="Xinpu Drying WeChat official account QR code" loading="lazy" decoding="async">
        <p>WeChat official account</p>
      </div>
    </div>
    <div class="contact-form" id="inquiry">
      <h2>%s</h2>
      <p class="form-note">%s</p>
      <form class="inquiry-form" data-inquiry data-to="%s" action="mailto:%s" method="get">
        <div class="field-row">
          <label for="f-name">Name <span aria-hidden="true">*</span></label>
          <input id="f-name" name="name" type="text" autocomplete="name" required>
        </div>
        <div class="field-row">
          <label for="f-company">Company</label>
          <input id="f-company" name="company" type="text" autocomplete="organization">
        </div>
        <div class="field-row">
          <label for="f-email">Email <span aria-hidden="true">*</span></label>
          <input id="f-email" name="email" type="email" autocomplete="email" required>
        </div>
        <div class="field-row">
          <label for="f-phone">Phone / WhatsApp</label>
          <input id="f-phone" name="phone" type="tel" autocomplete="tel">
        </div>
        <div class="field-row">
          <label for="f-product">Equipment</label>
          <input id="f-product" name="product" type="text" placeholder="e.g. centrifugal spray dryer, 5 t/h">
        </div>
        <div class="field-row">
          <label for="f-message">Material, capacity and requirements <span aria-hidden="true">*</span></label>
          <textarea id="f-message" name="message" rows="6" required></textarea>
        </div>
        <button class="btn btn-primary" type="submit">Send inquiry</button>
        <p class="form-status" data-status role="status" aria-live="polite"></p>
        <noscript><p class="form-note">JavaScript is disabled. Please email your inquiry directly to %s or call %s.</p></noscript>
      </form>
      <script type="application/json" id="product-map">%s</script>
    </div>
  </div>
</section>''' % (
        page_head(root, [('Home', ''), ('Contact us', 'contact/')], 'Contact', p['title'], p['lead']),
        icon('phone'), esc(c['phone_href']), esc(c['phone_display']), esc(c['person']),
        icon('mail'), emails,
        icon('pin'), esc(p['office_title']), esc(c['office']), esc(c['office_map']),
        icon('pin'), esc(p['factory_title']), esc(c['factory']), esc(c['factory_map']),
        esc(asset(root, 'assets/img/wechat-qr.png')),
        esc(p['form_title']), esc(p['form_note']), esc(c['sales_email']), esc(c['sales_email']),
        esc(c['sales_email']), esc(c['phone_display']),
        json.dumps({p['slug']: p['title'] for p in products['items']}, ensure_ascii=False))
    contact_ld = {'@type': 'ContactPage', 'name': p['title'], 'url': BASE + '/contact/',
                  'description': p['meta_description'], 'mainEntity': {'@id': BASE + '/#organization'}}
    return layout(title=p['meta_title'], description=p['meta_description'], path='contact/', depth=1, body=body,
                  active='contact', jsonld=[org_jsonld(), contact_ld, breadcrumb_jsonld([('Home', ''), ('Contact us', 'contact/')])])


def not_found_page():
    root = ''
    body = '''<section class="page-head">
  <div class="container">
    <p class="eyebrow">Error 404</p>
    <h1>Page not found</h1>
    <p class="lead">The page you are looking for has moved or no longer exists.</p>
  </div>
</section>
<section class="section">
  <div class="container">
    <div class="btn-row">
      <a class="btn btn-primary" href="%s">Go to the homepage</a>
      <a class="btn btn-outline" href="%s">Browse products</a>
      <a class="btn btn-outline" href="%s">Contact us</a>
    </div>
  </div>
</section>''' % (esc(url(root, '')), esc(url(root, 'products/')), esc(url(root, 'contact/')))
    return layout(title='Page not found | Xinpu Drying', description='The page you are looking for has moved or no longer exists.',
                  path='404.html', depth=0, body=body, active='')


# ------------------------------------------------------------------ machine-readable files

AI_BOTS = ['GPTBot', 'ChatGPT-User', 'OAI-SearchBot', 'ClaudeBot', 'Claude-User', 'Claude-SearchBot', 'anthropic-ai',
           'PerplexityBot', 'Perplexity-User', 'Google-Extended', 'Googlebot', 'GoogleOther', 'Bingbot', 'Applebot',
           'Applebot-Extended', 'CCBot', 'Meta-ExternalAgent', 'Meta-ExternalFetcher', 'Amazonbot', 'Bytespider',
           'YouBot', 'DuckAssistBot', 'cohere-ai', 'Diffbot', 'FacebookBot', 'SemrushBot', 'AhrefsBot', 'Yandex',
           'DuckDuckBot', 'Bravebot', 'Kangaroo Bot', 'Webzio-Extended']


def robots_txt():
    lines = ['# Xinpu Drying - drying and calcination equipment manufacturer',
             '# This site is open to search engines and AI crawlers.', '', 'User-agent: *', 'Allow: /', '']
    for bot in AI_BOTS:
        lines += ['User-agent: %s' % bot, 'Allow: /', '']
    lines += ['Sitemap: %s/sitemap.xml' % BASE, '']
    write('robots.txt', '\n'.join(lines))


def sitemap_xml(entries):
    urls = []
    for path, lastmod, priority in entries:
        urls.append('  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>weekly</changefreq><priority>%s</priority></url>'
                    % (esc(abs_url(path)), lastmod, priority))
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n'
                         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % '\n'.join(urls))


def llms_txt():
    out = ['# %s' % site['name'], '',
           '> %s' % site['description'], '',
           'Xinpu Drying (Jiangsu Xinpu Drying Engineering Technology Co., Ltd.) designs and manufactures drying and '
           'calcination equipment: spray dryers, flash dryers, rotary kilns, mesh-belt calcination furnaces and '
           'closed-loop drying systems. Equipment is engineered to order for the lithium battery materials, catalyst, '
           'fluorochemical and environmental protection industries.', '',
           '## Company', '']
    for label, path, desc in [
        ('About Xinpu Drying', 'about/', 'Company profile, production base, team and equipment showcase.'),
        ('Company Culture', 'about/culture/', 'Corporate culture and philosophy.'),
        ('Honors & Qualifications', 'about/honors/', 'ISO certificates, patents, software copyrights and pressure equipment certifications.'),
        ('Development History', 'about/history/', 'Company timeline and project milestones.'),
        ('Service Support', 'service/', 'Quality assurance, customer service, ordering process and FAQ.'),
        ('Contact Us', 'contact/', 'Phone, email, sales office and production base addresses, inquiry form.'),
    ]:
        out.append('- [%s](%s): %s' % (label, abs_url(path), desc))
    out += ['', '## Products', '']
    for c in products['categories']:
        out += ['### %s' % c['name'], '']
        for slug in c['products']:
            p = next(x for x in products['items'] if x['slug'] == slug)
            out.append('- [%s](%s): %s' % (p['title'], abs_url('products/%s/%s/' % (c['slug'], p['slug'])), clip(p['summary'], 160)))
        for b in c.get('built_to_order', []):
            out.append('- %s (built to order): %s' % (b['name'], clip(b['description'], 160)))
        out.append('')
    out += ['## Solutions', '']
    for ind in solutions['industries']:
        out += ['### %s' % ind['name'], '', ind['description'], '']
        for slug in ind['projects']:
            p = PROJECT_BY_SLUG[slug]
            out.append('- [%s](%s): %s' % (p['title'], abs_url('solutions/%s/%s/' % (ind['slug'], p['slug'])), clip(p['summary'], 160)))
        out.append('')
    out += ['## News', '']
    for a in news['items']:
        out.append('- [%s](%s) (%s, %s): %s' % (a['title'], abs_url('news/%s/' % a['slug']), a['date'],
                                                 NEWS_CAT_BY_SLUG[a['category']]['name'], clip(a['summary'], 140)))
    out += ['', '## Contact', '',
            '- Phone: %s (%s)' % (site['contact']['phone_display'], site['contact']['person']),
            '- Email: %s' % ', '.join(site['contact']['emails']),
            '- Sales office: %s' % site['contact']['office'],
            '- Production base: %s' % site['contact']['factory'],
            '- Chinese website: %s' % site['cn_site'], '',
            '## Machine-readable resources', '',
            '- [Full text of every page](%s)' % abs_url('llms-full.txt'),
            '- [XML sitemap](%s)' % abs_url('sitemap.xml'), '']
    write('llms.txt', '\n'.join(out))


def llms_full_txt():
    out = ['# %s - complete site text' % site['name'], '',
           '> %s' % site['description'], '',
           'This file contains the full text of every page on %s in plain text for language models and search engines. '
           'Product specifications are typical values; equipment is engineered to order.' % BASE, '']

    def block(title, path, text):
        out.extend(['## %s' % title, 'URL: %s' % abs_url(path), '', text.strip(), ''])

    about = pages['about']
    about_text = about['lead'] + '\n\n' + '\n\n'.join(
        '%s\n\n%s' % (s['title'], '\n\n'.join(s['paragraphs'])) for s in about['sections'])
    about_text += '\n\nKey figures\n' + '\n'.join(
        '- %s %s: %s' % (s['value'], s.get('unit', ''), s['label']) for s in site['about_stats'])
    about_text += '\n\nCertifications\n' + '\n'.join('- %s' % c for c in site['certifications'])
    block('About Xinpu Drying', 'about/', about_text)

    culture = pages['culture']
    culture_text = culture['lead'] + '\n\n' + '\n\n'.join(
        '%s\n%s' % (i['title'], '\n'.join('- %s' % l for l in i['lines']) if i.get('lines') else i['text'])
        for i in culture['items'])
    block('Company Culture', 'about/culture/', culture_text)

    honors_text = pages['honors']['lead'] + '\n\n' + '\n'.join('- %s: %s' % (h['title'], h['caption']) for h in honors)
    block('Honors & Qualifications', 'about/honors/', honors_text)

    history = pages['history']
    history_text = history['lead'] + '\n\n' + '\n'.join('- %s: %s' % (t['year'], t['text']) for t in history['timeline'])
    block('Development History', 'about/history/', history_text)

    service = pages['service']
    service_text = service['lead'] + '\n\n'
    for key in ('quality', 'customer'):
        sec = service[key]
        service_text += '%s\n\n%s\n\n%s\n\n' % (sec['title'], '\n\n'.join(sec['paragraphs']),
                                                     '\n'.join('- %s' % x for x in sec['points']))
    service_text += '%s\n\n' % service['process_title'] + '\n'.join(
        '%s. %s - %s' % (s['step'], s['title'], s['text']) for s in site['process'])
    service_text += '\n\n%s\n\n' % service['faq_title'] + '\n\n'.join(
        'Q: %s\nA: %s' % (f['q'], f['a']) for f in site['faq'])
    block('Service Support', 'service/', service_text)

    contact = site['contact']
    block('Contact Us', 'contact/', '%s\n\nPhone: %s\nContact person: %s\nEmail: %s\nSales office: %s\nProduction base: %s'
          % (pages['contact']['lead'], contact['phone_display'], contact['person'], ', '.join(contact['emails']),
             contact['office'], contact['factory']))

    out.extend(['# Products', ''])
    for c in products['categories']:
        for slug in c['products']:
            p = next(x for x in products['items'] if x['slug'] == slug)
            block('%s (%s)' % (p['title'], c['name']), 'products/%s/%s/' % (c['slug'], p['slug']),
                  p['summary'] + '\n\n' + html_to_text(p['body_html']))
        for b in c.get('built_to_order', []):
            block('%s (%s, built to order)' % (b['name'], c['name']), 'products/%s/' % c['slug'], b['description'])

    out.extend(['# Solutions', ''])
    for ind in solutions['industries']:
        for slug in ind['projects']:
            p = PROJECT_BY_SLUG[slug]
            block('%s (%s)' % (p['title'], ind['name']), 'solutions/%s/%s/' % (ind['slug'], p['slug']),
                  p['summary'] + '\n\n' + html_to_text(p['body_html']))

    out.extend(['# News', ''])
    for a in news['items']:
        block(a['title'], 'news/%s/' % a['slug'],
              'Published: %s\nCategory: %s\n\n%s\n\n%s' % (a['date'], NEWS_CAT_BY_SLUG[a['category']]['name'],
                                                             a['summary'], html_to_text(a['body_html'])))
    write('llms-full.txt', '\n'.join(out))


def redirect_pages():
    for old, new in redirects.items():
        if not old.endswith('.html') or old == 'index.html':
            continue
        target = new if new.startswith('http') else new.lstrip('/')
        html = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Redirecting</title>
<link rel="canonical" href="%s">
<meta http-equiv="refresh" content="0; url=%s">
<meta name="robots" content="noindex">
</head>
<body>
<p>This page has moved to <a href="%s">%s</a>.</p>
</body>
</html>
''' % (esc(abs_url(target)), esc(target), esc(target), esc(abs_url(target)))
        write(old, html)
