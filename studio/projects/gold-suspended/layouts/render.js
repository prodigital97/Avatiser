// Renders every page in manifest.json to ../renders/package/final/<group-slug>/<name>.png (or only the names given).
//   node studio/projects/gold-suspended/layouts/render.js [name ...]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const here = __dirname, out = path.join(here, '..', 'renders', 'package', 'final');
const slug = s => s.split(/[:(]/)[0].trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/-+$/, '');
(async () => {
  const only = process.argv.slice(2);
  const man = JSON.parse(fs.readFileSync(path.join(here, 'manifest.json'))).filter(p => !only.length || only.includes(p.name));
  const browser = await chromium.launch();
  for (const p of man) {
    const ctx = await browser.newContext({ viewport: { width: p.w, height: p.h }, deviceScaleFactor: p.scale });
    const page = await ctx.newPage();
    await page.goto('file://' + path.join(here, 'html', p.name + '.html'), { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    const bad = await page.evaluate(() => [...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src));
    const dir = path.join(out, slug(p.group)); fs.mkdirSync(dir, { recursive: true });
    await page.screenshot({ path: path.join(dir, p.name + '.png') });
    console.log(p.name, p.w * p.scale + 'x' + p.h * p.scale, bad.length ? 'MISSING ' + bad.join(' ') : '');
    await ctx.close();
  }
  await browser.close();
})();
