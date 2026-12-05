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
| `assets-manifest.json` | Every image and font with size and checksum, for publishing to a server |
| JSON-LD | Organization, WebSite, Product, Article, NewsArticle, FAQPage, BreadcrumbList and ItemList markup in each page |

## Repository layout

```
docs/                 the site (HTML, CSS, JS, fonts, images)
  index.html          home page
  about/ products/ solutions/ news/ service/ contact/
  404.html            not-found page
  *.html              redirects from the old URLs of en.jsxpdrying.com
  assets/css/js/fonts/img
  assets-manifest.json
assets-src/           base64-encoded copies of docs/assets/img and docs/assets/fonts
src/                  static site generator and content
  build.py            entry point: writes every page into docs/ and the asset manifest
  lib.py              layout shell, navigation, cards, JSON-LD
  pages.py            home, about, products
  pages_content.py    solutions, news, service, contact, robots/sitemap/llms
  content/*.json      site settings and all page content
tools/
  build_content.py    converts the crawled source pages into src/content/*.json
  optimize_media.py   converts the source images to WebP and writes media.json
  add_content.py      adds a news article or a solution case, with image processing
  sync_assets.py      keeps assets-src/ in sync with docs/assets/ and publishes it
  deploy_assets.py    verifies the manifest and rsyncs the site to a remote server
  check_site.py       validates links, assets, titles, H1 and JSON-LD in docs/
  deploy-pages.workflow.yml   copy of the publishing workflow
.github/workflows/deploy-pages.yml
```

## How the site is published

Settings -> Pages -> Source: **GitHub Actions**. Every push to `main` runs `.github/workflows/deploy-pages.yml`:

1. The base64 files under `assets-src/` are decoded into `docs/assets/` and checked against `assets-src/MANIFEST.txt`.
2. `python3 src/build.py` regenerates every page from `src/content/` and writes `docs/assets-manifest.json`.
3. `python3 tools/check_site.py` validates links, assets, titles and JSON-LD; the build fails if anything is broken.
4. The contents of `docs/` are uploaded and deployed to GitHub Pages.

Because the site is rebuilt from `src/content/` on every push, adding a news article or a case is only a commit. The encoded copies exist because the GitHub connector used to publish this repository can only write text files.

## Adding news, cases and images

Every uploaded picture becomes two derivatives, the original is never stored:

| Derivative | Ratio | Size | Budget | Used for |
| --- | --- | --- | --- | --- |
| cover | 16:10 (news), 4:3 (case) | 800 x 500 / 800 x 600 | 80-90 KB | list pages, og:image |
| body | original ratio, max 1600 px wide | <= 1600 px | 250 KB | inside the article |

If a file is over the budget the encoder lowers the quality first and then the width, until it fits. The cover crop follows `--focus x,y` (default 0.5,0.5), so the subject can be kept in frame.

```bash
python3 tools/add_content.py --type news --title "Your headline" --date 2026-12-05 \
    --category company-news --summary "One or two sentences for the list page" \
    --body body.md --image photo.jpg --focus 0.5,0.4
```

```bash
python3 tools/add_content.py --type case --title "Your project title" \
    --industry lithium-battery-materials --summary "..." --body body.md --image photo.jpg
```

Then:

```bash
python3 src/build.py          # rebuild docs/ and the asset manifest
python3 tools/check_site.py   # validate
python3 tools/sync_assets.py  # refresh assets-src/ (add --push to publish)
```

## Publishing to an own server

The build writes `docs/assets-manifest.json` with the path, size, width, height and SHA-256 of every image and font. `tools/deploy_assets.py` verifies that list and copies exactly those files to a server:

```bash
python3 tools/deploy_assets.py --list                                  # what would be uploaded
python3 tools/deploy_assets.py --host deploy@203.0.113.10 --path /var/www/xinpu \
    --scope assets --dry-run                                           # rehearsal
python3 tools/deploy_assets.py --host deploy@203.0.113.10 --path /var/www/xinpu --scope assets
python3 tools/deploy_assets.py --host deploy@203.0.113.10 --path /var/www/xinpu --scope site
```

`--scope assets` uploads only images and fonts, `--scope site` uploads the whole built site.

To let the pages load the images from that server, set the image base in `src/content/site.json`:

```json
"image_base": "https://img.example-overseas.com"
```

After a rebuild every image URL becomes absolute and points at that host, while CSS, JavaScript and fonts stay relative to the site. Empty means the images are served next to the pages.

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
- 图片是双轨处理：封面统一裁切（新闻 16:10、案例 4:3，800px，≤90KB），正文图保留原比例、限宽 1600、≤250KB，全部 WebP，原图不入库；`--focus 0.5,0.4` 可以指定裁切焦点。
- 放到自己的海外服务器：构建会生成 `docs/assets-manifest.json`（路径/大小/宽高/sha256），用 `python3 tools/deploy_assets.py --host 用户@服务器 --path /var/www/xinpu --scope site` 校验后 rsync 上去；再把 `src/content/site.json` 的 `image_base` 改成图片域名（如 `https://img.example-overseas.com`），重建后页面就改从服务器加载图片。
- 图片是二进制文件，发布工具只能写文本，所以 GitHub 仓库里用 base64 文本保存在 `assets-src/`；等自己的服务器就绪后可以删掉这个目录，仓库变成纯代码，AI 抓取 HTML 文本不受影响。
- 更换域名：修改 `src/content/site.json` 的 `base_url` 后重新构建，再到 Pages 设置里添加域名。
