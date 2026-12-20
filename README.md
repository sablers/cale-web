# cale-web

Landing page, privacy policy and support page for **Cale (케일)**, served at https://heycale.com via GitHub Pages.

- `site/` is the published folder (static HTML/CSS, no build step). Pages: `/`, `/privacy/`, `/support/`, `404.html`.
- `site/CNAME` = `heycale.com`. `www.heycale.com` redirects to the apex (GitHub Pages).
- Deploy: push to `main` → `.github/workflows/pages.yml` publishes `site/`.
- DNS: Porkbun. Apex A/AAAA → GitHub Pages IPs, `www` CNAME → `sablers.github.io`.
- App repo: [sablers/cale-ios](https://github.com/sablers/cale-ios). Contact: info@sablers.com.
- Local preview: `cd site && python3 -m http.server 8000`.
- Design follows the app (cale-design `tokens/`): light = Fresh Mint, dark = Blue Lime via `prefers-color-scheme`; 빼꼼 is inline SVG (v7 shape). Invite links `heycale.com/i/CODE` go through `404.html` to `/i/?c=CODE`.
- App screens in `site/assets/shots/` are light/dark pairs (600px webp) from cale-design `screens/ios`; the hero chat is HTML (`#demo` + `assets/site.js`).
- Fonts: Apple devices use the system font like the iOS app; others get Pretendard subset to the site's characters. After changing page text run `python3 tools/subset-fonts.py <cale-design>/fonts/pretendard`.
- OG images: edit `tools/og/*.html`, then `node tools/og/render.js` (Playwright).
