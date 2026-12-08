// Renderiza el reel cuadro por cuadro y lo une con ffmpeg.  Uso: node reel/make_reel.js [--preview t1,t2,...]
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const { execFileSync } = require('child_process');
(async () => {
  const FPS = 30, args = process.argv.slice(2);
  const tmp = process.env.FRAMES_DIR || path.join(__dirname, 'frames'); fs.mkdirSync(tmp, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, 'reel.html'));
  await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode())); });
  const el = await p.$('#reel');
  if (args[0] === '--preview') {
    for (const t of args[1].split(',').map(Number)) { await p.evaluate(t => render(t), t); await el.screenshot({ path: path.join(tmp, `prev_${t}.jpg`), type: 'jpeg', quality: 80 }); }
    await b.close(); return;
  }
  const dur = await p.evaluate(() => window.DURATION), N = Math.round(dur * FPS);
  for (let f = 0; f < N; f++) {
    await p.evaluate(t => render(t), f / FPS);
    await el.screenshot({ path: path.join(tmp, `f${String(f).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 92 });
  }
  await b.close();
  const out = path.join(__dirname, '..', 'Perla_Reel.mp4');
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-framerate', String(FPS), '-i', path.join(tmp, 'f%04d.jpg'),
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'slow', '-movflags', '+faststart', out]);
  console.log('ok', out, N, 'cuadros');
})();
