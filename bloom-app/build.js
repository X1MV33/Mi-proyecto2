// Genera bloom_app.html (un solo archivo, con las fuentes incrustadas) y las capturas PNG
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
let html=fs.readFileSync(path.join(__dirname,'index.html'),'utf8');
html=html.replace(/url\(fonts\/([^)]+)\)/g,(_,f)=>`url(data:font/woff2;base64,${fs.readFileSync(path.join(__dirname,'fonts',f)).toString('base64')})`);
fs.writeFileSync(path.join(__dirname,'bloom_app.html'),html);
execFileSync('node',[path.join(__dirname,'shot.js'),'2',path.join(__dirname,'bloom_guji.png'),path.join(__dirname,'bloom_nyeri.png')],{stdio:'inherit'});
