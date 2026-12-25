"""Contribute > Add a record / Edit a record: the trait field becomes one searchable, alphabetical combobox
(owner request 25 Dec 2026: traits A to Z, type to search or list, and a way to write a new trait).
Idempotent (marker /*trait-combobox*/). Run from the repo root after curation/contribute_newtrait_dec25_2026/apply_newtrait.py:
    python3 -I curation/contribute_trait_combobox_dec25_2026/apply_combobox.py"""
import sys
P="web/index.html"
h=open(P,encoding="utf-8").read()
if "/*trait-combobox*/" in h:
    print("already applied");sys.exit(0)

def swap(h,old,new,n=1):
    assert h.count(old)==n,(old[:60],h.count(old))
    return h.replace(old,new)

# 1. alphabetical, case-insensitive, accent-insensitive sort
h=swap(h,'const disList=()=>DIS.map(d=>d[0]).sort().concat(["Other (state below)"]);',
 'const disList=()=>DIS.map(d=>d[0]).sort((a,b)=>a.localeCompare(b,"en",{sensitivity:"base",numeric:true})).concat(["Other (state below)"]);/*trait-combobox*/')

# 2. traitBox and bindOther
a=h.index("/* the trait chooser: a search box")
b=h.index("const newTraitOf=p=>")
NEW=r'''/* the trait chooser: one box that lists every trait A to Z, filters as you type, and can add a new trait; the (hidden) select below it stays the value the forms read */
function traitBox(p,v,cur){v=v||{};const list=disList().filter(x=>x!==NEWT),have=cur||v.disease||"",isNew=/^Other/.test(have),
    opts=[["","Choose…"],[NEWT,"➕ New trait: mine is not in this list"]].concat((have&&!isNew&&!list.includes(have)?[have]:[]).concat(list).map(x=>[x,x])),
    shown=isNew?(v.trait_other||""):have;
  return `<div class="w2 ctb-trait"><label for="${p}dsearch">Trait/Character${p==="cf_"?' <b class="req">*</b>':""}</label>
   <div class="tcb"><input id="${p}dsearch" type="text" role="combobox" aria-expanded="false" aria-controls="${p}dlist" aria-autocomplete="list" aria-haspopup="listbox" autocomplete="off" spellcheck="false" value="${E(shown)}" placeholder="Click to list all ${list.length} traits (A to Z), or type to search"><button type="button" class="tcb-tog" id="${p}dtog" tabindex="-1" aria-label="Show all traits">▾</button><ul id="${p}dlist" class="tcb-list" role="listbox" aria-label="Traits, A to Z" hidden></ul></div>
   <span hidden>${sel(p+"disease",opts,have)}</span><p class="hint"><span id="${p}dcount"></span> <button type="button" class="ctb-link" id="${p}newtrait">My trait is not in this list: add a new trait</button></p>
   <div id="${p}otherw" class="ctb-grid ctb-newtrait" hidden><p class="w2 small"><b>New trait.</b> Name one trait only, as the paper names it (for example “Grain zinc concentration”, not “Grain iron and zinc”). If the paper reports two traits, submit one record for each. The curator checks the name and adds it to the atlas.</p>
   ${lab("Name of the new trait",1,inp(p+"trait_other",v.trait_other))}${lab("Trait group",1,groupSel(p+"trait_group",v.trait_group||""))}
   ${lab("Closest trait already in the atlas (optional)",0,`<input id="${p}trait_like" type="text" list="${p}tlist" value="${E(v.trait_like||"")}" autocomplete="off"><datalist id="${p}tlist">${list.map(x=>`<option value="${E(x)}">`).join("")}</datalist>`)}
   ${lab("How the paper defines or measures it (optional)",0,inp(p+"trait_def",v.trait_def))}</div></div>`;}
const bindOther=(p)=>{const s=$$("#"+p+"disease"),w=$$("#"+p+"otherw");if(!(s&&w))return;const f=()=>{w.hidden=!/^Other/.test(s.value);};s.addEventListener("change",f);f();
  const q=$$("#"+p+"dsearch"),ul=$$("#"+p+"dlist"),c=$$("#"+p+"dcount"),tg=$$("#"+p+"dtog"),nb=$$("#"+p+"newtrait"),to=$$("#"+p+"trait_other");if(!(q&&ul))return;
  const norm=t=>String(t).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/\s+/g," ").trim(),
    names=[...s.options].filter(o=>o.value!==""&&o.value!==NEWT).map(o=>o.value).sort((a,b)=>a.localeCompare(b,"en",{sensitivity:"base",numeric:true})),
    orig=s.value,fire=()=>s.dispatchEvent(new Event("change",{bubbles:true}));
  let act=-1,items=[],isOpen=false,typed=false;
  const toks=t=>norm(t).split(/[\s,;]+/).filter(Boolean),
    hit=t=>{const ts=toks(t),a=[],b=[];names.forEach(n=>{const m=" "+norm(n);if(!ts.every(x=>m.includes(x.trim())))return;(ts.every(x=>m.includes(" "+x))?a:b).push(n);});return a.concat(b);},
    hl=(n,t)=>{const ts=t.split(/[\s,;]+/).filter(Boolean).map(x=>x.replace(/[.*+?^${}()|[\]\\]/g,"\\$&"));if(!ts.length)return E(n);return n.split(new RegExp("("+ts.join("|")+")","gi")).map((x,i)=>i%2?`<mark>${E(x)}</mark>`:E(x)).join("");},
    say=m=>{if(c)c.textContent=m;};
  const hint=()=>{const t=q.value.trim();c&&c.classList.remove("tcb-warn");
    if(s.value===NEWT)say(t?"New trait “"+t+"”: name it as the paper does and choose its group below.":"New trait: type its name below.");
    else if(s.value)say(names.length+" traits, listed A to Z.");
    else if(t){say("“"+t+"” is not in the list. Pick a trait from the list, or add it as a new trait.");c&&c.classList.add("tcb-warn");}
    else say(names.length+" traits, listed A to Z.");};
  const setAct=i=>{const o=ul.querySelector("li.on");if(o)o.classList.remove("on");act=i;const li=i>=0?ul.querySelector('li[data-i="'+i+'"]'):null;
    if(li){li.classList.add("on");q.setAttribute("aria-activedescendant",li.id);li.scrollIntoView({block:"nearest"});}else q.removeAttribute("aria-activedescendant");};
  const render=()=>{const t=typed?q.value.trim():"",ts=t?toks(t):[],L=ts.length?hit(t):names,curv=s.value;let html="",last="";items=[];
    L.forEach(n=>{if(!ts.length){const ch=(n.charAt(0)||"").toUpperCase();if(ch!==last){last=ch;html+=`<li class="tcb-h" role="presentation">${E(ch)}</li>`;}}
      const i=items.push({v:n})-1;html+=`<li role="option" id="${p}o${i}" data-i="${i}"${n===curv?' aria-selected="true"':""}>${ts.length?hl(n,t):E(n)}</li>`;});
    const exact=t&&names.some(n=>norm(n)===norm(t)),nn=items.push({nw:exact?"":t})-1;
    if(ts.length&&!L.length)html=`<li class="tcb-none" role="presentation">No trait matches “${E(t)}”.</li>`+html;
    html+=`<li role="option" class="tcb-new" id="${p}o${nn}" data-i="${nn}">${t&&!exact?"➕ Add “"+E(t)+"” as a new trait":"➕ My trait is not in this list: add a new trait"}</li>`;
    ul.innerHTML=html;say(ts.length?(L.length?L.length+" trait"+(L.length>1?"s":"")+" match (words that start with your text first, then A to Z). Click one, or use the arrow keys and Enter.":"No trait matches."):names.length+" traits, listed A to Z.");
    setAct(ts.length?(L.length===1?0:(L.length?-1:nn)):-1);};
  const show=()=>{isOpen=true;ul.hidden=false;q.setAttribute("aria-expanded","true");render();const o=ul.querySelector('[aria-selected="true"]');if(o&&!typed)ul.scrollTop=Math.max(0,o.offsetTop-60);ul.scrollIntoView({block:"nearest"});};
  const close=()=>{isOpen=false;ul.hidden=true;q.setAttribute("aria-expanded","false");q.removeAttribute("aria-activedescendant");typed=false;};
  const choose=it=>{if(!it)return;if(it.v!==undefined){s.value=it.v;q.value=it.v;}
    else{const nm=(it.nw||"").trim();s.value=NEWT;q.value=nm;if(to&&nm)to.value=nm.charAt(0).toUpperCase()+nm.slice(1);}
    fire();f();close();hint();if(it.v===undefined&&to&&!to.value)to.focus();else if(it.v===undefined&&to){to.focus();to.select();}};
  q.addEventListener("focus",()=>{q.select();typed=false;show();});
  q.addEventListener("click",()=>{if(!isOpen){typed=false;show();}});
  q.addEventListener("input",()=>{typed=true;
    if(s.value===NEWT){if(to)to.value=q.value.trim();}
    else if(s.value&&q.value.trim()!==s.value){s.value="";fire();}
    if(!isOpen){isOpen=true;ul.hidden=false;q.setAttribute("aria-expanded","true");}render();});
  q.addEventListener("keydown",e=>{const k=e.key;
    if(k==="ArrowDown"||k==="ArrowUp"){e.preventDefault();if(!isOpen){show();return;}const n=items.length;if(n)setAct(k==="ArrowDown"?Math.min(n-1,act+1):Math.max(0,act<0?n-1:act-1));}
    else if(k==="Enter"){if(isOpen&&act>=0){e.preventDefault();choose(items[act]);}else if(isOpen)e.preventDefault();}
    else if(k==="Escape"){if(isOpen){e.preventDefault();e.stopPropagation();close();if(s.value&&s.value!==NEWT)q.value=s.value;hint();}}});
  q.addEventListener("blur",()=>{close();const t=q.value.trim();
    if(s.value===NEWT){const m0=names.find(n=>norm(n)===norm(t));if(m0){s.value=m0;q.value=m0;fire();f();}else q.value=t;hint();return;}
    const back=()=>{if(p==="ef_"&&orig&&!/^Other/.test(orig)){s.value=orig;q.value=orig;fire();}};
    if(!t){if(p==="ef_")back();else if(s.value){s.value="";fire();}hint();return;}
    const m=names.find(n=>norm(n)===norm(t));
    if(m){if(s.value!==m){s.value=m;fire();}q.value=m;}
    else{if(s.value){s.value="";fire();}if(p==="ef_"){back();q.value=s.value||t;}}
    hint();});
  ul.addEventListener("mousedown",e=>e.preventDefault());
  ul.addEventListener("click",e=>{const li=e.target.closest("li[data-i]");if(li)choose(items[+li.dataset.i]);});
  if(tg){tg.addEventListener("mousedown",e=>e.preventDefault());tg.addEventListener("click",()=>{if(isOpen)close();else{typed=false;q.focus();if(!isOpen)show();}});}
  if(to)to.addEventListener("input",()=>{if(s.value===NEWT)q.value=to.value;hint();});
  if(nb)nb.onclick=()=>choose({nw:(s.value&&s.value!==NEWT)?"":(s.value===NEWT?q.value:q.value.trim())});
  s.setAttribute("aria-label","Trait (set by the box above)");hint();};
'''
h=h[:a]+NEW+h[b:]

