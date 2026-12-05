#!/usr/bin/env python3
"""Build the Xinpu Drying static site into docs/ (the GitHub Pages publishing directory).

Usage:  python3 src/build.py
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pages  # noqa: E402
import pages_content  # noqa: E402
from lib import BASE, BUILD_DATE, DOCS, news, products, redirects, site, solutions, write  # noqa: E402

ASSET_EXT = ('.webp', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', '.woff2', '.woff', '.ttf')


def write_manifest():
    """Write docs/assets-manifest.json: the exact list of files a server has to host."""
    files = []
    for folder in ('assets/img', 'assets/fonts'):
        base = os.path.join(DOCS, folder)
        for dirpath, _dirs, names in os.walk(base):
            for name in sorted(names):
                if not name.lower().endswith(ASSET_EXT):
                    continue
                full = os.path.join(dirpath, name)
                rel = os.path.relpath(full, DOCS).replace(os.sep, '/')
                data = open(full, 'rb').read()
                item = {'path': rel, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
                try:
                    from PIL import Image
                    with Image.open(full) as im:
                        item['width'], item['height'] = im.size
                except Exception:
                    pass
                files.append(item)
    files.sort(key=lambda item: item['path'])
    manifest = {
        'generated': BUILD_DATE,
        'site': BASE,
        'count': len(files),
        'total_bytes': sum(item['bytes'] for item in files),
        'files': files,
    }
    write('assets-manifest.json', json.dumps(manifest, ensure_ascii=False, indent=1) + '\n')
    return manifest


def clean():
    """Remove generated files from docs/ while keeping the assets directory."""
    removed = 0
    for folder, _dirs, files in os.walk(DOCS):
        for name in files:
            full = os.path.join(folder, name)
            rel = os.path.relpath(full, DOCS).replace(os.sep, '/')
            if not rel.startswith('assets/'):
                os.remove(full)
                removed += 1
    return removed


def main():
    removed = clean()
    entries = []

    def emit(file_path, url_path, html, lastmod=None, priority='0.7'):
        write(file_path, html)
        entries.append((url_path, lastmod or BUILD_DATE, priority))

    emit('index.html', '', pages.home(), priority='1.0')
    emit('about/index.html', 'about/', pages.about_page(), priority='0.8')
    emit('about/culture/index.html', 'about/culture/', pages.culture_page(), priority='0.6')
    emit('about/honors/index.html', 'about/honors/', pages.honors_page(), priority='0.7')
    emit('about/history/index.html', 'about/history/', pages.history_page(), priority='0.6')

    emit('products/index.html', 'products/', pages.products_index(), priority='0.9')
    for c in products['categories']:
        emit('products/%s/index.html' % c['slug'], 'products/%s/' % c['slug'], pages.category_page(c), priority='0.8')
    for p in products['items']:
        emit('products/%s/%s/index.html' % (p['category'], p['slug']),
             'products/%s/%s/' % (p['category'], p['slug']), pages.product_detail(p), priority='0.8')

    emit('solutions/index.html', 'solutions/', pages_content.solutions_index(), priority='0.8')
    for ind in solutions['industries']:
        emit('solutions/%s/index.html' % ind['slug'], 'solutions/%s/' % ind['slug'],
             pages_content.industry_page(ind), priority='0.7')
    for p in solutions['items']:
        emit('solutions/%s/%s/index.html' % (p['industry'], p['slug']),
             'solutions/%s/%s/' % (p['industry'], p['slug']), pages_content.project_detail(p), priority='0.7')

    emit('news/index.html', 'news/', pages_content.news_index(), priority='0.8')
    for c in news['categories']:
        emit('news/%s/index.html' % c['slug'], 'news/%s/' % c['slug'],
             pages_content.news_index(c['slug']), priority='0.6')
    for a in news['items']:
        emit('news/%s/index.html' % a['slug'], 'news/%s/' % a['slug'],
             pages_content.article_detail(a), lastmod=a['date'], priority='0.6')

    emit('service/index.html', 'service/', pages_content.service_page(), priority='0.7')
    emit('contact/index.html', 'contact/', pages_content.contact_page(), priority='0.8')

    write('404.html', pages_content.not_found_page())
    pages_content.sitemap_xml(entries)
    pages_content.robots_txt()
    pages_content.llms_txt()
    pages_content.llms_full_txt()
    pages_content.redirect_pages()
    write('.nojekyll', '')
    if site.get('custom_domain'):
        write('CNAME', site['custom_domain'] + '\n')
    manifest = write_manifest()
    print('asset manifest: %d files, %.1f MB' % (manifest['count'], manifest['total_bytes'] / 1048576))
    print('cleaned %d stale files' % removed)
    print('pages: %d (+ 404.html, %d redirects, robots.txt, sitemap.xml, llms.txt, llms-full.txt)'
          % (len(entries), len(redirects)))


if __name__ == '__main__':
    main()
