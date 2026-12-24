const {chromium}=require('/opt/npm-tools/node_modules/playwright');
(async()=>{
 const b=await chromium.launch({args:['--js-flags=--max-old-space-size=6144']});
 const p=await b.newPage({viewport:{width:1440,height:900}});
 const ev=[];p.on('pageerror',e=>ev.push('PAGEERR '+String(e).slice(0,200)));
 await p.route(/fonts\.(googleapis|gstatic)\.com/,r=>r.abort());
 await p.goto('http://127.0.0.1:8781/index.html',{waitUntil:'load',timeout:300000});
 await p.waitForFunction(()=>typeof st!=="undefined"&&Object.keys(st.reports||{}).length>150000,null,{timeout:300000});
 const r=await p.evaluate(()=>{
  function old(c,p,w){const out=[];for(const r of Object.values(st.reports)){const x=co(r,MAIN);if(!x||x.chr!==c)continue;
    let lo=x.start!=null&&x.start!==""?+x.start:(x.peak!=null&&x.peak!==""?+x.peak:null),hi=x.end!=null&&x.end!==""?+x.end:lo;if(lo==null)continue;if(hi<lo)[lo,hi]=[hi,lo];
    if(p>=lo-w&&p<=hi+w)out.push(r);}return out;}
  const chrs=CHRS;let bad=0,tot=0,nz=0;let seed=12345;const rnd=()=>(seed=(seed*1103515245+12345)&0x7fffffff)/0x7fffffff;
  const t0=performance.now();let told=0,tnew=0;
  for(let k=0;k<150;k++){const c=chrs[Math.floor(rnd()*chrs.length)];const pos=rnd()*ALEN['RefSeq v2.1'][c];const w=[0,0.5,1,5][k%4];
    let a=performance.now();const A=old(c,pos,w);told+=performance.now()-a;a=performance.now();const B=lociNear(c,pos,w);tnew+=performance.now()-a;
    tot++;if(A.length)nz++;if(A.length!==B.length||A.some((x,i)=>x!==B[i]))bad++;}
  // also exact boundaries
  const rs=Object.values(st.reports).filter(r=>co(r,MAIN)&&co(r,MAIN).start!=null&&co(r,MAIN).start!=='').slice(0,300);
  for(const r of rs){const x=co(r,MAIN);for(const q of [+x.start,+x.start-1,+x.end,+x.end+1,+x.end+0.5]){const A=old(x.chr,q,0.5),B=lociNear(x.chr,q,0.5);tot++;if(A.length!==B.length||A.some((y,i)=>y!==B[i]))bad++;}}
  return {tot,nz,bad,told:Math.round(told),tnew:Math.round(tnew)};});
 console.log(JSON.stringify(r));
 // timing of the tool that froze
 await p.evaluate(()=>{const x=document.getElementById('cnPop');if(x)x.hidden=true;location.hash='#genomic';});await p.waitForTimeout(800);await p.evaluate(()=>tTab('genes'));await p.waitForTimeout(600);
 const t=await p.evaluate(async()=>{const o={};document.getElementById('tsEx').click();let a=performance.now();document.getElementById('tsGo').click();await new Promise(r=>setTimeout(r,0));o.search=Math.round(performance.now()-a);
   o.rows=document.querySelectorAll('#tsOut table tr').length;a=performance.now();document.getElementById('tgGo').click();o.region=Math.round(performance.now()-a);return o;});
 console.log(JSON.stringify(t),ev);await b.close();
})();
