#!/usr/bin/env python3
"""Page builders for the Xinpu Drying static site."""
from lib import (ARTICLE_BY_SLUG, BASE, BUILD_DATE, CATEGORY_BY_SLUG, FEATURED_PRODUCTS, INDUSTRY_BY_SLUG,
                 NEWS_CAT_BY_SLUG, PRODUCT_BY_SLUG, PROJECT_BY_SLUG, abs_url, asset, breadcrumb_jsonld, clip,
                 cta_band, equipment, esc, footer, honors, html_to_text, icon, img_tag, img_url, jsonld_block,
                 img_abs, layout, localize, news, news_card, org_jsonld, page_head, pages, product_card, products,
                 projects_by_industry, root_for, section_head, site, solutions, stats_grid, strip_tags, url, write)

# The equipment showcase on the about page opens with the spray dryer cyclone
# separator, the drum dryer with feed hopper, a rotary drum dryer and the flash
# dryer cyclone separator, then continues through the rest of the list.
# One image per equipment type for the home page carousel: spray drying, rotary kiln,
# flash drying, fluidized bed, pneumatic drying, oven. The equipment is picked by
# name, so reordering the showcase list cannot break this selection.
HOME_EQUIPMENT = ['Spray drying tower', 'Rotary kiln', 'Flash dryer tower',
                  'Continuous fluidized bed dryer', 'Pneumatic tube dryer system',
                  'Hot air circulation drying oven']
# The equipment categories listed in the Equipment categories section of the products page.
SHOWCASE_CATEGORIES = ['drying-equipment', 'calcination-equipment', 'closed-loop-drying', 'auxiliary-equipment']
INDUSTRIES_SERVED = 'Lithium battery materials, catalyst, fluorochemical, environmental protection, chemical, pharmaceutical, food'


# ------------------------------------------------------------------ home

