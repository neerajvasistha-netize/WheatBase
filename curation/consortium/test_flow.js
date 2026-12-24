/* QA for the consortium flow. Needs: a static server on web/ (python3 -m http.server PORT --directory web) and Playwright.
   node curation/consortium/test_flow.js PORT
   Phase A: mock Claude page (contributor submits, curator approves, counts).  Phase B: website (overlay, email route). */
const {chromium}=require('/opt/npm-tools/node_modules/playwright');
const PORT=process.argv[2]||'8791';const URL='http://127.0.0.1:'+PORT+'/index.html';
let fails=0;const ok=(c,m)=>{console.log((c?'PASS ':'FAIL ')+m);if(!c)fails++;};
const MOCK=`(()=>{
 const store=new Map(),subs=[];let n=0;
 const seg=p=>p.split('/');
 const snapDoc=(p)=>({id:seg(p).pop(),exists:store.has(p),data:()=>JSON.parse(JSON.stringify(store.get(p)||{}))});
 const collDocs=c=>[...store.keys()].filter(k=>seg(k).length===2&&seg(k)[0]===c);
 const emit=c=>subs.filter(s=>s.c===c).forEach(s=>s.cb({empty:!collDocs(c).length,docs:collDocs(c).map(snapDoc),metadata:{fromCache:false}}));
 const doc=p=>({get:async()=>snapDoc(p),set:async d=>{store.set(p,JSON.parse(JSON.stringify(d)));emit(seg(p)[0]);},update:async d=>{store.set(p,{...(store.get(p)||{}),...JSON.parse(JSON.stringify(d))});emit(seg(p)[0]);},delete:async()=>{store.delete(p);emit(seg(p)[0]);}});
 const coll=c=>{const o={get:async()=>({docs:collDocs(c).map(snapDoc),empty:!collDocs(c).length}),add:async d=>{const id='auto'+(++n);store.set(c+'/'+id,d);emit(c);return {id};},onSnapshot:(cb)=>{const s={c,cb};subs.push(s);setTimeout(()=>emit(c),0);return()=>{};},orderBy:()=>o,limit:()=>o};return o;};
 const db={collection:coll,doc};
 window.__mock={store,role:'contrib',uid:'u1',uploads:[]};
 const user={id:async()=>window.__mock.uid,me:async()=>({name:'Test Member'}),can:async()=>window.__mock.role==='owner',canEdit:async()=>window.__mock.role==='owner',isOwner:async()=>window.__mock.role==='owner'};
 const assets={upload:async f=>{const id='blob'+(++n);window.__mock.uploads.push({id,name:f.name,size:f.size});return {id,url:'/_blob/'+id,sizeBytes:f.size,contentType:f.type};}};
 window.claude={use:async nm=>nm==='db'?db:nm==='user'?user:nm==='assets'?assets:null};
})();`;
const load=async(b,mock,route)=>{const p=await b.newPage({viewport:{width:1440,height:900}});
  await p.route(/fonts\.(googleapis|gstatic)\.com/,r=>r.abort());if(route)await p.route(/fast\/community\.json/,route);
  p.on('pageerror',e=>console.log('PAGEERROR',String(e).slice(0,300)));
  if(mock)await p.addInitScript(MOCK);
  await p.goto(URL,{waitUntil:'load',timeout:300000});
  await p.waitForFunction(()=>typeof st!=="undefined"&&Object.keys(st.reports||{}).length>150000,null,{timeout:300000});
  await p.waitForFunction(()=>window.__FAST&&__FAST.detDone,null,{timeout:300000});
  await p.evaluate(()=>{const x=document.getElementById('cnPop');if(x)x.hidden=true;});await p.waitForTimeout(1200);return p;};
