const {chromium} = require('playwright'); const fs = require('fs'); const {execSync} = require('child_process'); const path = require('path');
const dir = process.argv[2]; const only = process.argv[3]; const FPS = 30;
(async () => {
  const vids = JSON.parse(fs.readFileSync(path.join(dir, 'videos.json')));
  const b = await chromium.launch();
  for (const v of vids) {
    if (only && v.name !== only) continue;
    const p = await b.newPage({viewport: {width: 1080, height: 1920}});
    await p.goto('file://' + path.join(dir, 'plantilla.html'));
    await p.evaluate(c => setup(c), v); await p.evaluate(() => document.fonts.ready);
    const fr = `/tmp/claude-0/s/302860556611/scratchpad/frames_${v.name}`; fs.rmSync(fr, {recursive: true, force: true}); fs.mkdirSync(fr, {recursive: true});
    const n = v.dur * FPS;
    for (let i = 0; i < n; i++) { await p.evaluate(t => render(t), i / FPS); await p.screenshot({path: `${fr}/${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92}); }
    execSync(`ffmpeg -y -loglevel error -framerate ${FPS} -i ${fr}/%04d.jpg ${v.audio ? '-i ' + path.join(dir, v.audio) + ' -af apad' : '-f lavfi -i anullsrc=r=44100:cl=stereo'} -shortest -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -movflags +faststart ${path.join(dir, v.name + '.mp4')}`);
    execSync(`cp ${fr}/${String(Math.floor(n * 0.8)).padStart(4, '0')}.jpg /tmp/claude-0/s/302860556611/scratchpad/${v.name}.jpg`);
    fs.rmSync(fr, {recursive: true, force: true}); await p.close(); console.log('ok', v.name);
  }
  await b.close();
})();