def home():
    root = ''
    slides = []
    captions = []
    dots = []
    for i, s in enumerate(site['hero']['slides']):
        slides.append(
            '<div class="hero-slide%s" data-slide="%d">%s</div>'
            % (' is-active' if i == 0 else '', i,
               img_tag(root, s['image'], s['alt'], lazy=(i != 0), priority=(i == 0))))
        captions.append(
            '<div class="hero-caption%s" data-caption="%d"><p class="hero-title">%s</p><p class="hero-text">%s</p></div>'
            % (' is-active' if i == 0 else '', i, esc(s['title']), esc(s['caption'])))
        dots.append('<button type="button" class="hero-dot%s" data-goto="%d" aria-label="Slide %d"></button>'
                    % (' is-active' if i == 0 else '', i, i + 1))
    total = len(slides)
    hero = '''<section class="hero" data-hero aria-roledescription="carousel" aria-label="%s">
  <div class="hero-slides">%s</div>
  <div class="hero-bar">
    <div class="container hero-bar-inner">
      <div class="hero-captions">%s</div>
      <div class="hero-controls">
        <p class="hero-counter"><span data-current>01</span><span class="hero-sep">/</span><span>%02d</span></p>
        <button type="button" class="hero-btn" data-prev aria-label="Previous slide">%s</button>
        <button type="button" class="hero-btn" data-next aria-label="Next slide">%s</button>
        <div class="hero-dots">%s</div>
      </div>
    </div>
  </div>
</section>''' % (esc(site['tagline']), ''.join(slides), ''.join(captions), total,
                 icon('arrow', 'icon icon-sm flip'), icon('arrow', 'icon icon-sm'), ''.join(dots))

    intro = '''<section class="intro-band">
  <div class="container intro-grid">
    <div class="intro-text">
      <p class="eyebrow">%s</p>
      <h1>%s</h1>
      <p class="lead">%s</p>
      <div class="btn-row">
        <a class="btn btn-light" href="%s">Explore products</a>
        <a class="btn btn-outline-light" href="%s">Request a quote</a>
      </div>
    </div>
    %s
  </div>
</section>''' % (esc(site['name']), esc(site['tagline']), esc(site['description']),
                 esc(url(root, 'products/')), esc(url(root, 'contact/#inquiry')),
                 stats_grid(site['stats'], 'stats stats--intro'))

    about = pages['about']
    home_equipment = []
    for name in HOME_EQUIPMENT:
        found = [e for e in equipment if e['title'] == name]
        if not found:
            raise SystemExit('home carousel: no equipment titled %r' % name)
        home_equipment.append(found[0])
    about_slides = ''.join(
        '<figure class="about-slide%s">%s</figure>'
        % (' is-active' if n == 0 else '',
           img_tag(root, e['image'], '%s in the Xinpu Drying production base' % e['title']))
        for n, e in enumerate(home_equipment))
    about_media = '''<div class="about-carousel" data-carousel aria-roledescription="carousel" aria-label="Manufacturing equipment at the Xinpu Drying production base">
      <div class="about-carousel-slides">%s</div>
      <button type="button" class="about-arrow about-arrow--prev" data-prev aria-label="Previous image">%s</button>
      <button type="button" class="about-arrow about-arrow--next" data-next aria-label="Next image">%s</button>
    </div>''' % (about_slides, icon('arrow', 'icon icon-sm flip'), icon('arrow', 'icon icon-sm'))
    about_section = '''<section class="section">
  <div class="container about-grid">
    <div class="about-text">
      %s
      <p>%s</p>
      <ul class="check-list">%s</ul>
      <a class="btn btn-outline" href="%s">More about us</a>
    </div>
    <div class="about-media">
      %s
      <p class="media-note">Manufacturing and lifting equipment in our Langxi production base, Anhui.</p>
    </div>
  </div>
</section>''' % (
        section_head('About us', 'A high-tech enterprise integrating R&D, design, manufacturing and service',
                     about['lead']),
        esc(about['sections'][0]['paragraphs'][2]),
        ''.join('<li>%s %s</li>' % (icon('check', 'icon icon-sm'), esc(c)) for c in site['certifications']),
        esc(url(root, 'about/')), about_media)

    home_cats = ['drying-equipment', 'calcination-equipment', 'closed-loop-drying', 'non-standard-equipment']
    cat_cards = []
    for slug in home_cats:
        c = CATEGORY_BY_SLUG[slug]
        image = c['image'] if c.get('image') else PRODUCT_BY_SLUG['reciprocating-grate']['gallery'][0]
        count = len(c['products'])
        cat_cards.append('''<article class="card category-card">
  <a class="card-media" href="%s" tabindex="-1" aria-hidden="true">%s</a>
  <div class="card-body">
    <h3 class="card-title"><a href="%s">%s</a></h3>
    <p class="card-text">%s</p>
    <span class="card-link">%s %s</span>
  </div>
</article>''' % (esc(url(root, 'products/%s/' % slug)), img_tag(root, image, c['name'], cls='card-img'),
                 esc(url(root, 'products/%s/' % slug)), esc(c['name']), esc(clip(c['description'], 110)),
                 ('%d products' % count) if count else 'Built to order', icon('arrow', 'icon icon-sm')))
    featured = ''.join(product_card(root, PRODUCT_BY_SLUG[s]) for s in FEATURED_PRODUCTS)
    products_section = '''<section class="section section--mist">
  <div class="container">
    %s
    <div class="grid grid-4">%s</div>
    <h3 class="sub-head">Featured equipment</h3>
    <div class="grid grid-4">%s</div>
  </div>
</section>''' % (section_head('Products', 'Product Center',
                              'Spray dryers, flash dryers, rotary kilns and closed-loop systems engineered to your material and capacity.',
                              link=(url(root, 'products/'), 'All %d products' % len(products['items']))),
                    ''.join(cat_cards), featured)

    ind_cards = []
    for ind in solutions['industries']:
        ind_cards.append('''<article class="card industry-card">
  <a class="card-media" href="%s" tabindex="-1" aria-hidden="true">%s</a>
  <div class="card-body">
    <p class="card-kicker">%d projects</p>
    <h3 class="card-title"><a href="%s">%s</a></h3>
    <p class="card-text">%s</p>
    <span class="card-link">View solutions %s</span>
  </div>
</article>''' % (esc(url(root, 'solutions/%s/' % ind['slug'])), img_tag(root, ind['image'], ind['name'], cls='card-img'),
                 len(ind['projects']), esc(url(root, 'solutions/%s/' % ind['slug'])), esc(ind['name']),
                 esc(clip(ind['description'], 150)), icon('arrow', 'icon icon-sm')))
    solutions_section = '''<section class="section">
  <div class="container">
    %s
    <div class="grid grid-2">%s</div>
  </div>
</section>''' % (section_head('Solutions', 'Drying and calcination lines for four industries',
                              'From electrolyte removal and ferric phosphate calcination to catalyst production lines and fluoropolymer drying.',
                              link=(url(root, 'solutions/'), 'All solutions')), ''.join(ind_cards))

    adv_items = ''.join(
        '<div class="advantage"><span class="advantage-icon">%s</span><h3>%s</h3><p>%s</p></div>'
        % (icon(a['icon']), esc(a['title']), esc(a['text'])) for a in site['advantages'])
    advantages_section = '''<section class="section section--navy">
  <div class="container">
    %s
    <div class="grid grid-4">%s</div>
  </div>
</section>''' % (section_head('Advantages', 'Why customers choose Xinpu Drying'), adv_items)

    steps = ''.join(
        '<li class="process-step"><p class="process-num">%s</p><h3>%s</h3><p>%s</p></li>'
        % (esc(s['step']), esc(s['title']), esc(s['text'])) for s in site['process'])
    process_section = '''<section class="section">
  <div class="container">
    %s
    <ol class="process">%s</ol>
  </div>
</section>''' % (section_head('Process', 'Ordering process',
                              'A single engineering team takes your project from the first material trial to commissioning and after-sales support.'),
                  steps)

    latest = news['items'][:3]
    news_section = '''<section class="section section--mist">
  <div class="container">
    %s
    <div class="grid grid-3">%s</div>
  </div>
</section>''' % (section_head('News', 'News Center', link=(url(root, 'news/'), 'All news')),
                  ''.join(news_card(root, a) for a in latest))

    body = '\n'.join([hero, intro, about_section, products_section, solutions_section, advantages_section,
                      process_section, news_section, cta_band(root)])
    website = {'@type': 'WebSite', '@id': BASE + '/#website', 'url': BASE + '/', 'name': site['name'],
               'description': site['description'], 'publisher': {'@id': BASE + '/#organization'},
               'inLanguage': 'en'}
    return layout(
        title='%s | %s' % (site['tagline'], site['short_name']),
        description=site['description'], path='', depth=0, body=body, active='home', overlay=True,
        body_class='page-home', jsonld=[org_jsonld(), website],
        preload=asset(root, img_url(site['hero']['slides'][0]['image'])))