# 3. the diff highlight follows the visible box
h=swap(h,'EF.forEach(([k])=>{const e=$$("#ef_"+k);if(e)e.classList.toggle("ctb-chg",k in ch);});',
 'EF.forEach(([k])=>{const e=$$("#ef_"+k);if(e)e.classList.toggle("ctb-chg",k in ch);});{const d=$$("#ef_dsearch");if(d)d.classList.toggle("ctb-chg","disease" in ch);}')

# 4. CSS
css=''.join(['.tcb{position:relative}.tcb input{width:100%;box-sizing:border-box;padding-right:34px}.tcb-tog{position:absolute;right:3px;top:3px;bottom:3px;width:30px;border:0;border-radius:6px;background:none;color:var(--muted);font-size:14px;cursor:pointer}.tcb-tog:hover{background:color-mix(in srgb,var(--brand) 10%,transparent)}\n',
 '.tcb-list{position:absolute;z-index:40;left:0;right:0;top:100%;margin:4px 0 0;padding:4px;max-height:300px;overflow:auto;list-style:none;background:var(--surface);border:1px solid var(--line);border-radius:10px;box-shadow:var(--shadow)}.tcb-list[hidden]{display:none}\n',
 '.tcb-list li{padding:6px 10px;border-radius:7px;cursor:pointer;font-size:14px;line-height:1.3}.tcb-list li.on,.tcb-list li[role=option]:hover{background:color-mix(in srgb,var(--brand) 12%,var(--surface))}.tcb-list li[aria-selected=true]{font-weight:700}\n',
 '.tcb-list li.tcb-h{position:sticky;top:-4px;margin:0;padding:3px 10px;font:800 11px var(--display);letter-spacing:.06em;color:var(--muted);background:var(--surface);cursor:default}.tcb-list li.tcb-none{padding:8px 10px;color:var(--muted);cursor:default;font-size:13px}\n',
 '.tcb-list li.tcb-new{position:sticky;bottom:-4px;margin-top:4px;border-top:1px solid var(--line);border-radius:0 0 7px 7px;background:var(--surface);font-weight:700;color:var(--brand)}.tcb-list mark{background:#ffe9a8;color:inherit;border-radius:3px;padding:0 1px}.ctb-trait .hint .tcb-warn{color:#a63d2a;font-weight:600}\n'])
h=swap(h,'.ctb-trait select{width:100%;margin-top:6px}.ctb-trait .hint{margin:4px 0 0}','.ctb-trait select{width:100%;margin-top:6px}.ctb-trait .hint{margin:4px 0 0}\n'+css)
open(P,"w",encoding="utf-8").write(h)
print("applied")
