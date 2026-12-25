# Gives Meta-QTL, Meta-GWAS and the Mega locus viewer the same grouped trait popup as the Records section.
# Idempotent; run from the repository root: python3 -I curation/trait_popup_dec25_2026/patch.py
p='web/index.html'; s=open(p,encoding='utf-8').read()
JS=r'''  /* Trait popup (Dec 2026): Meta-QTL, Meta-GWAS and the Mega locus viewer use the same grouped popup as the
     Records section (groups, colour swatches, record counts, Select all and Clear). The original checkboxes stay
     in the page, hidden, and remain the single source of truth each tool reads ("none ticked = all traits"). */
  function tpBox(id){
    const b=q1("#"+id); if(!b||b.dataset.ts) return;
    const inputs=()=>[].slice.call(b.querySelectorAll("input[type=checkbox]"));
    if(!inputs().length) return;
    b.dataset.ts="1";
    const have=new Set(inputs().map(i=>i.value));
    const open=new Set(TR_OPEN);
    const wrap=document.createElement("span"); wrap.className="trsel tpsel";
    wrap.innerHTML='<button type="button" class="mselb tpbtn" aria-haspopup="true" aria-expanded="false"><span class="tplab">All traits</span><span aria-hidden="true">\u25BE</span></button><div class="trmenu tpmenu" role="dialog" aria-label="Choose traits" hidden></div>';
    b.parentNode.insertBefore(wrap,b); b.style.display="none";
    const btn=wrap.querySelector(".tpbtn"), menu=wrap.querySelector(".tpmenu"), lab=wrap.querySelector(".tplab");
    const ticked=()=>new Set(inputs().filter(i=>i.checked).map(i=>i.value));
    const groups=()=>{const placed=new Set();
      const g=TRAIT_TREE.map(([top,cats])=>[top,cats.map(([c,ls])=>{const ns=DIS.filter(d=>ls.includes(d[2])&&have.has(d[0])).map(d=>d[0]);ns.forEach(n=>placed.add(n));return [c,ns];}).filter(x=>x[1].length)]).filter(x=>x[1].length);
      const rest=[...have].filter(n=>!placed.has(n)).sort();if(rest.length)g.push(["Other traits",[["Not grouped",rest]]]);return g;};
    const face=()=>{const t=ticked(),n=t.size,N=have.size;let s;
      if(n===0||n===N)s="All traits";else if(n===1)s=[...t][0];
      else{const g=[].concat(...groups().map(x=>x[1])).find(c=>c[1].length===n&&c[1].every(x=>t.has(x)));s=g?g[0]+" ("+n+")":n+" traits";}
      lab.textContent=s;btn.classList.toggle("partial",n>0&&n<N);};
    const render=()=>{const t=ticked(),cnt={};Object.values(st.reports).forEach(r=>cnt[r.disease]=(cnt[r.disease]||0)+1);
      const sum=ns=>ns.reduce((a,n)=>a+(cnt[n]||0),0);
      const state=ns=>{const k=ns.filter(n=>t.has(n)).length;return k===0?"none":k===ns.length?"all":"some";};
      const row=(ns,key,label,total,lv,isOpen,kids)=>{const s=state(ns);
        return '<div class="trrow lv'+lv+'">'+(kids?'<button type="button" class="trcar" data-tropen="'+esc(key)+'" aria-expanded="'+isOpen+'" aria-label="'+(isOpen?"Collapse ":"Expand ")+esc(key)+'">'+(isOpen?"\u25BE":"\u25B8")+'</button>':'<span class="trcar"></span>')
          +'<label><input type="checkbox" data-trnames="'+esc(ns.join("|"))+'"'+(s==="all"?" checked":"")+(s==="some"?' data-ind="1"':"")+'> '+label+' <span class="muted">'+total.toLocaleString()+'</span></label></div>';};
      let h='<div class="trhead"><b>Show traits</b><span><button type="button" class="cnlink" data-trall="1">Select all</button> <button type="button" class="cnlink" data-trall="0">Clear</button></span></div>';
      groups().forEach(([top,cats])=>{const all=[].concat(...cats.map(c=>c[1]));const o=open.has(top);
        h+=row(all,top,"<b>"+esc(top)+"</b>",sum(all),0,o,true);
        if(o)cats.forEach(([cat,ns])=>{const oc=open.has(cat);h+=row(ns,cat,esc(cat),sum(ns),1,oc,true);
          if(oc)ns.slice().sort().forEach(n=>{h+=row([n],n,'<span class="sw" style="background:'+(DCOL[n]||"#888")+'"></span>'+esc(n),cnt[n]||0,2,false,false);});});});
      menu.innerHTML=h;menu.querySelectorAll("input[data-ind]").forEach(i=>i.indeterminate=true);face();};
    const apply=(names,on)=>{const set=new Set(names);let first=null;
      inputs().forEach(i=>{if(set.has(i.value)&&i.checked!==on){i.checked=on;if(!first)first=i;}});
      render();if(first)first.dispatchEvent(new Event("change",{bubbles:true}));};
    const close=()=>{menu.hidden=true;btn.setAttribute("aria-expanded","false");};
    btn.addEventListener("click",e=>{e.stopPropagation();menu.hidden=!menu.hidden;btn.setAttribute("aria-expanded",String(!menu.hidden));if(!menu.hidden)render();});
    menu.addEventListener("click",e=>{e.stopPropagation();const c=e.target.closest("[data-tropen]");
      if(c){const k=c.dataset.tropen;open.has(k)?open.delete(k):open.add(k);render();return;}
      const a=e.target.closest("[data-trall]");if(a)apply([...have],a.dataset.trall==="1");});
    menu.addEventListener("change",e=>{const i=e.target.closest("input[data-trnames]");if(!i)return;e.stopPropagation();apply(i.dataset.trnames.split("|"),i.checked);});
    document.addEventListener("click",e=>{if(!menu.hidden&&!wrap.contains(e.target))close();});
    document.addEventListener("keydown",e=>{if(e.key==="Escape"&&!menu.hidden){close();btn.focus();}});
    b.addEventListener("change",face); face();
  }
'''
CSS='''<style id="traitpop-css">
.tpsel{position:relative;display:inline-block;vertical-align:middle;margin:0 4px}
.tpsel .tpbtn{width:auto;min-width:150px;max-width:340px;min-height:34px;padding:5px 10px;font-size:14px}
.tpsel .trmenu{z-index:80;text-align:left;font-weight:400;font-size:13.5px;color:var(--ink)}
.tpsel .trmenu label{display:inline-flex;flex-direction:row;align-items:center;gap:6px;flex:1;margin:0;font:400 13.5px/1.4 var(--body);color:var(--ink)}
.tpsel .trmenu input{padding:0;margin:0;width:auto;min-width:0;font-size:inherit;border-radius:3px;background:revert;border:revert}
</style>
<!-- traitpop-css:end -->
'''
if 'function tpBox(id)' not in s:
    a='  function sel(id){\n    const s=q1("#"+id); if(!s||s.dataset.ts||s.options.length<10) return;'
    assert s.count(a)==1
    s=s.replace(a,JS+a)
    w='["pmqDisBox","pmgDisBox","pmiDisBox"].forEach(box);'
    assert s.count(w)==1
    s=s.replace(w,'["pmqDisBox","pmgDisBox","pmiDisBox"].forEach(tpBox);')
if 'id="traitpop-css"' not in s:
    a='<style id="figpdf-css">'
    assert s.count(a)==1
    s=s.replace(a,CSS+a)
open(p,'w',encoding='utf-8').write(s)
print(p,len(s.encode('utf-8')))