# ------------------------------------------------------------------ about pages

def about_nav(root, current):
    links = [('Company Profile', 'about/'), ('Company Culture', 'about/culture/'),
             ('Honors & Qualifications', 'about/honors/'), ('Development History', 'about/history/')]
    return '<nav class="subnav" aria-label="About us"><ul>%s</ul></nav>' % ''.join(
        '<li><a href="%s"%s>%s</a></li>' % (esc(url(root, href)), ' aria-current="page"' if href == current else '', esc(label))
        for label, href in links)


def about_page():
    root = root_for(1)
    p = pages['about']
    sections = ''.join(
        '<section class="prose-block"><h2>%s</h2>%s</section>'
        % (esc(s['title']), ''.join('<p>%s</p>' % esc(t) for t in s['paragraphs'])) for s in p['sections'])
    gallery = ''.join(
        '<figure class="showcase-tile"><a href="%s">%s</a><figcaption>%s</figcaption></figure>'
        % (esc(asset(root, img_url(e['image']))), img_tag(root, e['image'], 'Xinpu Drying %s' % e['title']),
           esc(e['title']))
        for i, e in enumerate(equipment))
    profile_paragraphs = ''.join('<p>%s</p>' % esc(t) for t in p['profile_paragraphs'])
    body = '''%s
<section class="section">
  <div class="container">
    %s
    %s
  </div>
</section>
<section class="section company-profile-section">
  <div class="container company-profile">
    <figure class="company-profile-media">
      %s
      <figcaption>%s</figcaption>
    </figure>
    <div class="company-profile-copy">
      %s
      %s
    </div>
  </div>
</section>
<section class="section section--mist">
  <div class="container">
    %s
    <div class="showcase" data-showcase aria-roledescription="carousel" aria-label="Manufacturing equipment in the Xinpu Drying production base">
      <div class="showcase-viewport" data-showcase-viewport>
        <div class="showcase-track" data-showcase-track>%s</div>
      </div>
      <button type="button" class="showcase-arrow showcase-arrow--prev" data-showcase-prev aria-label="Previous equipment">%s</button>
      <button type="button" class="showcase-arrow showcase-arrow--next" data-showcase-next aria-label="Next equipment">%s</button>
    </div>
  </div>
</section>
<section class="section">
  <div class="container">
    %s
    <ul class="check-list check-list--2">%s</ul>
    <p><a class="btn btn-outline" href="%s">View certificates</a></p>
  </div>
</section>
%s''' % (
        page_head(root, [('Home', ''), ('About us', 'about/')], 'About us', p['title'], p['lead']),
        about_nav(root, 'about/'),
        stats_grid(site['about_stats'], 'stats stats--about'),
        img_tag(root, p['profile_image'], p['profile_image_alt']),
        esc(p['profile_image_caption']),
        section_head('Company profile', p['profile_title'], p['profile_intro']),
        profile_paragraphs,
        section_head('Facilities', p['equipment_title'], p['equipment_intro']),
        gallery,
        icon('arrow', 'icon icon-sm flip'),
        icon('arrow', 'icon icon-sm'),
        section_head('Qualifications', 'Certifications and licenses'),
        ''.join('<li>%s %s</li>' % (icon('check', 'icon icon-sm'), esc(c)) for c in site['certifications']),
        esc(url(root, 'about/honors/')),
        cta_band(root))
    return layout(title=p['meta_title'], description=p['meta_description'], path='about/', depth=1, body=body,
                  active='about', jsonld=[org_jsonld(), breadcrumb_jsonld([('Home', ''), ('About us', 'about/')])])


