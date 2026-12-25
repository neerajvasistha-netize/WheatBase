"""Meta-QTL, Meta-GWAS and Mega locus viewer: independent trait choices.
The Mega locus viewer used to read the Meta-QTL and Meta-GWAS results as displayed, so a trait chosen in either tool narrowed it too.
It now builds its own meta-QTL and meta-GWAS basis (same settings, all traits, all chromosomes) and filters it with its own trait choice only.
Run from the repository root:  python3 -I curation/meta_independent_dec25_2026/apply_meta_indep.py web/index.html   (idempotent)"""
import sys
path = sys.argv[1]
s = open(path, encoding="utf-8").read()
n = 0
def rep(old, new, count=1):
    global s, n
    if new in s:
        return
    assert s.count(old) == count, (old[:80], s.count(old))
    s = s.replace(old, new)
    n += 1

rep('let PMQ=null;', 'let PMQ=null,PMQ_ALL=null,PMQ_RUN=0;')
rep('let PMG=null;', 'let PMG=null,PMG_ALL=null;')
# runPMQ: base mode = every trait, every chromosome, no display
rep('function runPMQ(cb){const o=', 'function runPMQ(cb,base){const my=base?0:++PMQ_RUN;const o=')
rep('dis:new Set([...document.querySelectorAll(".pmqDis:checked")].map(e=>e.value)),basis:', 'dis:base?new Set():new Set([...document.querySelectorAll(".pmqDis:checked")].map(e=>e.value)),basis:')
rep('const chrSel=$("#pmqChr").value,out=$("#pmqOut");const IN0=pmqInputs(o);', 'const chrSel=base?"all":$("#pmqChr").value,out=base?document.createElement("div"):$("#pmqOut");o.chr=chrSel;const IN0=pmqInputs(o);')
rep('Too few loci with the current filters.</p>`;PMQ={res:[],o,IN};if(cb)cb();return;}', 'Too few loci with the current filters.</p>`;if(base)PMQ_ALL={res:[],o,IN};else PMQ={res:[],o,IN};if(cb)cb();return;}')
rep('const finish=()=>{pmqStats(res,IN);PMQ={res,o,IN};metaStamp("pmq");', 'const finish=()=>{if(!base&&my!==PMQ_RUN){if(cb)cb();return;}pmqStats(res,IN);if(base){PMQ_ALL={res,o,IN};if(cb)cb();return;}PMQ={res,o,IN};metaStamp("pmq");')
# a run that was overtaken by a newer one (Run pressed while an automatic run was still fitting) must not replace the newer result
# runPMG
rep('function runPMG(){const o=', 'function runPMG(base){const o=')
rep('dis:new Set([...document.querySelectorAll(".pmgDis:checked")].map(e=>e.value)),minS:', 'dis:base?new Set():new Set([...document.querySelectorAll(".pmgDis:checked")].map(e=>e.value)),minS:')
rep('method:$("#pmgMeth").value},out=$("#pmgOut");', 'method:$("#pmgMeth").value},out=base?document.createElement("div"):$("#pmgOut");const QQ=base?PMQ_ALL:PMQ;')
rep('PMG={sig:[],o,thr:0};metaStamp("pmg");return;}', 'if(base){PMG_ALL={sig:[],o,thr:0};return;}PMG={sig:[],o,thr:0};metaStamp("pmg");return;}')
rep('s.mq=(PMQ&&PMQ.res?PMQ.res.filter(', 's.mq=(QQ&&QQ.res?QQ.res.filter(')
rep('PMG={sig,o,thr};metaStamp("pmg");', 'if(base){PMG_ALL={sig,o,thr};return;}PMG={sig,o,thr};metaStamp("pmg");')
# runPMI reads its own basis
rep('if(!PMQ||!PMG){out.innerHTML=`<p class="small muted">Waiting for the meta-QTL and meta-GWAS results…</p>`;return;}', 'if(!PMQ_ALL||!PMG_ALL){out.innerHTML=`<p class="small muted">Waiting for the meta-QTL and meta-GWAS results…</p>`;return;}')
rep('for(const q of PMQ.res){for(const g of PMG.sig){', 'for(const q of PMQ_ALL.res){for(const g of PMG_ALL.sig){')
rep('g.mlp>=PMG.thr?1:0', 'g.mlp>=PMG_ALL.thr?1:0')
rep('a meta-QTL (${PMQ.res.length} in total) overlaps a meta-GWAS region (${PMG.sig.length} in total)', 'a meta-QTL (${PMQ_ALL.res.length} in total) overlaps a meta-GWAS region (${PMG_ALL.sig.length} in total), both made with all traits and the settings of the two tools above')
# callers build the basis first
rep('b.onclick=()=>runPMQ(()=>runPMI());}', 'b.onclick=()=>runPMQ(()=>pmiBase(runPMI));}')
rep('if(b)b.onclick=()=>{runPMG();runPMI();};', 'if(b)b.onclick=()=>{runPMG();pmiBase(runPMI);};')
rep('try{runPMG();runPMI();}catch(e){console.error(e);}', 'try{runPMG();pmiBase(runPMI);}catch(e){console.error(e);}')
# the basis builder
rep('/* ---- automatic re-analysis: rerun whenever', '''/* Mega locus viewer basis: the viewer has its own trait choice, so it is built from meta-QTL and meta-GWAS made with the settings of the two tools but with every trait (and every chromosome).
   A trait chosen in Meta-QTL or Meta-GWAS only changes what those two tools show. When those tools already use all traits their results are reused; otherwise the basis is computed once per set of settings. */
const PMI_BASE={q:null,g:null,busy:false,again:null};
function pmiSig(){const v=i=>($("#"+i)||{}).value,c=k=>[...document.querySelectorAll("."+k+":checked")].map(e=>e.value).join(",");
  return [c("pmqCls"),c("pmqBas"),c("pmgBas"),["pmqMaxLen","pmqWq","pmqWs","pmqCrit","pmqMinN","pmqMinS","pmgLdA","pmgLdB","pmgLdD","pmgMeth","pmgMinS"].map(v).join("|"),Object.keys(st.reports).length,DATAV].join("#");}
function pmiBase(cb){
  if(PMI_BASE.busy){PMI_BASE.again=cb;return;}
  const sg=pmiSig(),qOK=PMQ&&PMQ.o&&!PMQ.o.dis.size&&PMQ.o.chr==="all",gOK=PMG&&PMG.o&&!PMG.o.dis.size;
  if(gOK){PMG_ALL=PMG;PMI_BASE.g=null;}else if(!PMG_ALL||PMI_BASE.g!==sg){try{runPMG(true);PMI_BASE.g=sg;}catch(e){console.error(e);}}
  if(qOK){PMQ_ALL=PMQ;PMI_BASE.q=null;if(cb)cb();return;}
  if(PMQ_ALL&&PMI_BASE.q===sg){if(cb)cb();return;}
  PMI_BASE.busy=true;const out=$("#pmiOut");if(out)out.innerHTML='<p class="small muted">Preparing the all-trait meta-QTL and meta-GWAS for the Mega locus viewer…</p>';
  runPMQ(()=>{PMI_BASE.q=sg;PMI_BASE.busy=false;try{if(cb)cb();}catch(e){console.error(e);}const a=PMI_BASE.again;PMI_BASE.again=null;if(a)pmiBase(a);},true);}
/* ---- automatic re-analysis: rerun whenever''')
# pane text
rep('(none ticked = every trait in the meta-QTL and meta-GWAS results; this choice is independent of the two tools above)', '(none ticked = all traits; this choice is independent of the traits chosen in Meta-QTL and Meta-GWAS, which only change what those two tools show)')
open(path, "w", encoding="utf-8").write(s)
print("replacements made:", n)
