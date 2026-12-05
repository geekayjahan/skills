#!/usr/bin/env node
// Render a thumbnail page to a JPEG, plus a 360 px preview to judge it at feed size.
//   node scripts/thumb.js thumb.html thumbnail.jpg [width=1080] [height=1080]
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [page, out = 'thumbnail.jpg', w = 1080, h = 1080] = process.argv.slice(2);
  if (!page) { console.error('usage: thumb.js thumb.html thumbnail.jpg [width] [height]'); process.exit(1); }
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +w, height: +h } });
  await p.goto('file://' + path.resolve(page)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  const overflow = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth || document.documentElement.scrollHeight > innerHeight);
  await p.screenshot({ path: out, type: 'jpeg', quality: 92 });
  const small = out.replace(/(\.\w+)$/, '-360$1'), k = 360 / +w;
  const data = require('fs').readFileSync(out).toString('base64');
  const s = await b.newPage({ viewport: { width: 360, height: Math.round(+h * k) } });
  await s.setContent(`<body style="margin:0"><img src="data:image/jpeg;base64,${data}" style="width:360px;display:block">`);
  await s.waitForFunction(() => document.images[0].complete && document.images[0].naturalWidth > 0);
  await s.screenshot({ path: small, type: 'jpeg', quality: 90 });
  await b.close();
  console.log(`${out} and ${small} written${overflow ? ' (WARNING: the text overflows the frame, shorten it or reduce the size)' : ''}`);
})();
