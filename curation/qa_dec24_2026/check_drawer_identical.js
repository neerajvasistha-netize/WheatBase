const {chromium}=require('/opt/npm-tools/node_modules/playwright');
const crypto=require('crypto');
const run=async(port)=>{
  const b=await chromium.launch({args:['--js-flags=--max-old-space-size=6144','--disable-gpu']});
  const p=await b.newPage({viewport:{width:1440,height:900}});
  await p.route(/fonts\.(googleapis|gstatic)\.com/,r=>r.abort());
  await p.goto('http://127.0.0.1:'+port+'/index.html',{waitUntil:'load',timeout:300000});
  await p.waitForFunction(()=>typeof st!=="undefined"&&Object.keys(st.reports||{}).length>150000,null,{timeout:300000});
  await p.waitForFunction(()=>window.__FAST&&__FAST.detDone,null,{timeout:300000});
  await p.evaluate(()=>{const x=document.getElementById('cnPop');if(x)x.hidden=true;});await p.waitForTimeout(1500);
  const r=await p.evaluate(async()=>{const k=Object.keys(st.reports);const res={};const times=[];
    for(const asm of [st.asm,'Jagger']){st.asm=asm;const hs=[];
      for(let i=0;i<60;i++){const id=k[Math.floor((i+0.21)*k.length/60)];const t=performance.now();renderDrawer(id);times.push(performance.now()-t);hs.push(id+':'+document.getElementById('drawer').innerText.replace(/\s+/g,' ').length+':'+document.getElementById('drawer').innerHTML.length);}
      res[asm]=hs.join('|');}
    times.sort((a,b)=>a-b);return {res,med:Math.round(times[times.length>>1]),max:Math.round(times[times.length-1])};});
  await b.close();
  return {med:r.med,max:r.max,hash:Object.fromEntries(Object.entries(r.res).map(([a,v])=>[a,crypto.createHash('sha1').update(v).digest('hex').slice(0,10)]))};
};
(async()=>{console.log('HEAD',JSON.stringify(await run(8782)));console.log('NEW ',JSON.stringify(await run(8781)));})();
