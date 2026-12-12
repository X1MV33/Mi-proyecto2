const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:600,height:1060},deviceScaleFactor:+(process.argv[2]||1)});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>m.type()==='error'&&errs.push(m.text()));
await p.goto('file://'+__dirname+'/index.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
await p.locator('#stage').screenshot({path:process.argv[3]||'/tmp/claude-0/s/897748611484/scratchpad/bloom_prev.png'});
if(process.argv[4]){await p.click('#fPink .lab');await p.waitForTimeout(600);await p.locator('#stage').screenshot({path:process.argv[4]});}
console.log(errs.join('\n')||'sin errores');await b.close();})();
