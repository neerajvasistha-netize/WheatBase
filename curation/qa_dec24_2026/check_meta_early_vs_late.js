const {chromium}=require('/opt/npm-tools/node_modules/playwright');
const crypto=require('crypto');
const run=async(port,early)=>{
  const b=await chromium.launch({args:['--js-flags=--max-old-space-size=6144','--disable-gpu']});
  const p=await b.newPage({viewport:{width:1440,height:900}});
  await p.route(/fonts\.(googleapis|gstatic)\.com/,r=>r.abort());
  await p.goto('http://127.0.0.1:'+port+'/index.html',{waitUntil:'load',timeout:300000});
  await p.waitForFunction(()=>typeof st!=="undefined"&&Object.keys(st.reports||{}).length>150000,null,{timeout:300000});
  await p.evaluate(()=>{const x=document.getElementById('cnPop');if(x)x.hidden=true;});
  const detAtOpen=await p.evaluate(()=>!!(window.__FAST&&__FAST.detDone));
  if(!early)await p.waitForFunction(()=>window.__FAST&&__FAST.detDone,null,{timeout:300000});
  await p.evaluate(()=>{location.hash='#genetic';tTab('pmq');});
  await p.waitForFunction(()=>window.__FAST&&__FAST.detDone,null,{timeout:300000});
  // wait for the Meta runs to settle
  let ok=false;for(let i=0;i<240;i++){await p.waitForTimeout(1000);const s=await p.evaluate(()=>({busy:META.busy,pend:META.pending,dv:META.dv,DV:typeof DATAV!=='undefined'?DATAV:null,have:!!(PMQ&&PMQ.res&&PMQ.res.length)}));if(!s.busy&&!s.pend&&s.have&&(s.DV===null||s.dv===s.DV)){ok=true;break;}}
  const h=await p.evaluate(()=>{const r=PMQ.res.map(m=>[m.id,m.mu.toPrecision(12),m.lo.toPrecision(12),m.hi.toPrecision(12),m.nRec,m.studies].join(',')).join(';');return {n:PMQ.res.length,len:r.length,str:r};});
  await b.close();
  return {detAtOpen,settled:ok,n:h.n,hash:crypto.createHash('sha1').update(h.str).digest('hex').slice(0,12)};
};
(async()=>{
  console.log('HEAD  late',JSON.stringify(await run(8782,false)));
  console.log('HEAD  early',JSON.stringify(await run(8782,true)));
  console.log('NEW   late',JSON.stringify(await run(8781,false)));
  console.log('NEW   early',JSON.stringify(await run(8781,true)));
})();
