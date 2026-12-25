/* Home: wheat plant with hover panel. Each trait class is assigned to the plant part where it is mainly expressed or measured,
   so every locus is counted once. Rules: web/index.html, curation/home_plant_dec25_2026/README.md */
(function(){
const PARTS=[
 {id:"spike",name:"Spike (ear)",col:"#c58f2a",blurb:"Spike and spikelet architecture, awns, glumes, flowers and fertility, plus the diseases of the ear: Fusarium head blight, wheat blast, bunts, smuts and blossom midge."},
 {id:"grain",name:"Grain",col:"#b9732e",blurb:"Grain size, shape and weight, grain quality (protein, gluten, dough, flour, starch), grain minerals and pigments, dormancy, pre-harvest sprouting and seed germination."},
 {id:"leaf",name:"Leaves",col:"#4f9a3a",blurb:"Leaf and flag leaf shape, wax, senescence, chlorophyll and photosynthesis, and the leaf diseases: rusts, powdery mildew, blotches and leaf spots."},
 {id:"stem",name:"Stem and tillers",col:"#7a9a3e",blurb:"Plant height, internodes, peduncle, lodging and stem strength, tillering, stem reserves and elongation, stem rust, eyespot and stem-boring insects."},
 {id:"root",name:"Roots and crown",col:"#9c7a4a",blurb:"Root system architecture and nutrient uptake, soil stresses such as aluminium and waterlogging, crown and root diseases (take-all, crown rot), nematodes and soil-borne viruses."},
 {id:"time",name:"Flowering time and growth stages",col:"#e9a21d",blurb:"Heading, flowering and maturity dates, vernalization, photoperiod response and earliness per se."},
 {id:"stress",name:"Abiotic stress",col:"#3b86c4",blurb:"Tolerance to drought, heat, cold and frost, salinity and metal toxicity."},
 {id:"plant",name:"Whole plant",col:"#6b5aa8",blurb:"Traits of the whole plant or the canopy: grain yield, biomass, harvest index, vegetation indices, plant architecture, nutrient use efficiency, systemic viruses, insect pests and recombination."}
];
const PBY=Object.fromEntries(PARTS.map(p=>[p.id,p]));
const GCOL={A:"#d9a431",B:"#5b9a3c",D:"#3f82b5"};
const memo=Object.create(null);
function rule(n,s){
  const l=n.toLowerCase(),T=re=>re.test(l);
  switch(s){
   case "Necrotroph":case "Hemibiotroph":case "Biotroph":
     if(T(/snow mold/))return "plant";
     if(T(/^(fusarium head blight|exserohilum spike blight|wheat blast|common bunt|karnal bunt|dwarf bunt|loose smut)$/))return "spike";
     if(T(/^(stem rust|eyespot|sharp eyespot|cephalosporium stripe)$/))return "stem";
     if(T(/^(take-all|fusarium crown rot|fusarium seedling blight)$/))return "root";
     return "leaf";
   case "Virus":return T(/soil-borne|spindle streak|yellow mosaic/)?"root":"plant";
   case "Bacterium":return "leaf";
   case "Nematode":return "root";
   case "Insect":return T(/stem sawfly|hessian fly/)?"stem":T(/blossom midge/)?"spike":"plant";
   case "Abiotic":
     if(T(/\broot\b|aluminium|waterlogging/))return "root";
     if(T(/shoot height/))return "stem";
     if(T(/flag leaf/))return "leaf";
     if(T(/grain/))return "grain";
     return "stress";
   case "Phenology":
     if(T(/stem elongation/))return "stem";
     if(T(/germinat|seed|emergence|vitality|seedling vigour|grain filling/))return "grain";
     return "time";
   case "Agronomic":
     if(T(/stem and leaf/))return "plant";
     if(T(/pulvinus to spike|peduncle|internode|culm|\bstem\b|stemlet|straw|tiller|plant height|canopy height|lodging|bending|vascular bundle|center of gravity|centre of gravity|shoot height|shoot length|coleoptile|seedling height/))return "stem";
     if(T(/embryo lethality/))return "grain";
     if(T(/\bear\b|spike|\bawn|crossability|earhead/))return "spike";
     if(T(/\broot|rootlet/))return "root";
     if(T(/leaf|leaves|flag|glaucous|glaucosity|pubescence|rolling|senescence/))return "leaf";
     return "plant";
   case "Spike":return "spike";
   case "Grain":return "grain";
   case "Yield":return T(/water-soluble carbohydrate/)?"stem":T(/^grain /)?"grain":"plant";
   case "Quality":return T(/^(acid detergent lignin|neutral detergent fiber|metabolizable energy|in vitro organic matter digestibility)$/)?"stem":"grain";
   case "Pigmentation":return T(/glume|awn colour/)?"spike":T(/coleoptile|culm|auricle/)?"stem":T(/^anthocyanin accumulation$/)?"plant":"grain";
   case "Micronutrient":return T(/root/)?"root":T(/straw/)?"stem":T(/^(shoot|total)/)?"plant":"grain";
   case "Macronutrient":return T(/^grain/)?"grain":T(/flag leaf/)?"leaf":T(/straw/)?"stem":T(/root/)?"root":"plant";
   case "Use efficiency":return T(/root/)?"root":T(/^grain/)?"grain":"plant";
   case "Root":return "root";
   case "Physiology":return T(/stem reserve/)?"stem":T(/microbe/)?"root":T(/canopy|vegetation|normalized|radiation|isotope|shoot|proline/)?"plant":"leaf";
   case "Hybridization":return T(/hybrid necrosis/)?"plant":"spike";
  }
  return "plant";
}
function partOf(n){return memo[n]||(memo[n]=rule(n,(typeof LIFESTYLE!=="undefined"&&LIFESTYLE[n])||""));}
window.plantPartOf=partOf;
const fmt=n=>Number(n).toLocaleString("en-US");
let PS=null,CUR=null,SELP=null,HOT=null;
function stats(){
  if(PS&&PS.asm===st.asm)return PS;
  const A=st.asm,mp=new Set(mapNames()),P={};
  PARTS.forEach(p=>P[p.id]={n:0,drawn:0,tr:{},chr:{},names:[]});
  Object.values(st.reports).forEach(r=>{const d=r.disease,o=P[partOf(d)];o.n++;o.tr[d]=(o.tr[d]||0)+1;
    if(mp.has(d)&&anchored(r,A)){const c=co(r,A).chr;o.drawn++;o.chr[c]=(o.chr[c]||0)+1;}});
  PARTS.forEach(p=>{P[p.id].names=Object.keys(P[p.id].tr).filter(n=>mp.has(n));});
  PS={asm:A,P};return PS;}
function chart(o){
  const mx=Math.max(1,...CHRS.map(c=>o.chr[c]||0));let b="",lab="";
  CHRS.forEach((c,i)=>{const g=+c[0]-1,k="ABD".indexOf(c[1]),x=g*48+k*13+2,v=o.chr[c]||0,h=v?Math.max(2,Math.round(v/mx*50)):0;
    b+=`<g><title>${c}: ${fmt(v)} loci</title><rect x="${x}" y="${56-h}" width="11" height="${h}" rx="2" fill="${GCOL[c[1]]}"/><rect x="${x}" y="6" width="11" height="52" fill="transparent"/></g>`;
    if(k===1)lab+=`<text x="${g*48+19.5}" y="72" text-anchor="middle">${c[0]}</text>`;});
  return `<svg class="pi-chr" viewBox="0 0 336 76" role="img" aria-label="Number of loci on each chromosome"><line x1="0" x2="336" y1="57" y2="57" stroke="currentColor" opacity=".25"/>${b}${lab}</svg>`;}
function cardHTML(id){
  const S=stats(),o=S.P[id],p=PBY[id],tr=Object.entries(o.tr).sort((a,b)=>b[1]-a[1]),top=tr.slice(0,8),mx=top.length?top[0][1]:1;
  const rows=top.map(([n,c])=>`<li><span class="sw" style="background:${DCOL[n]||"#888"}"></span><span class="nm" title="${esc(n)}">${esc(n)}</span><span class="bar"><i style="width:${Math.max(3,c/mx*100).toFixed(1)}%;background:${p.col}"></i></span><b>${fmt(c)}</b></li>`).join("");
  const sel=SELP===id;
  return `<div class="pi-top"><button type="button" class="cnlink pi-back" style="padding:0">\u2190 all plant parts</button></div>
  <h3 class="pi-title"><span class="dot" style="background:${p.col}"></span>${esc(p.name)}</h3>
  <p class="pi-blurb">${esc(p.blurb)}</p>
  <div class="pi-nums"><div><b>${fmt(o.n)}</b><span>loci</span></div><div><b>${fmt(tr.length)}</b><span>traits</span></div><div><b>${fmt(o.drawn)}</b><span>with a position</span></div></div>
  <div class="pi-sub">Main traits</div><ul class="pi-tr">${rows||'<li class="muted">No loci yet</li>'}</ul>
  ${tr.length>8?`<p class="small muted" style="margin:2px 0 0">and ${fmt(tr.length-8)} more traits</p>`:""}
  <div class="pi-sub">Where they lie <span class="muted small">(homoeologous groups 1 to 7, ${esc(S.asm)})</span></div>${chart(o)}
  <div class="pi-leg"><span><i style="background:${GCOL.A}"></i>A genome</span><span><i style="background:${GCOL.B}"></i>B genome</span><span><i style="background:${GCOL.D}"></i>D genome</span></div>
  <button type="button" class="btn primary pi-go" data-part="${id}"${o.names.length?"":" disabled"}>${sel?"Shown in the Locus viewer \u2713":"Show these loci in the Locus viewer"}</button>`;}
function listHTML(){
  const S=stats(),mx=Math.max(1,...PARTS.map(p=>S.P[p.id].n));
  return `<p class="pi-hint">Hover a part of the plant to see the loci linked to it. Click a part to open its loci in the Locus viewer (genome view and records).</p><ul class="pi-list">`+
    PARTS.map(p=>`<li><button type="button" class="pi-row${SELP===p.id?" sel":""}" data-part="${p.id}"><span class="dot" style="background:${p.col}"></span><span class="nm">${esc(p.name)}</span><span class="bar"><i style="width:${Math.max(2,S.P[p.id].n/mx*100).toFixed(1)}%;background:${p.col}"></i></span><b>${fmt(S.P[p.id].n)}</b></button></li>`).join("")+
    `</ul><p class="small muted pi-note">Each trait is assigned to the plant part where it is mainly expressed or measured, so every locus is counted once.</p>`;}
function render(){const el=document.getElementById("plantInfo");if(!el)return;try{el.innerHTML=CUR?cardHTML(CUR):listHTML();}catch(e){el.innerHTML='<p class="muted small">The plant-part summary could not be drawn.</p>';}}
function hot(id){
  const svg=document.getElementById("plantSvg");if(!svg||HOT===id)return;HOT=id;svg.classList.toggle("hot",!!id);
  svg.querySelectorAll(".part").forEach(e=>e.classList.toggle("hot",!!id&&e.dataset.part===id));}
function show(id){if(CUR===id)return;CUR=id;render();}
function apply(id){
  const S=stats(),names=S.P[id].names;if(!names.length)return;
  ["#q","#fChr","#fFrom","#fTo"].forEach(s=>{const e=document.querySelector(s);if(e)e.value="";});
  if(window.WTM_clsSel){window.WTM_clsSel.clear();window.WTM_clsSync&&window.WTM_clsSync();}
  st.dOn=new Set(names);renderLegend();renderTable();
  if(location.hash!=="#locus")location.hash="#locus";
  setTimeout(()=>{window.scrollTo(0,0);},60);}
function pick(id){show(id);apply(id);}
function same(a,b){if(a.length!==b.size)return false;for(const n of a)if(!b.has(n))return false;return true;}
window.plantSync=function(){
  if(!PS)return;let s=null;PARTS.forEach(p=>{const n=PS.P[p.id].names;if(n.length&&same(n,st.dOn))s=p.id;});
  if(s===SELP)return;SELP=s;
  document.querySelectorAll("#plantSvg .part").forEach(e=>e.classList.toggle("sel",!!s&&e.dataset.part===s));render();};
window.plantReset=function(){PS=null;if(document.getElementById("plantInfo"))setTimeout(()=>{try{render();}catch(e){}},0);};
function init(){
  const svg=document.getElementById("plantSvg"),info=document.getElementById("plantInfo");if(!svg||!info)return;
  svg.addEventListener("pointerover",e=>{const p=e.target.closest(".part");if(p){hot(p.dataset.part);show(p.dataset.part);}});
  svg.addEventListener("pointerleave",()=>hot(null));
  svg.addEventListener("click",e=>{const p=e.target.closest(".part");if(p)pick(p.dataset.part);});
  svg.addEventListener("focusin",e=>{const p=e.target.closest(".part");if(p){hot(p.dataset.part);show(p.dataset.part);}});
  svg.addEventListener("focusout",()=>hot(null));
  svg.addEventListener("keydown",e=>{if(e.key!=="Enter"&&e.key!==" ")return;const p=e.target.closest(".part");if(p){e.preventDefault();pick(p.dataset.part);}});
  info.addEventListener("click",e=>{const g=e.target.closest(".pi-go"),r=e.target.closest(".pi-row"),b=e.target.closest(".pi-back");
    if(g)apply(g.dataset.part);else if(r)pick(r.dataset.part);else if(b){CUR=null;hot(null);render();}});
  info.addEventListener("pointerover",e=>{const r=e.target.closest(".pi-row");if(r)hot(r.dataset.part);});
  info.addEventListener("pointerleave",()=>hot(null));
  let tries=0;const go=()=>{if(Object.keys(st.reports).length>0){render();try{window.plantSync();}catch(e){}}else if(tries++<60)setTimeout(go,400);};setTimeout(go,60);}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
