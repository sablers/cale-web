// Renders og.html / og-invite.html to site/assets/*.png (1200x630). Run: node tools/og/render.js
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  for (const n of ['og', 'og-invite']) {
    await p.goto('file://' + path.join(__dirname, n + '.html'));
    await p.waitForTimeout(400);
    await p.screenshot({ path: path.join(__dirname, '../../site/assets', n + '.png') });
  }
  await b.close();
})();
