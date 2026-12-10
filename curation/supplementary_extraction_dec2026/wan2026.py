import pandas as pd, json, re
W='/home/claude/wheatnhr-atlas/web/'
d=pd.read_excel('/tmp/wan/Supplementary Tables.xlsx','Table S2',header=None,dtype=str).iloc[3:]
reps=[];tr=None;q=None
for _,r in d.iterrows():
    c=[str(x).strip() if str(x)!='nan' else '' for x in r.tolist()]
    if c[0] and not c[0][0].islower() and len(c[0])<6: tr=c[0]
    if c[1]: q=c[1]
    if not c[2] or not q: continue
    m=re.search(r'([1-7][ABD])',c[3]); ch=m.group(1)
    full='plant height' if tr=='PH' else f"length of internode {tr[2:]} ({tr})"
    rec={"id":f"SX-W{len(reps)+1:04d}","name":q,"cls":"QTL","disease":"Plant height","chr":ch,"start":None,"end":None,"peak":None,"ref":"RefSeq v2.1","marker":"","pve":str(round(float(c[7])*100,2)),"stat":f"LOD {c[5][:6]}",
      "source":"SX_WAN2026","grade":"B","curation":"owner-supplied Supplementary Table S2 of Wan et al. 2026 (Genes); Dec 2026","evidence":f"{'Plant height (PH)' if tr=='PH' else 'Internode length '+tr}; environment {c[2]}",
      "note":f"QTL for {full} in the BN4199/ZYM2 RIL population, environment {c[2]} (Wan et al. 2026). Position {c[4]} cM on {c[3]}; genetic interval {c[8]} cM; physical interval {c[9]} Mb (IWGSC RefSeq v2.1, as stated in the table); LOD {c[5][:6]}; additive {c[6]} (positive: ZYM2 allele increases); R2 {c[7][:6]} (as a fraction, PVE {round(float(c[7])*100,2)}%)."}
    p=re.findall(r'[\d.]+',c[9])
    if len(p)==2:
        s,e=sorted(map(float,p)); rec.update(start=s,end=e); rec['asm']={'RefSeq v2.1':{'chr':ch,'flag':'as_reported','start':s,'end':e}}
    else: rec['grade']='D'
    reps.append(rec)
src={"SX_WAN2026":{"citation":"Wan Z, Ge S, Li M, Wang X, Cui D, Chi Q, Li B, Xu H, Lu J, Jiao Z, Wei W, Guan P (2026) Identification of QTL and Candidate Genes Controlling Plant Height and Internode Length in a Newly Characterized Bread Wheat Recombinant Inbred Population. Genes 17(5):567. https://doi.org/10.3390/genes17050567","url":"https://doi.org/10.3390/genes17050567","short":"Wan et al. (2026)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx25.json','w'),ensure_ascii=False,separators=(',',':')); print(len(reps),sum(r['grade']=='D' for r in reps)); print(reps[1]['note'])