def culture_page():
    root = root_for(2)
    p = pages['culture']
    items = []
    for item in p['items']:
        if item.get('lines'):
            inner = '<ul class="philosophy">%s</ul>' % ''.join('<li>%s</li>' % esc(line) for line in item['lines'])
        else:
            inner = '<p>%s</p>' % esc(item['text'])
        items.append('<article class="panel"><h2>%s</h2>%s</article>' % (esc(item['title']), inner))
    body = '''%s
<section class="section">
  <div class="container">
    %s
    <div class="stack">%s</div>
  </div>
</section>
%s''' % (page_head(root, [('Home', ''), ('About us', 'about/'), ('Company Culture', 'about/culture/')],
                   'Culture', p['title'], p['lead']),
              about_nav(root, 'about/culture/'), ''.join(items), cta_band(root))
    crumbs = [('Home', ''), ('About us', 'about/'), ('Company Culture', 'about/culture/')]
    return layout(title=p['meta_title'], description=p['meta_description'], path='about/culture/', depth=2, body=body,
                  active='about', jsonld=[org_jsonld(), breadcrumb_jsonld(crumbs)])


def honors_page():
    root = root_for(2)
    p = pages['honors']
    blocks = []
    for key, label in p['groups'].items():
        cards = ''.join(
            '<figure class="honor-card"><a href="%s">%s</a><figcaption><strong>%s</strong><span>%s</span></figcaption></figure>'
            % (esc(asset(root, img_url(h['image']))), img_tag(root, h['image'], h['title']),
               esc(h['title']), esc(h['caption'])) for h in honors if h['group'] == key)
        blocks.append('<section class="honor-group"><h2>%s</h2><div class="honor-grid">%s</div></section>' % (esc(label), cards))
    body = '''%s
<section class="section">
  <div class="container">
    %s
    %s
    <p class="note">%s</p>
  </div>
</section>
%s''' % (page_head(root, [('Home', ''), ('About us', 'about/'), ('Honors & Qualifications', 'about/honors/')],
                   'Honors', p['title'], p['lead']),
              about_nav(root, 'about/honors/'), ''.join(blocks), esc(p['note']), cta_band(root))
    crumbs = [('Home', ''), ('About us', 'about/'), ('Honors & Qualifications', 'about/honors/')]
    return layout(title=p['meta_title'], description=p['meta_description'], path='about/honors/', depth=2, body=body,
                  active='about', jsonld=[org_jsonld(), breadcrumb_jsonld(crumbs)])


