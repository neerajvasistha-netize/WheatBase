import pandas as pd, json, re, os, sys
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026')
W='/home/claude/wheatnhr-atlas/web/'; f='/mnt/user-data/uploads/09151e2d-122_2026_5247_MOESM1_ESM.xlsx'
T={'Supplementary Table S4':('grain yield','GY','Yield and yield components'),'Supplementary Table S5':('heading date','HD','Phenology'),'Supplementary Table S6':('plant height','PH','Plant height'),'Supplementary Table S7':('leaf rust','LR','Leaf rust')}
reps=[]
for s,(full,ab,cat) in T.items():
    d=pd.read_excel(f,s,header=None,dtype=str)
    tests=[]; cur=None
    for j in range(3,d.shape[1]):
        h=str(d.iloc[2,j]); cur=h if h!='nan' else cur; tests.append((j,cur,str(d.iloc[3,j])))
    for _,r in d.iloc[4:].iterrows():
        c=[str(x).strip() for x in r.tolist()]
        if not re.fullmatch(r'[1-7][ABD]',c[1]) or not c[2].isdigit(): continue
        parts={}
        for j,t,k in tests:
            if c[j]!='nan': parts.setdefault(t,{})[k]=c[j]
        def fmt(v):
            try: return f"{float(v):.3g}"
            except: return v
        txt='; '.join(f"{t}: "+', '.join(f"{k} {fmt(v)}" for k,v in kv.items()) for t,kv in parts.items())
        mb=int(c[2])/1e6
        reps.append({"id":f"SX-ZP{len(reps)+1:04d}","name":c[0],"cls":"MTA","disease":cat,"chr":c[1],"start":None,"end":None,"peak":mb,"ref":"RefSeq v2.1","marker":c[0],"pve":"","stat":"",
          "source":"SX_004","grade":"B","curation":"owner-supplied ESM1 (Supplementary Tables S4-S7) of Zapata et al. 2026 (TAG); Dec 2026","evidence":f"Heterosis/dominance of {full} ({ab}): heterotic (hQTL) and dominance (dQTL) association",
          "note":f"Heterotic (hQTL) or dominance (dQTL) association for {full} ({ab}) in the central European multi-parental hybrid wheat population (Zapata et al. 2026, {s.replace('Supplementary ','')}). Position {c[1]} {c[2]} bp (IWGSC RefSeq v2.1, as stated in the table). Raw P-value and PVE per series and test: {txt}.",
          "asm":{"RefSeq v2.1":{"chr":c[1],"flag":"as_reported","peak":mb}}})
json.dump({"reports":reps,"sources":{}},open(W+'seed_sx20.json','w'),ensure_ascii=False,separators=(',',':'))
import collections; print(len(reps),collections.Counter(r['disease'] for r in reps)); print(reps[0]['note'])
