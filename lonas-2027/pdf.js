// Genera la presentación para el cliente: node pdf.js
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + path.join(__dirname, 'src', 'presentacion.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  await p.pdf({ path: path.join(__dirname, 'Propuestas_Lonas_El_Primate_2027.pdf'), width: '1600px', height: '1000px', printBackground: true });
  await b.close(); console.log('ok');
})();