const fill=async(p,o)=>{for(const [k,v] of Object.entries(o)){const sel='#'+k;const tag=await p.$eval(sel,e=>e.tagName);if(tag==='SELECT')await p.selectOption(sel,v);else await p.fill(sel,v);}};
const proof=(p)=>p.setInputFiles('#cp_files',[{name:'table3.pdf',mimeType:'application/pdf',buffer:Buffer.from('%PDF-1.4 test proof')}]);
const WHO={cw_name:'Alice Member',cw_email:'alice@univ-x.edu',cw_aff:'University X',cw_country:'Kenya'};
(async()=>{
 const b=await chromium.launch({args:['--js-flags=--max-old-space-size=6144','--disable-gpu']});
 /* ---------- Phase A: Claude page with a mock database ---------- */
 let p=await load(b,true);
 await p.waitForFunction(()=>st.db&&st.uid==='u1',null,{timeout:20000});
 ok(await p.evaluate(()=>typeof WTM_contribute==='function'&&!st.canWrite),'module loaded, member cannot write');
 const target=await p.evaluate(()=>{const r=Object.values(st.reports).find(r=>/^[1-7][ABD]$/.test(r.chr)&&r.start!=null&&r.end!=null&&r.peak!=null&&r.pve!=null&&!/^PA_/.test(r.id)&&r.source&&!r.contributor);return {id:r.id,name:r.name,peak:r.peak,pve:r.pve,chr:r.chr,ref:r.ref};});
 console.log('target record',JSON.stringify(target));
 /* 1. empty submission is refused with a plain list */
 await p.evaluate(()=>WTM_contribute('new'));await p.waitForSelector('#cf_name');
 await p.click('#ctbSubmit');let msg=await p.textContent('#ctbMsg');
 ok(/Please give/.test(msg)&&/proof file/.test(msg)&&/institutional email|valid email/.test(msg),'empty form refused: '+msg.slice(0,160));
 /* 2. new record with a webmail address is refused, then accepted with institutional email */
 await fill(p,{cf_name:'QTest.main-3B',cf_cls:'QTL',cf_disease:'Stripe rust',cf_chr:'3B',cf_ref:'RefSeq v1.0',cf_start:'100.5',cf_end:'110.2',cf_peak:'105',cf_marker:'AX-1234',cf_pve:'9.8',cf_doi:'10.1007/s00122-020-03700-0',cf_location:'Table 3',cw_name:'Alice Member',cw_email:'alice@gmail.com',cw_aff:'University X',cw_country:'Kenya'});
 await p.check('#cw_ok1');await proof(p);await p.click('#ctbSubmit');msg=await p.textContent('#ctbMsg');
 ok(/institutional email/.test(msg),'webmail refused');
 await p.fill('#cw_email','alice@univ-x.edu');await p.click('#ctbSubmit');await p.waitForSelector('.ctb-done');
 const sub1=await p.evaluate(()=>window.__mock.store.get('submissions/u1'));
 ok(sub1&&sub1.items.length===1&&sub1.items[0].type==='new'&&sub1.items[0].proof&&sub1.items[0].proof.length===1&&sub1.items[0].proof[0].name==='table3.pdf','new-record submission stored with its proof file id');
 ok(!JSON.stringify(sub1.items[0].records[0]).includes('undefined')&&sub1.items[0].records[0].doi==='10.1007/s00122-020-03700-0','record fields stored');
 /* 3. chromosome range check */
 await p.evaluate(()=>WTM_contribute('new'));await fill(p,{cf_name:'QBad.far',cf_cls:'QTL',cf_disease:'Leaf rust',cf_chr:'1A',cf_ref:'RefSeq v1.0',cf_peak:'950',cf_doi:'10.1000/x.1',cf_location:'Table 1',...WHO});await p.check('#cw_ok1');await proof(p);await p.click('#ctbSubmit');
 ok(/inside chromosome 1A/.test(await p.textContent('#ctbMsg')),'position beyond the chromosome end refused');
 /* 3b. edit tab with no record yet: the finder lists matches and nothing throws */
 await p.evaluate(()=>WTM_contribute('edit'));await p.waitForSelector('#cx_q');await p.fill('#cx_q','Snn3');await p.waitForSelector('.ctb-hit');
 ok(await p.$$eval('.ctb-hit',e=>e.length)>0,'record finder lists matches');await p.click('.ctb-hit');await p.waitForSelector('#ef_peak');ok(true,'finder opens the edit form');
 /* 4. edit flow: finder, diff, proof */
 await p.evaluate(id=>WTM_contribute('edit',st.reports[id]),target.id);await p.waitForSelector('#ef_peak');
 ok(await p.inputValue('#ef_peak')==String(target.peak),'edit form prefilled with the current peak');
 await p.click('#ctbSubmit');ok(/change|proof file/.test(await p.textContent('#ctbMsg')),'edit with no change refused');
 await p.fill('#ef_peak',String(+target.peak+1.5));await p.fill('#ef_pve','21.5');
 ok(/Peak or SNP \(Mb\)[\s\S]*→[\s\S]*PVE/.test(await p.textContent('#cx_diff')),'before/after list shows the changes');
 await fill(p,{cf_doi:'10.1007/s00122-020-03700-0',cf_location:'Table 2',cw_name:'Bob Member',cw_email:'bob@univ-y.ac.in',cw_aff:'University Y',cw_country:'India'});await p.check('#cw_ok1');await proof(p);
 await p.evaluate(()=>{window.__mock.uid='u2';st.uid='u2';});
 await p.click('#ctbSubmit');await p.waitForSelector('.ctb-done');
 const sub2=await p.evaluate(()=>window.__mock.store.get('submissions/u2'));
 ok(sub2&&sub2.items[0].type==='edit'&&sub2.items[0].edit.changes.pve.to==='21.5'&&sub2.items[0].edit.changes.peak&&sub2.items[0].proof.length===1,'edit stored with only the changed fields: '+JSON.stringify(sub2.items[0].edit.changes));
 /* second edit by the SAME person (Bob) on a flag-only basis, to test aggregation by email */
 await p.evaluate(id=>WTM_contribute('edit',st.reports[id]),target.id);await p.waitForSelector('#cx_flag');await p.selectOption('#cx_flag','notreported');
 await fill(p,{cf_doi:'10.1007/s00122-020-03700-0',cf_location:'Fig. 1',cw_name:'Bob Member',cw_email:'bob@univ-y.ac.in',cw_aff:'University Y',cw_country:'India'});await p.check('#cw_ok1');await proof(p);await p.click('#ctbSubmit');await p.waitForSelector('.ctb-done');
 /* 5. curator: review and approve */
 await p.evaluate(()=>{window.__mock.role='owner';window.__mock.uid='owner';st.uid='owner';st.canWrite=true;st.canEdit=true;});
 await p.evaluate(()=>WTM_review());await p.waitForSelector('.rv-card');
 const cards=await p.$$eval('.rv-card',e=>e.length);ok(cards===3,'curator sees 3 pending submissions ('+cards+')');
 const html=await p.innerHTML('#ctbBody');
 ok(/\/_blob\/blob\d+/.test(html)&&/institutional domain/.test(html),'proof links and email check shown');
 ok(/<s>[\d.]+<\/s>|Current<\/th>/.test(html),'edit shown as a current/proposed table');
 for(let i=0;i<3;i++){const btn=await p.$('.rv-card [data-rv="ok"]:not([disabled])');await btn.click();await p.waitForFunction(n=>document.querySelectorAll('.rv-card .rv-msg.ok').length>n,i,{timeout:20000});}
 const res=await p.evaluate(tid=>{const m=window.__mock.store;const keys=[...m.keys()];const r=st.reports[tid];const cm=Object.values(st.reports).find(x=>x.curation==='community');
   return {approved:keys.filter(k=>k.startsWith('approved/')).length,pve:r.pve,peak:r.peak,ce:(r.ce||[]).length,cm:cm&&{name:cm.name,by:cm.contributor,cid:cm.contributor_id,asm:cm.asm},rep:m.get('reports/'+tid)&&Object.keys(m.get('reports/'+tid)),apFirst:m.get(keys.find(k=>k.startsWith('approved/')))};},target.id);
 ok(res.approved===3,'3 approved/ queue documents written');
 ok(String(res.pve)==='21.5'&&res.ce===1,'edit applied to the record at once (pve '+res.pve+', community edits '+res.ce+')');
 ok(res.cm&&res.cm.name==='QTest.main-3B'&&res.cm.cid&&/pending/.test(res.cm.asm._note),'new record created with contributor id and pending positions');
 ok(!JSON.stringify(res.apFirst).includes('@'),'no e-mail address in the approved/ queue');
 console.log('queue doc sample',JSON.stringify(res.apFirst).slice(0,260));
 /* 6. contribution table */
 const tbl=await p.evaluate(()=>WTM_contrib());
 ok(/Alice Member/.test(tbl)&&/Bob Member/.test(tbl),'contribution table lists both contributors');
 const rows=await p.evaluate(()=>{const d=document.createElement('div');d.innerHTML=WTM_contrib();return [...d.querySelectorAll('tbody tr')].map(r=>[...r.children].map(c=>c.textContent).slice(0,6).join('|'));});
 console.log(rows);
 ok(rows.some(r=>/Alice Member/.test(r)&&/\|1\|0\|0\|1$/.test(r))&&rows.some(r=>/Bob Member/.test(r)&&/\|0\|1\|2\|0.5$/.test(r)),'counts: Alice 1 added; Bob 1 edit, 2 fields (the flag-only report is not counted)');
 await p.evaluate(()=>WTM_review());await p.click('#rvSum');await p.waitForSelector('#sumOut table');
 ok(/Download CSV/.test(await p.textContent('#ctbBody')),'curator summary with weights and CSV');
 await p.close();
 /* ---------- Phase B: the website (no Claude runtime): overlay and the email route ---------- */
 const overlay={updated:'2026-12-24',sources:{Szz:{citation:'Test et al. (2020) A paper. Theor Appl Genet 133: 1. https://doi.org/10.1007/s00122-020-03700-0',url:'https://doi.org/10.1007/s00122-020-03700-0',short:'Test et al. (2020)'}},
   edits:{[target.id]:{pve:'33.3',ce:[{sub:'SUB-T',at:'2026-12-24',by:'Bob Member (University Y)',fields:['pve'],doi:'10.1007/s00122-020-03700-0',where:'Table 2'}]}},
   new:[{id:'CMOVL1',name:'QOverlay-3B',cls:'QTL',disease:'Stripe rust',chr:'3B',start:100.5,end:110.2,peak:105,ref:'RefSeq v1.0',marker:'AX-1',pve:'9.8',stat:'',effect:'',source:'Szz',grade:'B',curation:'community',evidence:'Table 3',note:'Community contribution by Alice Member (University X).',contributor:'Alice Member (University X)',contributor_id:'abc',asm:{'RefSeq v1.0':{chr:'3B',flag:'as_reported',start:100.5,end:110.2},'RefSeq v2.1':{chr:'3B',flag:'converted from RefSeq v1.0',start:99.1,end:109.0}},created_at:'2026-12-24'}]};
 const n0=await (async()=>{const q=await b.newPage();await q.close();return 0;})();
 p=await load(b,false,r=>r.fulfill({status:200,contentType:'application/json',body:JSON.stringify(overlay)}));
 const w=await p.evaluate(tid=>({n:Object.keys(st.reports).length,ov:st.reports.CMOVL1&&{name:st.reports.CMOVL1.name,v21:(co(st.reports.CMOVL1,'RefSeq v2.1')||{}).start},pve:st.reports[tid].pve,ce:(st.reports[tid].ce||[]).length,src:!!st.sources.Szz,gen:typeof OVL!=='undefined'}),target.id);
 ok(w.ov&&w.ov.name==='QOverlay-3B'&&w.ov.v21===99.1,'overlay record present with its v2.1 position');
 ok(w.pve==='33.3'&&w.ce===1&&w.src,'overlay edit and source applied');
 await p.evaluate(id=>{location.hash='#about';},target.id);await p.waitForTimeout(800);
 ok(/Bob Member/.test(await p.textContent('#ctbContrib'))&&/Alice Member/.test(await p.textContent('#ctbContrib')),'About page lists contributors from the overlay data');
 await p.evaluate(()=>{renderDrawer('CMOVL1');});
 ok(/Contributed by/.test(await p.textContent('#drawer'))&&/Suggest an edit/.test(await p.textContent('#drawer')),'drawer shows contributor and the Suggest an edit button');
 await p.evaluate(()=>renderDrawer(Object.keys(st.reports).find(k=>st.reports[k].ce)));
 ok(/Community edits/.test(await p.textContent('#drawer')),'drawer shows community edits');
 /* website email route */
 await p.evaluate(()=>WTM_contribute('new'));await fill(p,{cf_name:'QMail.test',cf_cls:'QTL',cf_disease:'Stripe rust',cf_chr:'3B',cf_ref:'RefSeq v2.1',cf_peak:'200',cf_doi:'10.1007/s00122-020-03700-0',cf_location:'Table 3',...WHO});await p.check('#cw_ok1');await proof(p);await p.click('#ctbSubmit');await p.waitForSelector('.ctb-done');
 const mail=await p.getAttribute('#ctbMail','href');ok(/^mailto:neeraj\.vasistha@rgu\.ac\.in/.test(mail)&&/table3\.pdf/.test(decodeURIComponent(mail)),'website route: email with the proof file named');
 await b.close();console.log(fails?'FAILED '+fails:'ALL PASSED');process.exit(fails?1:0);
})().catch(e=>{console.error('CRASH',e);process.exit(2)});
