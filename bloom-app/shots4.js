const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:600,height:1060},deviceScaleFactor:+(process.argv[2]||1)});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>m.type()==='error'&&errs.push(m.text()));
const out=process.argv[3]||'/tmp/claude-0/s/897748611484/scratchpad/bloom_';
for(const [v,n] of [['vBeans','beans'],['vBrew','brew'],['vNotes','notes'],['vMe','me']]){
  await p.goto('file://'+__dirname+'/index.html?v='+v);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
  await p.locator('#stage').screenshot({path:out+n+'.png'});}
console.log(errs.join('\n')||'sin errores');await b.close();})();
