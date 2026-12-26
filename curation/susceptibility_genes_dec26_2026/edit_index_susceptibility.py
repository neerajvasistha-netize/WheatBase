"""index.html edits for the split into 'Sensitivity genes' (class SG, Tsn1/Snn/Tsc effector sensitivity) and the new 'Susceptibility related genes' (class SU) in the Major genes explorer.
Every replacement is asserted to match the expected number of times. Run from the repository root: python3 -I curation/susceptibility_genes_dec26_2026/edit_index_susceptibility.py"""
import os,sys
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); P=os.path.join(ROOT,'web','index.html')
h=open(P,encoding='utf-8').read()
def rep(a,b,n=1):
    global h
    assert h.count(a)==n,(h.count(a),a[:90])
    h=h.replace(a,b)
# ---- explorer intro
rep('(designated, cloned and susceptibility genes for disease resistance, plant height,','(designated, cloned, sensitivity and susceptibility related genes for disease resistance, plant height,')
rep('Below: susceptibility genes, wild / alien-origin loci, bread wheat-origin genes and the major R genes catalogue.','Below: sensitivity genes, susceptibility related genes, wild / alien-origin loci, bread wheat-origin genes and the major R genes catalogue.')
# ---- the old section becomes Sensitivity genes; the new section follows it
OLDP=('<h3 style="font-size:15px;margin:14px 0 4px">Susceptibility and effector-sensitivity genes</h3><p class="small muted">Susceptibility and effector-sensitivity genes (Tsn1, the Snn and Tsc series, Sb genes): the loci whose loss gives resistance, with their sub-genome copies and the published evidence behind each one.</p>\n'
      '      <div class="row tform"><button class="btn primary" id="sgGo" type="button">List susceptibility genes</button></div><div id="sgOut"></div></div>\n')
NEWP=('<h3 style="font-size:15px;margin:14px 0 4px">Sensitivity genes</h3><p class="small muted">Effector (toxin) sensitivity genes (Tsn1, the Snn and Tsc series): host genes that make the plant sensitive to a necrotrophic effector, so that loss of the gene gives insensitivity and resistance. Their sub-genome copies and the published evidence behind each one are given. Genes that the pathogen needs for infection (MLO, TaCIPK14, TaSTP13) are in the next section, Susceptibility related genes.</p>\n'
      '      <div class="row tform"><button class="btn primary" id="sgGo" type="button">List sensitivity genes</button></div><div id="sgOut"></div></div>\n'
      '    <div class="tpane" id="tp-susgene" style="display:none"><h3 style="font-size:15px;margin:14px 0 4px">Susceptibility related genes</h3><p class="small muted">Susceptibility (S) genes and other host genes that help a pathogen to infect, for example MLO, TaCIPK14 and TaSTP13: loss of function or knockdown raises resistance. These are different from the sensitivity genes above, which make the plant sensitive to a pathogen effector (toxin). Genes are grouped across their sub-genome copies, with the published evidence behind each one.</p>\n'
      '      <div class="row tform"><button class="btn primary" id="susGo" type="button">List susceptibility related genes</button></div><div id="susOut"></div></div>\n')
rep(OLDP,NEWP)
# ---- sensitivity genes list text and file name
rep('<b>${rows.length}</b> susceptibility / effector-sensitivity genes from ${recs.length} atlas records. Knocking out or disrupting such a gene can give resistance, so these are the usual targets for induced mutation or gene editing.',
    '<b>${rows.length}</b> effector-sensitivity genes from ${recs.length} atlas records. Knocking out or disrupting such a gene gives insensitivity to the effector and so resistance to the disease it causes, so these are usual targets for induced mutation or gene editing.')
