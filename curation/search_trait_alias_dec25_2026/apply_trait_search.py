"""Search finds traits (owner report 25 Dec 2026: "fertility restore trait is not mentioned on atlas").
Cause: the header search and the Locus viewer search box matched only locus name, marker, note, source, citation, chromosome and class, never the
trait name, so "restorer", "fertility restoration" or "hybrid necrosis" returned 0 records although the traits are in the atlas.
Fix: (1) filtered(): a record also matches when every word of the query (3+ letters; words of 7+ letters compared by their first six letters, so
restoration / restorer / restore agree) occurs in its trait name or in the trait's synonyms (TALIAS: only standard abbreviations and wordings);
(2) the Contribute trait box uses the same matching; (3) labels say "trait".
Idempotent (marker /*trait-search*/). Run after apply_combobox.py:  python3 -I curation/search_trait_alias_dec25_2026/apply_trait_search.py"""
import sys
P="web/index.html"
h=open(P,encoding="utf-8").read()
def swap(h,old,new,n=1):
    assert h.count(old)==n,(old[:70],h.count(old))
    return h.replace(old,new)

done1="/*trait-search*/" in h
# 1. filtered()
if not done1: h=swap(h,'function filtered(){const q=$("#q").value.trim().toLowerCase()',
'''/*trait-search*/const TALIAS={"Restorer of fertility":"fertility restoration; fertility restorer; restoring fertility; restore fertility; Rf gene","Male sterility and cytoplasmic male sterility":"CMS; cytoplasmic male sterile; genic male sterility; GMS; male sterile","Male sterility":"GMS; genic male sterility; male sterile","Female sterility":"female sterile"};
const TSTEM=w=>w.length>=7?w.slice(0,6):w,THAY=new Map();
function traitHay(d){let v=THAY.get(d);if(v===undefined){v=(String(d||"")+" "+(TALIAS[d]||"")).toLowerCase();THAY.set(d,v);}return v;}
function traitMatch(q,d){const ts=String(q).toLowerCase().split(/[\\s,;]+/).filter(Boolean);if(!ts.length||ts.some(t=>t.length<3))return false;const hy=traitHay(d);return ts.every(t=>hy.includes(TSTEM(t)));}
function filtered(){const q=$("#q").value.trim().toLowerCase()''')
if not done1: h=swap(h,'if(q){const hay=[r.name,r.marker,r.note,r.source,srcShort(r.source),st.sources[r.source]?.citation,r.chr,r.cls].join(" ").toLowerCase();if(!hay.includes(q))return false;}return true;});}',
 'if(q){const hay=[r.name,r.marker,r.note,r.source,srcShort(r.source),st.sources[r.source]?.citation,r.chr,r.cls].join(" ").toLowerCase();if(!hay.includes(q)&&!traitMatch(q,r.disease))return false;}return true;});}')

# 2. combobox: same matching
if not done1: h=swap(h,'hit=t=>{const ts=toks(t),a=[],b=[];names.forEach(n=>{const m=" "+norm(n);if(!ts.every(x=>m.includes(x.trim())))return;(ts.every(x=>m.includes(" "+x))?a:b).push(n);});return a.concat(b);},',
 'stem=w=>w.length>=7?w.slice(0,6):w,al=(typeof TALIAS!=="undefined"&&TALIAS)||{},\n    hit=t=>{const ts=toks(t).map(stem),a=[],b=[];names.forEach(n=>{const m=" "+norm(n+" "+(al[n]||""));if(!ts.every(x=>m.includes(x)))return;(ts.every(x=>m.includes(" "+x))?a:b).push(n);});return a.concat(b);},')
if not done1: h=swap(h,'hl=(n,t)=>{const ts=t.split(/[\\s,;]+/).filter(Boolean).map(x=>x.replace(',
 'hl=(n,t)=>{const ts=t.split(/[\\s,;]+/).filter(Boolean).map(x=>stem(x)).map(x=>x.replace(')

# 3. labels
if not done1: h=swap(h,'<label for="q">Search name, marker, gene or source<input type="search" id="q" placeholder="e.g. Tsn1, 5B, Fhb1, AX-94">',
 '<label for="q">Search name, marker, gene, trait or source<input type="search" id="q" placeholder="e.g. Tsn1, Fhb1, AX-94, fertility restoration">')
# 4. a search that names a trait switches that trait on (the Locus viewer starts with Pigmentation only)
if "/*trait-search-on*/" not in h:
    h=swap(h,'const all=Object.values(st.reports).filter(qHit);const re=new RegExp(',
     'const all=Object.values(st.reports).filter(qHit);/*trait-search-on*/\n  if(!all.length){const tn=DIS.map(d=>d[0]).filter(n=>traitMatch(q,n));if(tn.length&&tn.length<=60){undo();$("#fChr").value="";$("#fFrom").value="";$("#fTo").value="";if(SEL){SEL.clear();window.WTM_clsSync&&window.WTM_clsSync();}st.dOn=new Set(tn);renderLegend();renderTable();\n    const rw0=$("#recWrap"),sb0=$("#showRec");if(rw0&&rw0.hidden){rw0.hidden=false;if(sb0){sb0.textContent="Hide records";sb0.setAttribute("aria-expanded","true");}}return;}}\n  const re=new RegExp(')
open(P,"w",encoding="utf-8").write(h)
print("applied")
