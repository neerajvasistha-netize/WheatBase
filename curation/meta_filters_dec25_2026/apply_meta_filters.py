"""Meta-QTL, Meta-GWAS and Mega locus viewer: one filter row each with Trait/Character, Chromosome and a region (From/To, Mb).
Owner request 25 Dec 2026 16:55: "In menu of meta-QTL, Meta-GWAs and mega locus viewer, additional button of trait menu, chromosome menu and region interval is require".

Design
- Each tool has its OWN controls (ids pmq*/pmg*/pmi*); nothing is shared between them (owner's rule of 25 Dec, 13:27).
- Trait/Character: the existing grouped popup (tpBox) is moved into the row; behaviour unchanged (none ticked = all traits).
- Chromosome: Meta-QTL analyses that chromosome only (as before). Meta-GWAS and Mega locus viewer analyse all chromosomes and then show the chosen one,
  so Bonferroni and FDR statistics do not change with the view.
- Region: From/To in Mb on RefSeq v2.1, enabled once a chromosome is chosen; an empty box means no limit. It is a view on the results:
  Meta-QTL whose 95% CI overlaps the window; Meta-GWAS regions whose LD interval overlaps it; mega loci whose overlap interval overlaps it.
- The full results are kept (PMQ.all, PMG.all) for cross-links, the Mega locus viewer base and the assistant tool, so a view in one tool never changes another.
Idempotent. Run from the repo root: python3 -I curation/meta_filters_dec25_2026/apply_meta_filters.py"""
import sys
P="web/index.html"
h=open(P,encoding="utf-8").read()
if "/*meta-filters*/" in h:
    print("already applied");sys.exit(0)

def rep(old,new,count=1):
    global h
    n=h.count(old)
    assert n==count,(n,old[:90])
    h=h.replace(old,new)

# ---------- markup ----------
def fil(p,extra=""):
    return (f'<div class="filters mfil" id="{p}Fil"><div class="mselw"><span class="msl">Trait/Character</span><span id="{p}DisBox"></span></div>'
            f'<label for="{p}Chr">Chromosome<select id="{p}Chr"><option value="all">All 21</option></select></label>'
            f'<label for="{p}From">From (Mb)<input class="mb" type="number" id="{p}From" step="0.1" min="0" placeholder="start" disabled></label>'
            f'<label for="{p}To">To (Mb)<input class="mb" type="number" id="{p}To" step="0.1" min="0" placeholder="end" disabled></label></div>'
            f'<p class="small muted mfilnote" id="{p}FilHint"></p>')
# Meta-QTL
rep('<label>Chromosome<br><select id="pmqChr"><option value="all">All 21</option></select></label>\n      <label>Exclude intervals over (Mb)','<label>Exclude intervals over (Mb)')
rep('<div class="metaStamp small" data-m="pmq"></div>\n      <div class="row tform">','<div class="metaStamp small" data-m="pmq"></div>\n      '+fil("pmq")+'\n      <div class="row tform">')
rep('<div class="small" style="margin:4px 0"><b>Traits/Characters</b> (none ticked = all traits; tick traits to analyse only those): <span id="pmqDisBox"></span></div>\n','')
# Meta-GWAS
rep('<div class="metaStamp small" data-m="pmg"></div>\n      <div class="row tform">','<div class="metaStamp small" data-m="pmg"></div>\n      '+fil("pmg")+'\n      <div class="row tform">')
rep('<div class="small" style="margin:4px 0"><b>Traits/Characters</b> (none ticked = all traits; tick traits to analyse only those): <span id="pmgDisBox"></span></div>\n','')
# Mega locus viewer
rep('<div class="metaStamp small" data-m="pmi"></div>\n      <div class="small" style="margin:4px 0"><b>Traits/Characters</b> (none ticked = all traits; this choice is independent of the traits chosen in Meta-QTL and Meta-GWAS, which only change what those two tools show): <span id="pmiDisBox"></span></div>',
    '<div class="metaStamp small" data-m="pmi"></div>\n      '+fil("pmi"))

