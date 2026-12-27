# cale-web

Landing page, privacy policy and support page for **Cale (케일)**, served at https://heycale.com via GitHub Pages.

- `site/` is the published folder (static HTML/CSS, no build step). Pages: `/`, `/terms/`, `/privacy/`, `/support/`, `/account/delete/`, `404.html`.
- `site/CNAME` = `heycale.com`. `www.heycale.com` redirects to the apex (GitHub Pages).
- Deploy: explicitly dispatch `.github/workflows/pages.yml` on `main` with `source_sha` equal to the exact signed current main SHA after its static-site CI succeeds. The release checks the exact static tree and app-link inputs and uploads `site/` once (including hidden files) through the existing Pages environment. Source merges do not deploy. Verify the public site after actual deployment.
- DNS: Porkbun. Apex A/AAAA → GitHub Pages IPs, `www` CNAME → `sablers.github.io`.
- App repo: [sablers/cale-ios](https://github.com/sablers/cale-ios). Contact: info@sablers.com.
- Local preview: `cd site && python3 -m http.server 8000`.
- PR/main and local static check: `python3 -B tools/test-check-site.py && python3 -B tools/check-site.py && python3 -B tools/test_app_links.py -v && node --test tools/test-errors.mjs tools/marketing-analytics.test.mjs` (offline; checks the publish tree, required legal routes, local links, app-link inputs and what error tracking may send). This does not replace deployed HTTP or installed-device checks.
- Design follows the app (cale-design `tokens/`): light = Fresh Mint, dark = Blue Lime via `prefers-color-scheme`; 빼꼼 is inline SVG drawn from the designer's original body (cale-design `mascot/`, viewBox `0 0 100 90.17`, faces `translate(0 -10.2)`); see cale-design ADR 0002 before changing it. Invite links `heycale.com/i/CODE` go through `404.html` to `/i/?c=CODE`.
- App screens in `site/assets/shots/` are light/dark pairs (600px webp) from cale-design `screens/ios`; the hero chat is HTML (`#demo` + `assets/site.js`).
- Fonts: Apple devices use the system font like the iOS app; others get Pretendard subset to the site's characters. After changing page text run `python3 tools/subset-fonts.py <cale-design>/fonts/pretendard`.
- Error tracking: `site/assets/errors.js` loads PostHog for errors only. `before_send` lets out an allowlist (error, known page path, browser) and drops everything else; addresses lose their query and hash, and invite codes (`/i/CODE`, `?c=CODE`), emails and long numbers are blanked in messages. To send a new field, add it there, to `tools/test-errors.mjs`, and to privacy policy §6 if it says something new. Optional GA4 marketing analytics is a separate explicit opt-in, described below.
- Search Console: property `https://heycale.com/` (boss@sablers.com). `site/google490866862e1ee12d.html` proves ownership; Google re-checks it, so keep it.
- OG images: edit `tools/og/*.html`, then `node tools/og/render.js` (Playwright).

## App links (invite links)

- `site/.well-known/apple-app-site-association`: iOS Universal Links for `/i/*` (app ID `4H4Z446LHS.com.sablers.caly`, entitlement `applinks:heycale.com`).
- `site/.well-known/assetlinks.json`: Android App Links for `com.sablers.cale` (Play app signing keys: the Android ≤16 key plus the Android 17+ classic and quantum-safe keys, all three from Play Console › App integrity; and the upload key for builds installed outside Play).
- The Pages workflow uploads hidden files (`include-hidden-files: true`), so `.well-known/` is served. Both files must answer 200 with no redirect.
- The invite page never calls `cale://` in Safari (that is what showed "주소가 유효하지 않기 때문에…" without the app). Android uses `intent://…;S.browser_fallback_url=<Play>`; iOS in-app browsers (카카오톡 etc.) get a `cale://` button; iOS Safari relies on Universal Links and the Smart App Banner (`apple-itunes-app` with `app-argument` = the invite link).
- Deferred link: the store button copies the code as text and the invite link as a URL (iOS app reads it once on first launch); the Play link carries `referrer=cale_code=…` (Install Referrer API).


## Optional website analytics

- GA4 is restricted to exact public home /. The local checkbox starts off every page visit; there is no Google tag or network request before opting in. Query/fragment URLs, app routes and invitation/child/video/authentication pages remain excluded. Unchecking disables the tag and reloads; no account ID, ads, enhanced conversions or referring page is included. Existing error-only instrumentation is unchanged.
- The verified Cale public Web stream (`heycale.com`, property 570817119, stream 16636061656, Measurement ID `G-DCR90E3Q79`) is pinned in `site/assets/marketing-analytics.js`; Enhanced Measurement is off, and Google signals and user-provided data are off. Advertising consent and personalization are denied by the Web loader. Do not change existing native stream settings; do not connect this Web tag to advertising destinations. No other analytics vendors are introduced. Test with a synthetic tag ID and networkless fixture, not live tracking events. See [Google consent](https://developers.google.com/tag-platform/security/guides/consent), [privacy](https://developers.google.com/tag-platform/security/guides/privacy), [manual pageviews](https://developers.google.com/analytics/devguides/collection/ga4/views).
