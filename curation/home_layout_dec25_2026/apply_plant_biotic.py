#!/usr/bin/env python3
"""Plant panel: add 'Biotic stress' as a ninth entry. Run after apply_home_layout.py (which draws its pill on the picture).
Biotic stress gathers every locus of a disease, pest, virus, bacterium or nematode class (the sections Biotroph, Hemibiotroph,
Necrotroph, Virus, Bacterium, Nematode, Insect). These loci stay under the plant part they affect, so the Biotic stress
count overlaps with the parts; the list note says so. Idempotent."""
import pathlib, sys

P = pathlib.Path(__file__).resolve().parents[2] / "web" / "index.html"
s = P.read_text(encoding="utf-8")
if 'id:"biotic"' in s:
    print("already applied"); sys.exit(0)

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:70], s.count(old))
    s = s.replace(old, new)

rep(''' {id:"stress",name:"Abiotic stress",col:"#3b86c4",blurb:"Tolerance to drought, heat, cold and frost, salinity and metal toxicity."},
''', ''' {id:"stress",name:"Abiotic stress",col:"#3b86c4",blurb:"Tolerance to drought, heat, cold and frost, salinity and metal toxicity."},
 {id:"biotic",name:"Biotic stress",col:"#b5452f",blurb:"Resistance to the diseases and pests of wheat, on any part of the plant: rusts, powdery mildew, blotches, Fusarium head blight, blast, bunts, smuts, take-all, bacterial and viral diseases, nematodes and insects. These loci are also counted under the plant part they affect."},
''')
rep('''function partOf(n){return memo[n]||(memo[n]=rule(n,(typeof LIFESTYLE!=="undefined"&&LIFESTYLE[n])||""));}''',
    '''function partOf(n){return memo[n]||(memo[n]=rule(n,(typeof LIFESTYLE!=="undefined"&&LIFESTYLE[n])||""));}
const BIO=new Set(["Biotroph","Hemibiotroph","Necrotroph","Virus","Bacterium","Nematode","Insect"]);
function isBio(n){return typeof LIFESTYLE!=="undefined"&&BIO.has(LIFESTYLE[n]);}''')
rep('''  Object.values(st.reports).forEach(r=>{const d=r.disease,o=P[partOf(d)];o.n++;o.tr[d]=(o.tr[d]||0)+1;
    if(mp.has(d)&&anchored(r,A)){const c=co(r,A).chr;o.drawn++;o.chr[c]=(o.chr[c]||0)+1;}});''',
    '''  Object.values(st.reports).forEach(r=>{const d=r.disease,os=[P[partOf(d)]];if(isBio(d))os.push(P.biotic);
    const ok=mp.has(d)&&anchored(r,A),c=ok?co(r,A).chr:null;
    os.forEach(o=>{o.n++;o.tr[d]=(o.tr[d]||0)+1;if(ok){o.drawn++;o.chr[c]=(o.chr[c]||0)+1;}});});''')
rep('so every locus is counted once.</p>`;}', 'so every locus is counted once. Biotic stress gathers the diseases and pests of all parts, so its loci are also counted under the part they affect.</p>`;}')
P.write_text(s, encoding="utf-8")
print("applied")
