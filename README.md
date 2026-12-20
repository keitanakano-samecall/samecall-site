# Samecall 会社サイト

- `dist/` … 公開用一式（index / contact / privacy / 404 / OGP画像 / favicon / robots.txt / sitemap.xml / _headers）
- 元原稿は `src/`（`top.html` が本文、`corp.css` が会社サイト用の見た目、`base.css` は Rolebaton のLPと共通）
- 直したら `python3 build.py` で `dist/` を作り直す。設定は `config.json`
- 公開は Cloudflare Workers（設定は `wrangler.jsonc`。main に push すると自動で公開）
- お問い合わせフォームの受け口は Rolebaton サイトと共通（rolebaton-site の `form/apps-script.gs`）
