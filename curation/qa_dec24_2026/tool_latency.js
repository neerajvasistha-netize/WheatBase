const {chromium}=require('/opt/npm-tools/node_modules/playwright');
(async()=>{
 const b=await chromium.launch({args:['--js-flags=--max-old-space-size=6144']});
 const p=await b.newPage({viewport:{width:1440,height:900}});
 const ev=[];p.on('pageerror',e=>ev.push('PAGEERR '+String(e).slice(0,200)));
 p.on('console',m=>{if(m.type()==='error'&&!/fonts|ERR_FAILED/.test(m.text()))ev.push('CONSOLE '+m.text().slice(0,200));});
 await p.route(/fonts\.(googleapis|gstatic)\.com/,r=>r.abort());

 await p.goto('http://127.0.0.1:8781/index.html',{waitUntil:'load',timeout:300000});
 await p.waitForFunction(()=>typeof st!=="undefined"&&Object.keys(st.reports||{}).length>150000,null,{timeout:300000});
 await p.evaluate(()=>{const x=document.getElementById('cnPop');if(x)x.hidden=true;});
 await p.waitForTimeout(3000);
 const T=[['genes',['tgEx','tgGo']],['genes',['tsEx','tsGo']],['genes',['shEx','shGo']],['markers',['tmEx','tmGo']],['anno',['taEx','taGo']],['conv',['tcEx','tcGo']],['pcr',['tpEx','tpGo']],['kasp',['tkEx','tkGo']],['caps',['tzEx','tzGo']],['seqkit',['tqEx','tqGo']],['enrich',['teGo']],['enrich',['tkgEx','tkgGo']],['netmap',['nmEx','nmGo']],['expr',['exLookEx','exLookGo']],['expr',['exRegEx','exRegGo']],['expr',['exCandGo']],['expr',['exMultiGo']],['mirfind',['mfEx','mfGo']],['mirtgt',['mtEx','mtGo']],['promo',['prmEx','prmGo']],['sgene',['sgGo']],['sgene',['wildGo']],['sgene',['bwGo']],['pmq',[]],['pmg',[]],['pmi',[]]];
 const SEQ=(process.env.SEQ||'').split(',').filter(Boolean).map(Number);
 const T2=T.filter((t,i)=>SEQ.includes(i)||t[0]==='sgene');
 for(const [tab,ids] of T2){
  const t0=Date.now();
  await p.evaluate(h=>{location.hash='#'+(TG.G.genetic.items.some(i=>i[2]===h)?'genetic':'genomic');},tab);
  await p.evaluate(h=>tTab(h),tab);await p.evaluate(()=>0);
  const tSwitch=Date.now()-t0;
  const row=[tab,'switch',tSwitch];
  for(const id of ids){
    const t1=Date.now();
    const r=await p.evaluate(async id=>{const e=document.getElementById(id);if(!e)return 'missing';const v=e.offsetParent!==null;const a=performance.now();e.click();const b1=performance.now();
      await new Promise(r=>requestAnimationFrame(()=>r()));const c=performance.now();await new Promise(r=>requestAnimationFrame(()=>r()));const d=performance.now();
      return (v?'ok':'hidden')+'[handler '+Math.round(b1-a)+' raf1 '+Math.round(c-b1)+' raf2 '+Math.round(d-c)+']';},id);
    await p.evaluate(()=>0);
    row.push(id+':'+r+':'+(Date.now()-t1)+'ms');
    await p.waitForTimeout(800);
  }
  console.log(row.join(' '));
 }
 const lt=[];
 console.log('LONGTASKS>400ms',JSON.stringify(lt));console.log(ev);await b.close();
})();
