# Xinpu Drying - English website (static HTML)

English website of **Jiangsu Xinpu Drying Engineering Technology Co., Ltd.** (江苏鑫普干燥工程科技有限公司), a manufacturer of drying and calcination equipment. The site is published with GitHub Pages from the `docs/` folder.

- Live site: <https://calercai2026-cpu.github.io/xinpu-drying-website/>
- Chinese site: <https://www.jsxpdrying.com/>

## Why static HTML

The site is plain server-rendered HTML with no client-side framework, so search engines and AI crawlers (GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended and others) can read every page without executing JavaScript.

Machine-readable files in `docs/`:

| File | Purpose |
| --- | --- |
| `robots.txt` | Allows search engines and AI crawlers, points to the sitemap |
| `sitemap.xml` | All 84 canonical pages |
| `llms.txt` | Short index of the site for language models |
| `llms-full.txt` | Full plain-text content of every page |
| JSON-LD | Organization, WebSite, Product, Article, NewsArticle, FAQPage, BreadcrumbList and ItemList markup in each page |

## Repository layout

```
docs/                 published site (GitHub Pages)
  index.html          home page
  about/ products/ solutions/ news/ service/ contact/
  404.html            not-found page
  *.html              redirects from the old URLs of en.jsxpdrying.com
  assets/css/js/fonts/img
src/                  static site generator and content
  build.py            entry point: writes every page into docs/
  lib.py              layout shell, navigation, cards, JSON-LD
  pages.py            home, about, products
  pages_content.py    solutions, news, service, contact, robots/sitemap/llms
  content/*.json      site settings and all page content
tools/
  build_content.py    converts the crawled source pages into src/content/*.json
  optimize_media.py   converts the source images to WebP and writes media.json
  check_site.py       validates links, assets, titles, H1 and JSON-LD in docs/
```

## Rebuild

```bash
python3 src/build.py        # regenerate docs/ from src/content
python3 tools/check_site.py # verify the built site
```

The generator uses only the Python standard library. `tools/build_content.py` and `tools/optimize_media.py` are only needed when the source material changes; they expect a folder with the downloaded source pages (`content.json`) and original images (`images/`), and `optimize_media.py` requires Pillow.

## Site address

Canonical URLs, `sitemap.xml`, `robots.txt` and the `llms*.txt` files use `base_url` in `src/content/site.json`. Change it and rebuild when a custom domain is connected (for example `https://en.jsxpdrying.com`), and add the domain under Settings -> Pages.

## Content notes

- Text and images come from the original site <https://en.jsxpdrying.com>. Product, project and news texts are kept as published; obvious machine-translation errors were corrected on the About, Culture and History pages.
- The four service pages of the original site were empty. Quality assurance, customer service, ordering process and FAQ were written from facts stated elsewhere on the site.
- Images hosted on the WeChat CDN were no longer retrievable and were removed from two news articles.
- Certificates H22-H26 (TÜV SÜD PED, EAC, NB, ASME U, ASME S) are issued to the affiliated company *Anhui Jinma Thermal Energy Equipment Co., Ltd.*; the captions on the Honors page state this. The statements about the Class A2 pressure vessel manufacturing licence and ASME certification are taken from the original site text.
- Product specifications are typical values; equipment is engineered to order.

## Fonts

Spectral, IBM Plex Sans and IBM Plex Mono, self-hosted in `docs/assets/fonts/` under the SIL Open Font License 1.1 (licence texts are in the same folder).

## Inquiry form

The form on the contact page opens the visitor's email program with the inquiry pre-filled (`mailto:`), so no data is stored on the site. To use a form service instead, change the `action` of the form in `src/pages_content.py` (`contact_page`) and remove the `data-inquiry` attribute.

## 维护说明（中文）

- 站点是纯静态 HTML，发布目录为 `docs/`，在 GitHub 仓库 Settings -> Pages 选择 “Deploy from a branch”，分支 `main`、目录 `/docs`。
- 修改内容：编辑 `src/content/*.json` 后运行 `python3 src/build.py`。
- 更换域名：修改 `src/content/site.json` 的 `base_url` 后重新构建。