# ---------- helpers (before runPMQ) ----------
HELP='''/*meta-filters*/
/* Region filter shared by the three meta tools; each tool reads its own boxes (prefix pmq, pmg or pmi). Null when no chromosome is chosen. */
function metaReg(p){const s=$("#"+p+"Chr"),c=s?s.value:"all";if(!c||c==="all")return null;const fe=$("#"+p+"From"),te=$("#"+p+"To"),f=fe?fe.value.trim():"",t=te?te.value.trim():"";
  let a=f===""?0:+f,b=t===""?Infinity:+t;if(isNaN(a))a=0;if(isNaN(b))b=Infinity;if(a>b){const x=a;a=b;b=x;}return {c,from:a,to:b,on:f!==""||t!==""};}
function metaRegTxt(g){if(!g)return "";if(!g.on)return "chromosome "+g.c;const t=g.to===Infinity?null:g.to;return g.c+(t==null?" from "+g.from+" Mb":":"+g.from+"\\u2013"+t+" Mb");}
const metaRegOK=(g,c,lo,hi)=>!g||(c===g.c&&(!g.on||(hi>=g.from&&lo<=g.to)));
function metaFilUI(p){const s=$("#"+p+"Chr"),f=$("#"+p+"From"),t=$("#"+p+"To"),h=$("#"+p+"FilHint");if(!s||!f||!t)return;const on=s.value!=="all";f.disabled=t.disabled=!on;if(!on){f.value="";t.value="";}
  if(h)h.textContent=({pmq:"Meta-QTL: only the chosen chromosome is analysed; the region keeps the meta-QTL whose 95% CI overlaps it. Press Re-run to apply.",pmg:"Meta-GWAS: all chromosomes are analysed, so the statistics do not change; the table and plot show the chosen chromosome or region (LD interval overlaps it). Press Re-run to apply.",pmi:"Mega locus viewer: shows the mega loci on the chosen chromosome or region (overlap interval touches it). This choice is independent of Meta-QTL and Meta-GWAS."})[p]+(on?"":" Pick a chromosome to set a region (RefSeq v2.1, Mb).");}
function hookMetaFil(){["pmq","pmg","pmi"].forEach(p=>{const s=$("#"+p+"Chr");if(!s||s.dataset.mf)return;s.dataset.mf="1";if(s.options.length<2)CHRS.forEach(c=>s.insertAdjacentHTML("beforeend",`<option>${c}</option>`));
  metaFilUI(p);s.addEventListener("change",()=>{metaFilUI(p);if(p==="pmi")runPMI();});
  ["From","To"].forEach(k=>{const e=$("#"+p+k);if(!e)return;e.addEventListener("keydown",ev=>{if(ev.key==="Enter"){ev.preventDefault();if(p==="pmi")runPMI();else{const b=$("#"+p+"Go");if(b)b.click();}}});
    if(p==="pmi")e.addEventListener("input",()=>{clearTimeout(e._t);e._t=setTimeout(runPMI,350);});});});}
'''
rep('function runPMQ(cb,base){',HELP+'function runPMQ(cb,base){')
rep('o.chr=chrSel;const IN0=pmqInputs(o);','o.chr=chrSel;o.reg=base?null:(g=>g&&g.on?g:null)(metaReg("pmq"));const IN0=pmqInputs(o);')
rep('PMQ={res,o,IN};metaStamp("pmq");','const resAll=res.slice();if(o.reg)res.splice(0,res.length,...res.filter(m=>metaRegOK(o.reg,m.c,m.lo,m.hi)));PMQ={res,all:resAll,o,IN};metaStamp("pmq");')
rep('out.innerHTML=`<p class="small"><b>${res.length}</b> meta-QTL from ${IN.length.toLocaleString()}',
    'out.innerHTML=`${o.reg?`<p class="small"><b>Region filter:</b> ${res.length} of the ${resAll.length} meta-QTL on ${o.reg.c} have a 95% CI overlapping ${esc(metaRegTxt(o.reg))}. The counts below describe these ${res.length}.</p>`:""}<p class="small"><b>${res.length}</b> meta-QTL from ${IN.length.toLocaleString()}')

# ---------- Meta-GWAS ----------
rep('if(base){PMG_ALL={sig,o,thr};return;}PMG={sig,o,thr};metaStamp("pmg");',
    'if(base){PMG_ALL={sig,o,thr};return;}const sigAll=sig.slice(),rgG=metaReg("pmg");o.reg=rgG;if(rgG)sig.splice(0,sig.length,...sig.filter(s=>metaRegOK(rgG,s.c,s.ldLo,s.ldHi)));PMG={sig,all:sigAll,o,thr};metaStamp("pmg");')
