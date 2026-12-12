// Genera bloom_app.html (un solo archivo con fuentes incrustadas), las capturas de cada pantalla y la presentación
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const D=__dirname;
let html=fs.readFileSync(path.join(D,'index.html'),'utf8');
html=html.replace(/url\(fonts\/([^)]+)\)/g,(_,f)=>`url(data:font/woff2;base64,${fs.readFileSync(path.join(D,'fonts',f)).toString('base64')})`);
fs.writeFileSync(path.join(D,'bloom_app.html'),html);
execFileSync('node',[path.join(D,'shots4.js'),'2',path.join(D,'bloom_')],{stdio:'inherit'});
execFileSync('node',[path.join(D,'shot.js'),'2',path.join(D,'.tmp.png'),path.join(D,'bloom_nyeri.png')],{stdio:'inherit'});
fs.unlinkSync(path.join(D,'.tmp.png'));
execFileSync('python3',['-I',path.join(D,'presentacion.py'),D],{stdio:'inherit'});
