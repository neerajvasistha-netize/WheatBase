"""Home: the 'Records by trait group' card also lists 'Records by type' (QTL, marker-trait associations, named genes, gene-model-only links),
counted live from st.reports, so the stretched card is filled with data and not left empty (owner, 25 Dec 2026: no empty space on the Home).
Idempotent (marker /*home-types*/). Run from the repo root after apply_home_balance.py: python3 -I curation/home_layout_dec25_2026/apply_home_types.py"""
import sys
P="web/index.html"
h=open(P,encoding="utf-8").read()
if "/*home-types*/" in h:
    print("already applied");sys.exit(0)
old='''`<div class="mgleg">${names.map(n=>`<div><em style="background:${cols[n]}"></em>${n}<b>${(cnt[n]||0).toLocaleString("en-US")}</b></div>`).join("")}</div>`;}'''
assert h.count(old)==1
new='''`<div class="mgleg">${names.map(n=>`<div><em style="background:${cols[n]}"></em>${n}<b>${(cnt[n]||0).toLocaleString("en-US")}</b></div>`).join("")}</div>`+
   /*home-types*/(()=>{const k={};all.forEach(r=>{k[r.cls]=(k[r.cls]||0)+1;});const s=(...a)=>a.reduce((t,c)=>t+(k[c]||0),0);
    const rows=[["QTL, meta-QTL and BSA regions",s("QTL","MQTL","BSA"),"#6b4e9e"],["Marker–trait associations (GWAS MTA, QTN)",s("MTA","QTN"),"#9a6b00"],["Named genes (cloned, designated, susceptibility)",s("CG","DG","SG"),"#1d6b45"],["Trait-linked gene models (ID only)",s("TG"),"#7d7a6a"]];
    return `<h4 class="mgsubh">Records by type</h4><div class="mgleg">${rows.map(([n,v,c])=>`<div><em style="background:${c}"></em>${n}<b>${v.toLocaleString("en-US")}</b></div>`).join("")}</div>`;})();}'''
h=h.replace(old,new,1)
css='.mgsubh{margin:16px 0 8px;font:700 12px/1.2 var(--display);text-transform:uppercase;letter-spacing:.04em;opacity:.8}\n.mgside>.mgres{flex:1 1 auto}\n'
j=h.index('</style>',h.index('<style id="plant-css">'))
h=h[:j]+css+h[j:]
open(P,"w",encoding="utf-8").write(h)
print("applied")
