import pandas as pd, json, re, os, sys
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'; f='/mnt/user-data/uploads/259337db-122_2020_3622_MOESM3_ESM.xlsx'
def lift(ch,s,e):
    res=R.L.lift(ch,s,e,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
    if 'start' in res: o['start'],o['end']=res['start'],res['end']
    return o
m=pd.read_excel(f,'Table S2',header=None,dtype=str).iloc[3:]
MAP=[(r[0],float(r[2]),int(r[3])/1e6) for _,r in m.iterrows() if str(r[1])=='4B' and str(r[3]).isdigit()]
reps=[]; base=dict(source="SX_GUAN2020",curation="owner-supplied ESM3 (Tables S2, S3, S8) of Guan et al. 2020 (TAG); Dec 2026")
for _,r in pd.read_excel(f,'Table S3',header=None,dtype=str).iloc[3:8].iterrows():
    a,b=[float(x) for x in re.findall(r'[\d.]+',r[6])]
    inside=[x for x in MAP if a<=x[1]<=b] or sorted(MAP,key=lambda x:min(abs(x[1]-a),abs(x[1]-b)))[:2]
    s,e=round(min(x[2] for x in inside),6),round(max(x[2] for x in inside),6)
    rec={"id":f"SX-G{len(reps)+1:04d}","name":r[1],"cls":"QTL","disease":"Yield and yield components","chr":"4B","start":s,"end":e,"peak":None,"ref":"RefSeq v1.0",
      "marker":f"{inside[0][0]}-{inside[-1][0]}","pve":r[5].replace('%','').strip(),"stat":f"LOD {r[3]}","grade":"B",**base,"evidence":f"Thousand grain weight (TGW); environments {r[2]}",
      "note":f"Stable QTL for thousand grain weight in the QTL cluster linked to Rht-B1 on 4B (Jingdong 6 x ND3338 population, NIL validation; Guan et al. 2020). CI {r[6]}; LOD {r[3]}; additive {r[4]} (positive: Jingdong 6 allele); R2 {r[5]}; environments {r[2]}. Physical interval from the paper's own map markers inside the CI (Table S2, RefSeq v1.0): {', '.join(x[0] for x in inside)}.",
      "asm":{"RefSeq v1.0":{"chr":"4B","flag":"as_reported","start":s,"end":e},"RefSeq v2.1":lift("4B",s,e)}}
    reps.append(rec)
for _,r in pd.read_excel(f,'Table S8',header=None,dtype=str).iloc[4:13].iterrows():
    s,e=int(r[1])/1e6,int(r[2])/1e6; tr=r[6]
    rec={"id":f"SX-G{len(reps)+1:04d}","name":r[0],"cls":"CG","disease":"Spike and grain morphology","chr":"4B","start":s,"end":e,"peak":None,"ref":"RefSeq v1.0","marker":"","pve":"","stat":"","grade":"C",**base,
      "evidence":f"Putative candidate gene in the 4B QTL cluster; rice orthologue {r[4]} ({r[5]}) affects {tr} ({r[7]})",
      "note":f"Putative candidate gene for the grain-weight QTL cluster linked to Rht-B1 (Guan et al. 2020, Table S8), chosen by its rice orthologue {r[4]} ({r[5]}), which affects {tr} in {r[7]} material. Position 4B {r[1]}-{r[2]} bp (RefSeq v1.0).",
      "asm":{"RefSeq v1.0":{"chr":"4B","flag":"as_reported","start":s,"end":e},"RefSeq v2.1":lift("4B",s,e)}}
    reps.append(rec)
src={"SX_GUAN2020":{"citation":"Guan P, Shen X, Mu Q, Wang Y, Wang X, Chen Y, Zhao Y, Chen X, Zhao A, Mao W, Guo Y, Xin M, Hu Z, Yao Y, Ni Z, Sun Q, Peng H (2020) Dissection and validation of a QTL cluster linked to Rht-B1 locus controlling grain weight in common wheat (Triticum aestivum L.) using near-isogenic lines. Theoretical and Applied Genetics 133:2639-2653. https://doi.org/10.1007/s00122-020-03622-z","url":"https://doi.org/10.1007/s00122-020-03622-z","short":"Guan et al. (2020)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx18.json','w'),ensure_ascii=False,separators=(',',':'))
for r in reps[:5]: print(r['name'],r['start'],r['end'],r['marker'])
