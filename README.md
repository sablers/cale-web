# cale-web

Landing page, privacy policy and support page for **Cale (케일)**, served at https://heycale.com via GitHub Pages.

- `site/` is the published folder (static HTML/CSS, no build step). Pages: `/`, `/privacy/`, `/support/`, `404.html`.
- `site/CNAME` = `heycale.com`. `www.heycale.com` redirects to the apex (GitHub Pages).
- Deploy: push to `main` → `.github/workflows/pages.yml` publishes `site/`.
- DNS: Porkbun. Apex A/AAAA → GitHub Pages IPs, `www` CNAME → `sablers.github.io`.
- App repo: [sablers/cale-ios](https://github.com/sablers/cale-ios). Contact: info@sablers.com.
- Local preview: `cd site && python3 -m http.server 8000`.