rep('if(PMQ&&PMQ.res)PMQ.res.forEach((q,i)=>{q.mg=sig.filter(',
    'if(PMQ&&PMQ.all)PMQ.all.forEach(q=>{q.mg=sigAll.filter(g=>g.c===q.c&&g.ldHi>=q.lo&&g.ldLo<=q.hi).map(g=>g.id);});if(PMQ&&PMQ.res)PMQ.res.forEach((q,i)=>{q.mg=sigAll.filter(')
rep('s.mq=(QQ&&QQ.res?QQ.res.filter(m=>','s.mq=(QQ&&QQ.res?(QQ.all||QQ.res).filter(m=>')
rep('out.innerHTML=`<p class="small"><b>${sig.length}</b> meta-GWAS regions supported by at least',
    'out.innerHTML=`${o.reg?`<p class="small"><b>Region filter:</b> ${sig.length} of the ${sigAll.length} meta-GWAS regions are on ${o.reg.c}${o.reg.on?" with an LD interval overlapping "+esc(metaRegTxt(o.reg)):""}. The statistics (Bonferroni threshold, FDR q) were computed over all ${sigAll.length} regions and are not changed by this view.</p>`:""}<p class="small"><b>${sig.length}</b> meta-GWAS regions supported by at least')

# ---------- base reuse and assistant tool ----------
rep('if(gOK){PMG_ALL=PMG;','if(gOK){PMG_ALL=PMG.all?Object.assign({},PMG,{sig:PMG.all}):PMG;')
rep('if(qOK){PMQ_ALL=PMQ;','if(qOK){PMQ_ALL=PMQ.all?Object.assign({},PMQ,{res:PMQ.all}):PMQ;')
rep('meta_qtl:typeof PMQ!=="undefined"&&PMQ?ov(PMQ.res,"lo","hi")','meta_qtl:typeof PMQ!=="undefined"&&PMQ?ov(PMQ.all||PMQ.res,"lo","hi")')
rep('meta_gwas:typeof PMG!=="undefined"&&PMG?ov(PMG.sig,"ldLo","ldHi")','meta_gwas:typeof PMG!=="undefined"&&PMG?ov(PMG.all||PMG.sig,"ldLo","ldHi")')

# ---------- Mega locus viewer ----------
rep('PMI={L};metaStamp("pmi");const only=$("#pmiMulti")&&$("#pmiMulti").checked;const V=(only?L.filter(x=>x.multi):L).slice();',
    'PMI={L};metaStamp("pmi");const only=$("#pmiMulti")&&$("#pmiMulti").checked;const rgI=metaReg("pmi"),LF=rgI?L.filter(x=>metaRegOK(rgI,x.c,x.lo,x.hi)):L;const V=(only?LF.filter(x=>x.multi):LF).slice();')
rep('const nmd=L.filter(x=>x.multi).length,nkg=L.filter(x=>x.kg.length).length;','const nmd=LF.filter(x=>x.multi).length,nkg=LF.filter(x=>x.kg.length).length;')
rep('out.innerHTML=`<p class="small"><b>${L.length}</b> mega loci where',
    'out.innerHTML=`${rgI?`<p class="small"><b>Region filter:</b> ${LF.length} of the ${L.length} mega loci are on ${rgI.c}${rgI.on?" with an overlap interval touching "+esc(metaRegTxt(rgI)):""}.</p>`:""}<p class="small"><b>${LF.length}</b> mega loci where')

# ---------- wiring ----------
rep('hookPMQ();hookPMG();hookSG();','hookPMQ();hookPMG();hookMetaFil();hookSG();')

# ---------- css ----------
rep('<style id="traitpop-css">','<style id="metafil-css">\n.mfil{margin:8px 0 2px;align-items:flex-end;gap:10px 14px}.mfil .mselw{flex:0 1 auto;min-width:0}.mfil .mselw .msl{white-space:nowrap}.mfil label{flex:0 1 auto}.mfil select{min-width:110px}.mfil input.mb{width:96px}.mfil select,.mfil input.mb{height:42px;box-sizing:border-box}.mfil .tpsel .tpbtn{min-height:42px;height:42px}.mfil input:disabled{opacity:.55;cursor:not-allowed}.mfilnote{margin:2px 0 10px}\n</style>\n<style id="traitpop-css">')
open(P,"w",encoding="utf-8").write(h)
print("applied")
