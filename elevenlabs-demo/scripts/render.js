#!/usr/bin/env node
// Render a film page frame by frame and encode it.
//   node scripts/render.js film.html out.mp4 [fps=30] [workers=4]
// The page must define window.setT(seconds) and window.END (length in seconds).
const { chromium } = require('playwright'); const path = require('path'), fs = require('fs'), { execFileSync } = require('child_process');
(async () => {
  const [film, out = 'film.mp4', fps = 30, workers = 4] = process.argv.slice(2);
  if (!film) { console.error('usage: render.js film.html out.mp4 [fps] [workers]'); process.exit(1); }
  const dir = path.dirname(path.resolve(film)), frames = path.join(dir, 'frames');
  fs.rmSync(frames, { recursive: true, force: true }); fs.mkdirSync(frames);
  const b = await chromium.launch();
  const pages = await Promise.all([...Array(+workers)].map(async () => {
    const p = await b.newPage();
    await p.goto('file://' + path.resolve(film));
    const { w, h } = await p.evaluate(() => ({ w: window.W || 1080, h: window.H || 1080 }));
    await p.setViewportSize({ width: w, height: h });
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(1000);
    await p.evaluate(() => Promise.all([...document.images].map(i => i.decode().catch(() => {}))));
    return p;
  }));
  const total = Math.round((await pages[0].evaluate(() => window.END)) * fps);
  await Promise.all(pages.map(async (p, k) => {
    for (let i = k; i < total; i += +workers) {
      await p.evaluate(t => window.setT(t), i / fps);
      await p.screenshot({ path: path.join(frames, `f${String(i).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 94 });
    }
  }));
  await b.close();
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', path.join(frames, 'f%05d.jpg'),
    '-f', 'lavfi', '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100', '-shortest',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
    '-c:a', 'aac', '-b:a', '96k', out], { stdio: 'inherit' });
  fs.rmSync(frames, { recursive: true, force: true });
  console.log(`rendered ${total} frames to ${out}`);
})();