def history_page():
    root = root_for(2)
    p = pages['history']
    timeline = ''.join('<li class="timeline-item"><p class="timeline-year">%s</p><div><p>%s</p></div></li>'
                       % (esc(t['year']), esc(t['text'])) for t in p['timeline'])
    milestones = ''.join(
        '<li><time datetime="%s">%s</time><a href="%s">%s</a></li>'
        % (esc(a['date']), esc(a['date']), esc(url(root, 'news/%s/' % a['slug'])), esc(a['title']))
        for a in news['items'][:8])
    body = '''%s
<section class="section">
  <div class="container">
    %s
    <ol class="timeline">%s</ol>
  </div>
</section>
<section class="section section--mist">
  <div class="container">
    %s
    <ul class="milestone-list">%s</ul>
    <p><a class="btn btn-outline" href="%s">All news</a></p>
  </div>
</section>
%s''' % (page_head(root, [('Home', ''), ('About us', 'about/'), ('Development History', 'about/history/')],
                   'History', p['title'], p['lead']),
              about_nav(root, 'about/history/'), timeline,
              section_head('Milestones', p['milestones_title'], 'Project deliveries, exhibitions and technology milestones reported in our news.'),
              milestones, esc(url(root, 'news/')), cta_band(root))
    crumbs = [('Home', ''), ('About us', 'about/'), ('Development History', 'about/history/')]
    return layout(title=p['meta_title'], description=p['meta_description'], path='about/history/', depth=2, body=body,
                  active='about', jsonld=[org_jsonld(), breadcrumb_jsonld(crumbs)])


# ------------------------------------------------------------------ products

def showcase_categories():
    """The categories shown as cards in the Equipment categories section."""
    return [c for c in products['categories'] if c['slug'] in SHOWCASE_CATEGORIES]


def products_index():
    root = root_for(1)
    cards = []
    for c in showcase_categories():
        image = c['image'] if c.get('image') else PRODUCT_BY_SLUG['reciprocating-grate']['gallery'][0]
        cards.append('''<article class="card category-card">
  <a class="card-media" href="%s" tabindex="-1" aria-hidden="true">%s</a>
  <div class="card-body">
    <h2 class="card-title"><a href="%s">%s</a></h2>
    <p class="card-text">%s</p>
    <span class="card-link">%s %s</span>
  </div>
</article>''' % (esc(url(root, 'products/%s/' % c['slug'])), img_tag(root, image, c['name'], cls='card-img'),
                 esc(url(root, 'products/%s/' % c['slug'])), esc(c['name']), esc(clip(c['description'], 150)),
                 ('%d products' % len(c['products'])) if c['products'] else 'Built to order', icon('arrow', 'icon icon-sm')))
    index_blocks = []
    for c in products['categories']:
        items = [PRODUCT_BY_SLUG[s] for s in c['products']]
        if not items:
            continue
        links = ''.join('<li><a href="%s">%s</a><span>%s</span></li>'
                        % (esc(url(root, 'products/%s/%s/' % (c['slug'], p['slug']))), esc(p['title']), esc(clip(p['summary'], 90)))
                        for p in items)
        index_blocks.append('<section class="index-group"><h3><a href="%s">%s</a></h3><ul class="index-list">%s</ul></section>'
                            % (esc(url(root, 'products/%s/' % c['slug'])), esc(c['name']), links))
    body = '''%s
<section class="section">
  <div class="container">
    %s
    <div class="grid grid-3">%s</div>
  </div>
</section>
<section class="section section--mist">
  <div class="container">
    %s
    <div class="index-groups">%s</div>
  </div>
</section>
%s''' % (
        page_head(root, [('Home', ''), ('Products', 'products/')], 'Products', 'Drying & Calcination Equipment',
                  'Thirty equipment models across six categories, from laboratory spray dryers to an 18 m lithium-battery spray drying tower (130,000 t/y of black powder) and a 45,000 t/y ferric phosphate flash-drying and rotary kiln line.'),
        section_head('Categories', 'Equipment categories'),
        ''.join(cards),
        section_head('Index', 'All products', 'Every product page includes the working principle, performance characteristics, applications and technical specifications.'),
        ''.join(index_blocks),
        cta_band(root))
    ordered_items = [PRODUCT_BY_SLUG[s]
                     for c in products['categories']
                     for s in c['products']]
    item_list = {
        '@type': 'ItemList',
        'name': 'Drying and calcination equipment',
        'numberOfItems': len(ordered_items),
        'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': p['title'],
             'url': abs_url('products/%s/%s/' % (p['category'], p['slug']))}
            for i, p in enumerate(ordered_items)],
    }
    return layout(title='Drying & Calcination Equipment | Products | Xinpu Drying',
                  description='Spray dryers, flash dryers, rotary kilns, mesh-belt calcination furnaces, closed-loop drying systems, combustion and auxiliary equipment from Jiangsu Xinpu Drying.',
                  path='products/', depth=1, body=body, active='products',
                  jsonld=[org_jsonld(), breadcrumb_jsonld([('Home', ''), ('Products', 'products/')]), item_list])


