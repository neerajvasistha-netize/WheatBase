const {chromium}=require('/opt/npm-tools/node_modules/playwright');
const fs=require('fs');
const BASE=process.env.BASE||'http://127.0.0.1:8781/index.html';
const ONLY=(process.env.ONLY||'').split(',').filter(Boolean);
(async()=>{
 const b=await chromium.launch({args:['--js-flags=--max-old-space-size=6144','--disable-gpu']});
 const ctx=await b.newContext({viewport:{width:1440,height:900},acceptDownloads:true});
 const p=await ctx.newPage();
 let cur='load';const ev=[];
 const add=(k,m)=>ev.push({loc:cur,k,m:String(m).slice(0,300)});
 p.on('pageerror',e=>add('pageerror',e));
 p.on('console',m=>{if(m.type()==='error'){const t=m.text();if(!/fonts\.(googleapis|gstatic)|net::ERR_FAILED/.test(t))add('console',t);}});
 p.on('requestfailed',r=>{if(!/fonts\./.test(r.url()))add('reqfail',r.url().slice(-90));});
 p.on('response',r=>{if(r.status()>=400&&!/fonts\./.test(r.url()))add('http'+r.status(),r.url().slice(-90));});
 p.on('dialog',d=>{add('dialog',d.type()+': '+d.message());d.dismiss().catch(()=>{});});
 p.on('download',d=>{d.cancel().catch(()=>{});});
 p.on('popup',pp=>{add('popup',pp.url().slice(0,100));pp.close().catch(()=>{});});
 await p.route(/fonts\.(googleapis|gstatic)\.com/,r=>r.abort());
 await p.goto(BASE,{waitUntil:'load',timeout:300000});
 await p.waitForFunction(()=>typeof st!=="undefined"&&Object.keys(st.reports||{}).length>150000,null,{timeout:300000});
 await p.evaluate(()=>{const x=document.getElementById('cnPop');if(x)x.hidden=true;});
 await p.waitForTimeout(4000);
 const locs=[['browse','#browse'],['region','#region'],['finemap','#finemap'],['sequence','#sequence'],['papers','#papers'],['downloads','#downloads'],['about','#about'],
  ...['pmq','pmg','pmi','markers','anno','sgene','seqkit','genes','pcr','kasp','caps','conv','enrich','netmap','expr','mirfind','mirtgt','promo'].map(x=>['pane:'+x,x])];
 const bad=/\bundefined\b|\bNaN\b|\[object Object\]|Infinity/;
 const report=[];
 for(const [name,h] of locs){
  if(ONLY.length&&!ONLY.includes(name))continue;
  cur=name;
  const go=async()=>{
   if(h.startsWith('#')){await p.evaluate(h=>{location.hash='';location.hash=h;},h);}
   else{await p.evaluate(h=>{const g=TG.G.genetic.items.some(i=>i[2]===h)?'genetic':'genomic';TG.grp=g;TG.pane=h;if(location.hash!=='#'+g)location.hash='#'+g;else route();},h);await p.waitForTimeout(500);await p.evaluate(h=>{tTab(h);},h);}
   await p.waitForTimeout(900);
  };
  await go();
  const scopeJS=`(()=>{const v=document.querySelector('section.view.on');if(!v)return [];let root=v;const tp=[...v.querySelectorAll('.tpane')].filter(x=>x.style.display!=='none');
   const els=[...(tp.length?tp:[v]).flatMap(r=>[...r.querySelectorAll('button,[role=button],summary,input[type=checkbox],input[type=radio],select')])].filter(e=>e.offsetParent!==null&&!e.disabled&&!e.closest('[data-gbar]')&&!e.closest('#cnPop')&&!/^[01]-/.test(e.dataset&&e.dataset.dl||''));return els;})()`;
  const n=await p.evaluate(`${scopeJS}.length`);
  const res={name,n,slow:[],bad:[],clicked:0};
  for(let i=0;i<Math.min(500,await p.evaluate(`${scopeJS}.length`));i++){
   const before=ev.length;
   const info=await p.evaluate(`(()=>{const e=${scopeJS}[${i}];if(!e)return null;return {tag:e.tagName,t:(e.textContent||e.value||e.id||'').trim().slice(0,40),id:e.id||''}})()`);
   if(!info)continue;
   const t0=Date.now();
   try{
    await p.evaluate(`(()=>{const e=${scopeJS}[${i}];if(!e)return;if(e.tagName==='SELECT'){if(e.options.length>1){e.selectedIndex=Math.min(e.options.length-1,(e.selectedIndex+1)%e.options.length);e.dispatchEvent(new Event('change',{bubbles:true}));}}else if(e.tagName==='INPUT'){e.click();}else e.click();})()`);
    await p.evaluate(()=>0);
   }catch(e){add('clickfail',info.t+' '+e);}
   const dt=Date.now()-t0;
   res.clicked++;
   if(dt>2500)res.slow.push([info.tag,info.t,dt]);
   await p.waitForTimeout(250);
   // check text for bad tokens in the visible view
   const bt=await p.evaluate(src=>{const v=document.querySelector('section.view.on');const tp=[...(v?v.querySelectorAll('.tpane'):[])].filter(x=>x.style.display!=='none');const txt=(tp.length?tp.map(x=>x.innerText).join('\n'):(v?v.innerText:''));const re=new RegExp(src,'g');const m=[];let x;while((x=re.exec(txt))&&m.length<3)m.push(txt.slice(Math.max(0,x.index-50),x.index+40).replace(/\s+/g,' '));return m;},bad.source);
   if(bt.length&&!res.bad.some(z=>z[1]===bt[0]))res.bad.push([info.t,bt[0]]);
   // close modals/overlays
   await p.keyboard.press('Escape');
   const alive=await p.evaluate(()=>document.querySelector('section.view.on')?document.querySelector('section.view.on').id:null);
   if(!alive||(h.startsWith('#')&&alive!=='v-'+h.slice(1)&&!['v-tools'].includes(alive))){await go();}
   else if(!h.startsWith('#')&&alive!=='v-tools'){await go();}
   if(ev.length>before)res.last=info.t;
  }
  report.push(res);
  console.log('DONE',name,'n',n,'slow',JSON.stringify(res.slow),'bad',JSON.stringify(res.bad.slice(0,4)),'events',ev.filter(e=>e.loc===name).length);
  await p.screenshot({path:`/tmp/qa/${name.replace(':','_')}.png`}).catch(()=>{});
 }
 fs.writeFileSync('/tmp/qa/events_'+(process.env.ONLY||'all').replace(/[^a-z0-9,]/gi,'_')+'.json',JSON.stringify(ev,null,1));fs.writeFileSync('/tmp/qa/report_'+(process.env.ONLY||'all').replace(/[^a-z0-9,]/gi,'_')+'.json',JSON.stringify(report,null,1));
 const sum={};for(const e of ev){const k=e.loc+'|'+e.k+'|'+e.m.slice(0,140);sum[k]=(sum[k]||0)+1;}
 console.log('EVENTS',Object.keys(sum).length);for(const [k,v] of Object.entries(sum))console.log(v+'x',k);
 await b.close();
})();
