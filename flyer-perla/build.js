// Genera Perla_Flyer.html (un solo archivo, fuentes incluidas) y Perla_Flyer.png (1080x1350)
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
let html = fs.readFileSync(path.join(__dirname, 'src.html'), 'utf8');
html = html.replace(/url\(fonts\/([^)]+)\)/g, (_, f) =>
  `url(data:font/woff2;base64,${fs.readFileSync(path.join(__dirname, 'fonts', f)).toString('base64')}) format("woff2")`);
html = html.replace(/src="(letras\/[^"]+\.png)"/g, (_, f) =>
  `src="data:image/png;base64,${fs.readFileSync(path.join(__dirname, f)).toString('base64')}"`);
const out = path.join(__dirname, 'Perla_Flyer.html');
fs.writeFileSync(out, html);
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  await p.goto('file://' + out);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(200);
  // revisa que ningún texto se salga del marco
  const bad = await p.evaluate(() => {
    const F = document.getElementById('flyer').getBoundingClientRect(), res = [];
    document.querySelectorAll('#flyer *').forEach(el => {
      if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) return;
      const rg = document.createRange(); rg.selectNodeContents(el); const r = rg.getBoundingClientRect();
      if (r.left < F.left + 20 || r.right > F.right - 20 || r.top < F.top + 20 || r.bottom > F.bottom - 20) res.push(el.textContent.trim().slice(0, 40));
      if (el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflow !== 'visible') res.push('desborda: ' + el.textContent.trim().slice(0, 40));
    });
    return res;
  });
  console.log('fuera de margen:', bad.length ? bad : 'ninguno');
  await (await p.$('#flyer')).screenshot({ path: path.join(__dirname, 'Perla_Flyer.png') });
  await b.close();
})();
