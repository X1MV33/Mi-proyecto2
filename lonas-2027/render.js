// Renderiza cada propuesta (src/pN.html) a PNG.  Uso: node render.js [p1 p2 ...] [--scale 2]
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const args = process.argv.slice(2);
  const si = args.indexOf('--scale');
  const scale = si >= 0 ? Number(args.splice(si, 2)[1]) : 2;
  const out = path.join(__dirname, 'propuestas');
  fs.mkdirSync(out, { recursive: true });
  const names = args.length ? args : fs.readdirSync(path.join(__dirname, 'src')).filter(f => /^[pf]\d+\.html$/.test(f)).map(f => f.replace('.html', ''));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 2100, height: 1400 }, deviceScaleFactor: scale });
  for (const n of names) {
    await page.goto('file://' + path.join(__dirname, 'src', n + '.html'));
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(150);
    const el = await page.$('#lona');
    const dir = n.startsWith('f') ? path.join(__dirname, 'flyers') : out;
    fs.mkdirSync(dir, { recursive: true });
    const file = path.join(dir, `${n}.png`);
    await el.screenshot({ path: file });
    console.log('ok', file);
  }
  await browser.close();
})();
