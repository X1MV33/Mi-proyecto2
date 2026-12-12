// Arma las hojas de "Procedimiento Penal 2" midiendo el texto real en la app
// y deja penal2/pages.json listo para guardar en la base de datos.
// Uso: node build.js [carpeta-de-capturas]
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'..');const SPEC=require('./spec.js');
const SHOTS=process.argv[2]||null;
const DIMS=Object.fromEntries(JSON.parse(fs.readFileSync(path.join(ROOT,'stk/index.json'))).map(x=>[x.f,[x.w,x.h]]));
(async()=>{
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:900,height:1300}});
 const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.route('http://app.test/**',r=>{const u=new URL(r.request().url());const f=path.join(ROOT,decodeURIComponent(u.pathname));
  if(fs.existsSync(f)&&fs.statSync(f).isFile())r.fulfill({body:fs.readFileSync(f),contentType:f.endsWith('.html')?'text/html':f.endsWith('.json')?'application/json':'image/webp'});else r.fulfill({status:404,body:''})});
 await p.goto('http://app.test/index.html');await p.waitForTimeout(1500);
 await p.evaluate(async()=>{for(const f of ['Alfa Slab One','Bree Serif','Patrick Hand','Caveat']){await document.fonts.load(`20px '${f}'`);await document.fonts.load(`bold 20px '${f}'`)}await document.fonts.ready});
 const pages=await p.evaluate(({SPEC,DIMS})=>{
  const pageEl=document.getElementById('page');const NAVY='#1f2a4d',PINK='#e0457b';
  const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const spans=t=>t.split('\n').map(l=>`<span>${esc(l)||'&#8203;'}</span>`).join('\n');
  const meas=(cls,html,w)=>{const d=document.createElement('div');d.className='it '+cls;d.style.cssText=`left:0;top:0;${w?'width:'+w+'px;':''}visibility:hidden`;d.innerHTML=html;pageEl.appendChild(d);const r={w:d.offsetWidth,h:d.offsetHeight};d.remove();return r};
  const txs=(f,s,extra='')=>`font-family:'${f}',cursive;font-size:${s}px;color:${NAVY};${extra}`;
  const out=[];const base=Date.now();
  SPEC.forEach((pg,pi)=>{let res;for(const SZ of [24,23,22,21,20,19]){res=lay(pg,pi,SZ);if(res.end<=1050)break}out.push(res.page)});
  function lay(pg,pi,SZ){
   let n=0;const id=()=>`pp2${String(pi+1).padStart(2,'0')}x${(n++).toString(36)}`;
   const back=[],mid=[],top=[];
   // encabezado
   top.push({id:id(),t:'text',x:44,y:30,w:300,r:-1,z:0,text:'PROCEDIMIENTO PENAL 2 · '+pg.n,font:'Bree Serif',size:20,color:PINK,mark:'',bold:true,align:'left'});
   let ts=40;let tw;for(;ts>26;ts-=2){tw=meas('',`<div class="tx tag" style="${txs('Alfa Slab One',ts)}">${esc(pg.t.toUpperCase())}</div>`).w;if(tw<=600)break}
   top.push({id:id(),t:'text',tag:true,x:40,y:62,w:tw+6,r:-1.5,z:0,text:pg.t.toUpperCase(),font:'Alfa Slab One',size:ts,color:NAVY,mark:'',bold:false,align:'center'});
   top.push({id:id(),t:'text',x:52,y:132,w:560,r:0,z:0,text:pg.sub,font:'Caveat',size:28,color:NAVY,mark:'#ffc6d3',bold:false,align:'left'});
   const COL={L:[44,354],R:[422,354],F:[44,732]};let yL=206,yR=206;const GAP=44;
   for(const bl of pg.b){
    const [c,kind]=bl;const [x,w]=COL[c];let y=c==='L'?yL:c==='R'?yR:Math.max(yL,yR);let h;
    if(kind==='card'){
     const [,,tag,body,bg,flag]=bl;
     h=meas('',`<div class="bx cream" style="height:auto;background-color:${bg}"><div class="tx" style="${txs('Patrick Hand',SZ)}">${spans(body)}</div></div>`,w).h+8;
     back.push({id:id(),t:'box',x,y,w,h,r:0,z:0,label:'',bg,st:'cream',ln:false,text:body,font:'Patrick Hand',size:SZ,color:NAVY,mark:'',bold:false,align:'left'});
     let tz=18;let tg;for(;tz>13;tz--){tg=meas('',`<div class="tx tag" style="${txs('Bree Serif',tz,'font-weight:700')}">${esc(tag)}</div>`).w;if(tg<=w-30)break}
     mid.push({id:id(),t:'text',tag:true,x:Math.round(x+w/2-tg/2),y:y-30,w:tg+4,r:((x*7+y)%5)-2,z:0,text:tag,font:'Bree Serif',size:tz,color:NAVY,mark:'',bold:true,align:'center'});
     if(flag==='exam')top.push({id:id(),t:'sticker',k:'exam',x:x+w-130,y:y-70,w:140,h:140,r:8,z:0});
    }else if(kind==='note'){
     const [,,text,bg,r]=bl;const nw=c==='F'?Math.min(w,640):w;const nx=c==='F'?x+(w-nw)/2:x;
     h=meas('note',`<div class="tx" style="${txs('Caveat',SZ+8,'background:'+bg)}">${spans(text)}</div>`,nw).h;
     mid.push({id:id(),t:'note',x:Math.round(nx),y:y-8,w:nw,r,z:0,text,font:'Caveat',size:SZ+8,color:NAVY,bg,mark:'',bold:false,align:'left'});
     top.push({id:id(),t:'tape',p:(pi+n)%6,x:Math.round(nx+nw/2-55),y:y-24,w:110,h:28,r:-4+((pi+n)%3)*4,z:0});
     h-=12;
    }
    y+=h+GAP;
    if(c==='L')yL=y;else if(c==='R')yR=y;else{yL=yR=y}
   }
   const end=Math.max(yL,yR)-GAP;
   for(const d of pg.deco){
    if(d[0]==='pic'){const [, f,x,y,w,r]=d;const s=DIMS[f];if(!s)continue;top.push({id:id(),t:'pic',f,x,y,w,h:Math.round(w*s[1]/s[0]),r,z:0})}
    else{const [,k,x,y,w,r]=d;top.push({id:id(),t:'sticker',k,x,y,w,h:w,r,z:0})}
   }
   const items=[...back,...mid,...top];items.forEach((it,i)=>it.z=i+1);
   return {end,page:{id:'penal2p'+String(pi+1).padStart(2,'0'),title:'Penal 2 · '+pg.n+'. '+pg.t,paper:pg.paper,pc:pg.pc,order:base+(100-pi),updated:base,items,_end:end}};
  }
  return out;
 },{SPEC,DIMS});
 for(const pg of pages){console.log(pg.title,'termina en y=',Math.round(pg._end),pg._end>1130?'  <<< SE PASA':'');delete pg._end}
 fs.writeFileSync(path.join(__dirname,'pages.json'),JSON.stringify(pages));
 if(SHOTS){
  await p.evaluate(ps=>{localStorage.setItem('apuntes.v1',JSON.stringify(ps));localStorage.removeItem('apuntes.cur')},pages);
  for(const pg of pages){
   await p.evaluate(id=>localStorage.setItem('apuntes.cur',id),pg.id);await p.reload();await p.waitForTimeout(1200);
   await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
   await p.locator('#page').screenshot({path:path.join(SHOTS,pg.id+'.png')});
  }
 }
 console.log('errores:',errs);await b.close();
})();