def category_page(c):
    root = root_for(2)
    path = 'products/%s/' % c['slug']
    items = [PRODUCT_BY_SLUG[s] for s in c['products']]
    cards = ''.join(product_card(root, p, show_category=False) for p in items)
    main = '<div class="grid grid-3">%s</div>' % cards if items else ''
    extra = ''
    if c.get('built_to_order'):
        rows = ''.join(
            '<article class="panel"><h3>%s</h3><p>%s</p><p class="panel-meta">Built to order - <a href="%s">request a quotation</a></p></article>'
            % (esc(b['name']), esc(b['description']), esc(url(root, 'contact/?product=%s#inquiry' % b['name'].lower().replace(' ', '-'))))
            for b in c['built_to_order'])
        extra = '''<div class="bto">
  <h2 class="sub-head">Built to order</h2>
  <p>These equipment types are engineered and manufactured to your specification as part of our non-standard equipment range.</p>
  <div class="grid grid-3">%s</div>
  <p><a class="btn btn-outline" href="%s">View combustion equipment</a></p>
</div>''' % (rows, esc(url(root, 'products/combustion-equipment/')))
    others = ''.join('<li><a href="%s">%s</a></li>' % (esc(url(root, 'products/%s/' % o['slug'])), esc(o['name']))
                     for o in products['categories'] if o['slug'] != c['slug'])
    body = '''%s
<section class="section">
  <div class="container">
    %s
    %s
    %s
  </div>
</section>
<section class="section section--mist">
  <div class="container">
    %s
    <ul class="pill-list">%s</ul>
  </div>
</section>
%s''' % (
        page_head(root, [('Home', ''), ('Products', 'products/'), (c['name'], path)], 'Products', c['name'], c['description']),
        section_head('Equipment', '%s models' % c['name'], '%d products in this category.' % len(items)) if items else '',
        main, extra,
        section_head('Explore', 'Other equipment categories'),
        others, cta_band(root))
    item_list = {
        '@type': 'ItemList', 'name': c['name'], 'numberOfItems': len(items),
        'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': p['title'],
             'url': abs_url('products/%s/%s/' % (c['slug'], p['slug']))} for i, p in enumerate(items)],
    }
    return layout(title='%s | Xinpu Drying' % c['title'], description=clip(c['description'], 155), path=path, depth=2,
                  body=body, active='products', og_image=abs_url(img_url(c['image'])),
                  jsonld=[org_jsonld(), breadcrumb_jsonld([('Home', ''), ('Products', 'products/'), (c['name'], path)]), item_list])


