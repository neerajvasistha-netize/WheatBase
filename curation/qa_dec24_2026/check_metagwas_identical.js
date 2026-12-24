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
  await p.evaluate(()=>{location.hash='#genetic';tTab('pmg');});
  for(let i=0;i<120;i++){await p.waitForTimeout(1000);const s=await p.evaluate(()=>!META.busy&&PMG&&PMG.sig&&PMG.sig.length>0&&!!META.rep);if(s)break;}
  await p.waitForTimeout(1500);
  const t=await p.evaluate(()=>{const t0=performance.now();runPMG();const dt=Math.round(performance.now()-t0);return {dt,n:PMG.sig.length,str:PMG.sig.map(s=>[s.id,s.c,s.lead,s.k,s.kp,s.n,s.nAll,s.lp==null?'':s.lp.toPrecision(12),s.lo,s.hi].join(',')).join(';')};});
  await b.close();return {dt:t.dt,n:t.n,hash:crypto.createHash('sha1').update(t.str).digest('hex').slice(0,12)};
};
(async()=>{console.log('HEAD',JSON.stringify(await run(8782)));console.log('NEW ',JSON.stringify(await run(8781)));})();
