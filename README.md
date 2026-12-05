# Xinpu Drying - English website (static HTML)

English website of **Jiangsu Xinpu Drying Engineering Technology Co., Ltd.** (江苏鑫普干燥工程科技有限公司), a manufacturer of drying and calcination equipment. The site is published with GitHub Pages.

- Live site: <https://calercai2026-cpu.github.io/xinpu-drying-website/>
- Chinese site: <https://www.jsxpdrying.com/>

## Why static HTML

The site is plain server-rendered HTML with no client-side framework, so search engines and AI crawlers (GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended and others) can read every page without executing JavaScript.

Machine-readable files in `docs/`:

| File | Purpose |
| --- | --- |
| `robots.txt` | Allows search engines and AI crawlers, points to the sitemap |
| `sitemap.xml` | All canonical pages |
| `llms.txt` | Short index of the site for language models |
| `llms-full.txt` | Full plain-text content of every page |
| JSON-LD | Organization, WebSite, Product, Article, NewsArticle, FAQPage, BreadcrumbList and ItemList markup in each page |

## Repository layout

```
docs/                 the site (HTML, CSS, JS, fonts, images)
  index.html          home page
  about/ products/ solutions/ news/ service/ contact/
  404.html            not-found page
  *.html              redirects from the old URLs of en.jsxpdrying.com
  assets/css/js/fonts/img
assets-src/           base64-encoded copies of docs/assets/img and docs/assets/fonts
src/                  static site generator and content
  build.py            entry point: writes every page into docs/
  lib.py              layout shell, navigation, cards, JSON-LD
  pages.py            home, about, products
  pages_content.py    solutions, news, service, contact, robots/sitemap/llms
  content/*.json      site settings and all page content
tools/
  build_content.py    converts the crawled source pages into src/content/*.json
  optimize_media.py   converts the source images to WebP and writes media.json
  add_content.py      adds a news article or a solution case (with images)
  sync_assets.py      keeps assets-src/ in sync with docs/assets/ and publishes it
  check_site.py       validates links, assets, titles, H1 and JSON-LD in docs/
  deploy-pages.workflow.yml   copy of the publishing workflow
.github/workflows/deploy-pages.yml
```

## How the site is published

Settings -> Pages -> Source: **GitHub Actions**. Every push to `main` runs `.github/workflows/deploy-pages.yml`:

1. The base64 files under `assets-src/` are decoded into `docs/assets/` and checked against `assets-src/MANIFEST.txt`.
2. `python3 src/build.py` regenerates every page from `src/content/`.
3. `python3 tools/check_site.py` validates links, assets, titles and JSON-LD; the build fails if anything is broken.
4. The contents of `docs/` are uploaded and deployed to GitHub Pages.

Because the site is rebuilt from `src/content/` on every push, adding a news article or a case is only a commit. The encoded copies exist because the GitHub connector used to publish this repository can only write text files.

## Adding news, cases and images

New article (Markdown or HTML body, images optional):

```bash
python3 tools/add_content.py --type news --title "Your headline" --date 2026-12-05 \
    --category company-news --summary "One or two sentences for the list page" \
    --body body.md --image photo.jpg
```

New case:

```bash
python3 tools/add_content.py --type case --title "Your project title" \
    --industry lithium-battery-materials --summary "..." --body body.md --image photo.jpg
```

The script writes the entry into `src/content/news.json` or `src/content/solutions.json`, converts the images to WebP in `docs/assets/img/` and references them from the body. Then:

```bash
python3 src/build.py          # rebuild docs/
python3 tools/check_site.py   # validate
python3 tools/sync_assets.py  # refresh assets-src/ (add --push to publish)
```

Images are the only part that cannot be written as plain text, so they are stored base64-encoded under `assets-src/` and decoded by the workflow. Adding an article therefore needs the encoded copy of every new image, which `tools/sync_assets.py --push` uploads.

Editing `src/content/news.json` directly in the GitHub web editor works as well: push the change and the workflow rebuilds and publishes it.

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

- 站点是纯静态 HTML，通过 GitHub Actions 发布：仓库 Settings -> Pages -> Source 选择 “GitHub Actions”，并添加 `.github/workflows/deploy-pages.yml`。
- 每次推送到 main，工作流会自动解码 `assets-src/` 里的图片、重新生成 `docs/` 并发布，所以新增内容只要提交即可生效。
- 新增新闻/案例：`python3 tools/add_content.py --type news --title "标题" --summary "摘要" --body body.md --image 图片.jpg`，然后 `python3 src/build.py`、`python3 tools/check_site.py`、`python3 tools/sync_assets.py --push`。
- 图片是二进制文件，发布工具只能写文本，所以仓库里用 base64 文本保存在 `assets-src/`，工作流发布前会解码。
- 更换域名：修改 `src/content/site.json` 的 `base_url` 后重新构建，再到 Pages 设置里添加域名。