def product_detail(p):
    root = root_for(3)
    c = CATEGORY_BY_SLUG[p['category']]
    path = 'products/%s/%s/' % (c['slug'], p['slug'])
    crumbs = [('Home', ''), ('Products', 'products/'), (c['name'], 'products/%s/' % c['slug']), (p['title'], path)]
    main_img = img_tag(root, p['gallery'][0], p['gallery_alt'][0], lazy=False)
    thumbs = []
    for i, g in enumerate(p['gallery']):
        entry = img_tag(root, g, '', variant='card' if i == 0 else 'main')
        thumbs.append(
            '<button type="button" class="gallery-thumb%s" data-src="%s" data-alt="%s" data-w="%d" data-h="%d" aria-label="Show image %d of %d">%s</button>'
            % (' is-active' if i == 0 else '', esc(asset(root, img_url(g))),
               esc(p['gallery_alt'][i]), media_w(g), media_h(g), i + 1, len(p['gallery']), entry))
    gallery = '''<div class="gallery" data-gallery>
  <div class="gallery-main">%s</div>
  <div class="gallery-thumbs">%s</div>
</div>''' % (main_img, ''.join(thumbs)) if len(p['gallery']) > 1 else '<div class="gallery"><div class="gallery-main">%s</div></div>' % main_img
    info = '''<div class="product-info">
  <p class="eyebrow">%s</p>
  <h1>%s</h1>
  <p class="product-summary">%s</p>
  <dl class="spec-list">
    <div><dt>Category</dt><dd><a href="%s">%s</a></dd></div>
    <div><dt>Customization</dt><dd>Supported - non-standard design to your material and capacity</dd></div>
    <div><dt>Industries</dt><dd>%s</dd></div>
  </dl>
  <div class="product-actions">
    <a class="btn btn-primary" href="%s">Request a quote</a>
    <a class="btn btn-outline" href="tel:%s">%s %s</a>
  </div>
  <p class="product-contact">Or email <a href="mailto:%s">%s</a></p>
</div>''' % (
        esc(c['name']), esc(p['title']), esc(p['summary']),
        esc(url(root, 'products/%s/' % c['slug'])), esc(c['name']), esc(INDUSTRIES_SERVED),
        esc(url(root, 'contact/?product=%s#inquiry' % p['slug'])),
        esc(site['contact']['phone_href']), icon('phone', 'icon icon-sm'), esc(site['contact']['phone_display']),
        esc(site['contact']['sales_email']), esc(site['contact']['sales_email']))
    related = [x for x in products['items'] if x['category'] == p['category'] and x['slug'] != p['slug']][:4]
    if len(related) < 4:
        related += [x for x in products['items'] if x['category'] != p['category'] and x['slug'] not in [r['slug'] for r in related]][:4 - len(related)]
    related_html = ''
    if related:
        related_html = '''<section class="section section--mist">
  <div class="container">
    %s
    <div class="grid grid-4">%s</div>
  </div>
</section>''' % (section_head('Related', 'Related equipment'), ''.join(product_card(root, r) for r in related))
    body = '''%s
<section class="section product-top-section">
  <div class="container product-top">
    %s
    %s
  </div>
</section>
<section class="section product-body">
  <div class="container">
    <div class="prose">%s</div>
  </div>
</section>
%s
%s''' % (
        page_head(root, crumbs[:-1], 'Products', '', None, cls='page-head--compact'),
        gallery, info, localize(root, p['body_html']), related_html, cta_band(root))
    # the compact head only shows the breadcrumb; the visible H1 lives in the info column
    product_ld = {
        '@type': 'Product',
        'name': p['title'],
        'description': p['summary'],
        'image': [img_abs(img_url(g)) for g in p['gallery']],
        'category': c['name'],
        'brand': {'@type': 'Brand', 'name': site['short_name']},
        'manufacturer': {'@id': BASE + '/#organization'},
        'url': abs_url(path),
    }
    return layout(title=p['meta_title'], description=p['meta_description'], path=path, depth=3, body=body,
                  active='products', og_image=img_abs(img_url(p['gallery'][0])),
                  jsonld=[org_jsonld(), breadcrumb_jsonld(crumbs), product_ld])


def media_w(original):
    from lib import media
    return media[original].get('w', 0)


def media_h(original):
    from lib import media
    return media[original].get('h', 0)
