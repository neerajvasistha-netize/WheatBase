const {chromium}=require('/opt/npm-tools/node_modules/playwright');
const crypto=require('crypto');
(async()=>{
 const out={};
 for(const port of [8782,8782,8781]){
  const b=await chromium.launch({args:['--js-flags=--max-old-space-size=6144','--disable-gpu']});
  const p=await b.newPage({viewport:{width:1440,height:900}});
  await p.route(/fonts\.(googleapis|gstatic)\.com/,r=>r.abort());
  await p.goto('http://127.0.0.1:'+port+'/index.html',{waitUntil:'load',timeout:300000});
  await p.waitForFunction(()=>typeof st!=="undefined"&&Object.keys(st.reports||{}).length>150000,null,{timeout:300000});
  await p.evaluate(()=>{const x=document.getElementById('cnPop');if(x)x.hidden=true;});await p.waitForFunction(()=>window.__FAST&&__FAST.detDone,null,{timeout:300000});await p.waitForTimeout(1500);
  const r=await p.evaluate(async()=>{
    // run emFit directly on the real inputs for a few chromosomes and hash the full result
    const o={cls:new Set(["QTL","MTA","QTN","GWAS"]),dis:null,basis:new Set(["reported","marker"]),maxLen:60,wQTL:2.5,wSNP:1,kmax:150,crit:"BIC",minN:2,minS:1};
    const res={};let ms=0;
    try{
      const cls=[...document.querySelectorAll(".pmqCls:checked")].map(e=>e.value),dis=[...document.querySelectorAll(".pmqDis:checked")].map(e=>e.value),bas=[...document.querySelectorAll(".pmqBas:checked")].map(e=>e.value);
      const oo={cls:new Set(cls),dis:new Set(dis),basis:new Set(bas),maxLen:+document.getElementById('pmqMaxLen').value||60,wQTL:+document.getElementById('pmqWq').value||2.5,wSNP:+document.getElementById('pmqWs').value||1,kmax:150,crit:document.getElementById('pmqCrit').value,minN:2,minS:1};
      const IN=collapseStudy(pmqInputs(oo));
      const chrs=['1A','2B','3D','6A','7B','4D'];
      for(const c of chrs){const P=IN.filter(p=>p.c===c);const t=performance.now();const cl=pmqChr(P,oo);ms+=performance.now()-t;res[c]={n:P.length,k:cl.length,sig:cl.map(m=>[m.mu,m.ci,m.members.length,m.tau2,m.Q].map(v=>Number(v).toPrecision(17)).join(',')).join(';')};}
    }catch(e){return {err:String(e)};}
    return {ms:Math.round(ms),res};});
  (out[port]?out[port+'b']=r:out[port]=r);await b.close();
 }
 const h=o=>crypto.createHash('sha1').update(JSON.stringify(o.res)).digest('hex');
 console.log('baseline(HEAD) ms',out[8782].ms,'new ms',out[8781].ms);
 console.log('chromosomes',Object.entries(out[8781].res||{}).map(([c,v])=>c+':n='+v.n+',k='+v.k).join(' '));
 for(const c of Object.keys(out[8781].res)){const a=out[8782].res[c],b2=out['8782b'].res[c],n=out[8781].res[c];console.log(c,'base==base2',a.sig===b2.sig,'base==new',a.sig===n.sig,a.k,n.k);if(a.sig!==n.sig){const A=a.sig.split(';'),N=n.sig.split(';');let j=0;while(A[j]===N[j])j++;console.log('  first diff at meta-QTL',j,'\n  ',A[j],'\n  ',N[j]);}}
console.log('hash baseline',h(out[8782]),'hash new',h(out[8781]),h(out[8782])===h(out[8781])?'IDENTICAL':'DIFFERENT');
 if(out[8781].err||out[8782].err)console.log(out[8781].err,out[8782].err);
})();
