#!/usr/bin/env node
// Render test stills from a film page and tile them into contact sheets.
//   node scripts/stills.js film.html 4.5 13 25 40 ...
// Writes still-<t>.jpg and sheet<n>.html (six stills per sheet) next to the film.
const { chromium } = require('playwright'); const path = require('path'), fs = require('fs');
(async () => {
  const [film, ...ts] = process.argv.slice(2);
  if (!film || !ts.length) { console.error('usage: stills.js film.html t1 t2 ...'); process.exit(1); }
  const dir = path.dirname(path.resolve(film));
  const b = await chromium.launch();
  const p = await b.newPage();
  p.on('pageerror', e => console.log('PAGE ERROR', e.message));
  await p.goto('file://' + path.resolve(film));
  const { w, h } = await p.evaluate(() => ({ w: window.W || 1080, h: window.H || 1080 }));
  await p.setViewportSize({ width: w, height: h });
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(800);
  const names = [];
  for (const t of ts.map(Number)) {
    await p.evaluate(t => window.setT(t), t);
    const n = `still-${String(t).replace('.', '_')}.jpg`;
    await p.screenshot({ path: path.join(dir, n), type: 'jpeg', quality: 80 }); names.push([t, n]);
  }
  for (let k = 0; k < names.length; k += 6) {
    const cells = names.slice(k, k + 6).map(([t, n]) => `<figure><img src="${n}"><figcaption>${t}s</figcaption></figure>`).join('');
    const html = `<style>body{margin:0;display:grid;grid-template-columns:repeat(3,1fr);gap:4px;font:14px monospace}img{width:100%;display:block}figure{margin:0}</style>${cells}`;
    const f = path.join(dir, `sheet${k / 6}.html`); fs.writeFileSync(f, html);
    const s = await b.newPage({ viewport: { width: 1620, height: 1140 } });
    await s.goto('file://' + f); await s.screenshot({ path: f.replace('.html', '.jpg'), type: 'jpeg', quality: 82 }); await s.close();
  }
  console.log('sheets written:', Math.ceil(names.length / 6));
  await b.close();
})();