rep('saveText("WheatBase_susceptibility_genes.csv"','saveText("WheatBase_sensitivity_genes.csv"')
rep('/* ---- Susceptibility / effector-sensitivity genes: evidence panel and homoeolog copies ---- */','/* ---- Sensitivity (effector-sensitivity) genes: evidence panel and homoeolog copies ---- */')
# ---- class names and class sets
rep('SG:"Susceptibility / effector-sensitivity gene",DG:"Designated (catalogued) gene"','SG:"Sensitivity gene (effector / toxin)",SU:"Susceptibility related gene",DG:"Designated (catalogued) gene"')
rep('["SG","Susceptibility / effector-sensitivity gene"],["DG","Designated (catalogued) gene"]','["SG","Sensitivity gene (effector / toxin)"],["SU","Susceptibility related gene"],["DG","Designated (catalogued) gene"]')
rep('const CLASSES=["CG","SG","DG","TG",','const CLASSES=["CG","SG","SU","DG","TG",')
rep('["Named genes (cloned, designated, susceptibility)",s("CG","DG","SG"),"#1d6b45"]','["Named genes (cloned, designated, sensitivity, susceptibility related)",s("CG","DG","SG","SU"),"#1d6b45"]')
rep('{CG:"gene",DG:"gene",SG:"gene",TG:"gene"}','{CG:"gene",DG:"gene",SG:"gene",SU:"gene",TG:"gene"}')
rep('(r.cls==="DG"||r.cls==="CG"||r.cls==="SG")&&physBasis(r)','(r.cls==="DG"||r.cls==="CG"||r.cls==="SG"||r.cls==="SU")&&physBasis(r)')
rep('const isG=["DG","CG","SG"].includes(p.r.cls)','const isG=["DG","CG","SG","SU"].includes(p.r.cls)')
rep('const GC=new Set(["DG","CG","SG"]);','const GC=new Set(["DG","CG","SG","SU"]);')
rep('SG:"susceptibility gene",DG:"designated gene"','SG:"sensitivity gene",SU:"susceptibility related gene",DG:"designated gene"')
rep(r'[/\bsusceptib\w*|\bsensitivity/,"SG"]',r'[/\bsensitiv\w*/,"SG"],[/\bsusceptib\w*/,"SU"]')
rep('if(!P.cls.size&&gene)["CG","DG","SG"].forEach','if(!P.cls.size&&gene)["CG","DG","SG","SU"].forEach')
rep('.every(c=>c==="CG"||c==="DG"||c==="SG");','.every(c=>c==="CG"||c==="DG"||c==="SG"||c==="SU");')
rep('var GENEC={DG:1,CG:1,SG:1};','var GENEC={DG:1,CG:1,SG:1,SU:1};')
rep('cls:{type:"string",description:"QTL, MTA, QTN, DG (designated gene), CG (cloned gene), SG (susceptibility gene)"}','cls:{type:"string",description:"QTL, MTA, QTN, DG (designated gene), CG (cloned gene), SG (sensitivity gene), SU (susceptibility related gene)"}')
# ---- descriptive texts
rep('a cloned gene (CG), susceptibility or effector-sensitivity gene (SG), designated gene (DG)','a cloned gene (CG), effector-sensitivity gene (SG), susceptibility related gene (SU), designated gene (DG)')
rep('MTAs, QTNs, designated, cloned and susceptibility genes) for ${DISN().length} diseases','MTAs, QTNs, designated, cloned, sensitivity and susceptibility related genes) for ${DISN().length} diseases')
rep('named genes per chromosome, their species of origin, susceptibility genes, wild-origin loci and the R gene catalogue.','named genes per chromosome, their species of origin, sensitivity genes, susceptibility related genes, wild-origin loci and the R gene catalogue.')
rep('Named genes of every trait (designated, cloned and susceptibility genes) that come from bread wheat','Named genes of every trait (designated, cloned, sensitivity and susceptibility related genes) that come from bread wheat')
rep('(designated, cloned, susceptibility)','(designated, cloned, sensitivity, susceptibility related)',3)
# ---- tool group, sort headers, hooks
rep('sgene:["mgeviz","sgene","wild","bwgenes","rgenes"]','sgene:["mgeviz","sgene","susgene","wild","bwgenes","rgenes"]')
rep('const SEL="#tp-mgeviz,#tp-sgene,#tp-wild,','const SEL="#tp-mgeviz,#tp-sgene,#tp-susgene,#tp-wild,')
rep('function hookSG(){const b=$("#sgGo");if(b)b.onclick=runSG;','function hookSG(){const b=$("#sgGo");if(b)b.onclick=runSG;const su=$("#susGo");if(su)su.onclick=runSU;')
# ---- the new section code
SU_JS=r'''/* ---- Susceptibility related genes (S genes): loss of function or knockdown raises resistance. Different from effector-sensitivity genes (SG). ---- */
function suBase(n){const s=String(n).replace(/\s*\(.*$/,"").trim();return s.replace(/[-\s]?(?:[ABD]1|4[ABD])$/,"");}
function suStatus(L){const t=L.map(r=>(r.evidence||"")+" "+(r.note||"")).join(" ");
  if(/CRISPR|TALEN|TILLING|targeted deletion|knock-?out/i.test(t))return ["Loss-of-function mutant is resistant","#1b7a4b"];
  if(/knock-?down|silenc|RNAi|VIGS/i.test(t))return ["Knockdown reduces susceptibility","#b8860b"];
  return ["Reported","#6b7280"];}
let SUR=null;
function runSU(){const out=$("#susOut");if(!out)return;const recs=Object.values(st.reports).filter(r=>r.cls==="SU");
  if(!recs.length){out.innerHTML=`<p class="small muted">No susceptibility related gene records are loaded yet.</p>`;return;}
  const by=new Map();for(const r of recs){const b=suBase(r.name),k=b.toLowerCase();if(!by.has(k))by.set(k,{k:b,L:[]});by.get(k).L.push(r);}
  const rows=[...by.values()].map(o=>({k:o.k,L:o.L,chr:[...new Set(o.L.map(r=>r.chr))].sort(),dis:[...new Set(o.L.map(r=>r.disease))],st:suStatus(o.L),src:[...new Set(o.L.map(r=>srcShort(r.source)))]})).sort((a,b)=>a.k.localeCompare(b.k));
  out.innerHTML=`<p class="small"><b>${rows.length}</b> susceptibility related genes from ${recs.length} atlas records, grouped over their sub-genome copies. Disrupting such a gene (or lowering its expression) raises resistance, so these are targets for gene editing, TILLING and other induced mutation. <button class="btn" id="susCsv" type="button">Save (CSV)</button></p>
  <div class="tscroll"><table class="tbl"><thead><tr><th>Gene name</th><th>Disease/Trait</th><th>Chr (copies)</th><th>Evidence</th><th>Records</th><th>Source</th><th></th></tr></thead><tbody>
  ${rows.map((r,i)=>`<tr><td><b>${esc(r.k)}</b></td><td class="small">${r.dis.map(d=>`<span class="dchip"><span class="sw" style="background:${DCOL[d]||"#888"}"></span>${esc(d)}</span>`).join(" ")}</td><td>${esc(r.chr.join(", "))}</td><td class="small"><span style="color:${r.st[1]}">●</span> ${esc(r.st[0])}</td><td class="num">${r.L.length}</td><td class="small">${esc(r.src.join("; "))}</td><td><button class="btn suView" data-i="${i}" type="button">Details</button></td></tr>`).join("")}</tbody></table></div><div id="suDetail"></div>
  <p class="small muted">Genes are grouped by name over their A, B and D copies. Evidence is taken from the source papers of each record; verify against the paper before acting on it. Records without a RefSeq coordinate are placed on their chromosome only.</p>`;
  SUR=rows;out.querySelectorAll(".suView").forEach(b=>b.onclick=()=>suView(+b.dataset.i));
  $("#susCsv").onclick=()=>saveText("WheatBase_susceptibility_related_genes.csv",toCSV([["gene","disease_trait","chromosomes","evidence_level","atlas_records","sources"]].concat(rows.map(r=>[r.k,r.dis.join("; "),r.chr.join("; "),r.st[0],r.L.map(q=>q.name).join("; "),r.src.join("; ")]))));}
function suView(i){const r=SUR[i],el=$("#suDetail");
  el.innerHTML=`<div class="panel" style="margin-top:12px"><h3 style="margin-top:0">${esc(r.k)} <span class="small muted">· ${esc(r.dis.join(", "))}</span></h3>
  <h4 style="margin-bottom:4px">Published evidence in the atlas</h4>
  <table class="tbl"><thead><tr><th>Record</th><th>Disease/Trait</th><th>Chr</th><th>Grade</th><th>What the paper reports</th><th>Source</th></tr></thead><tbody>
  ${r.L.map(q=>`<tr><td><a href="#" class="rlink" data-rid="${esc(q.id)}">${esc(q.name)}</a></td><td class="small">${esc(q.disease)}</td><td>${esc(q.chr)}</td><td><span class="pill g-${esc(q.grade)}">${esc(q.grade)}</span></td><td class="small">${esc((q.evidence||q.note||"").slice(0,300))}</td><td class="small">${srcLink(q.source)}</td></tr>`).join("")}</tbody></table></div>`;
  el.querySelectorAll(".rlink").forEach(a=>a.onclick=e=>{e.preventDefault();renderDrawer(a.dataset.rid);});
  el.scrollIntoView({behavior:"smooth",block:"start"});}
'''
rep('function runHomo(){',SU_JS+'function runHomo(){')
open(P,'w',encoding='utf-8').write(h)
print('index.html edited',len(h))
