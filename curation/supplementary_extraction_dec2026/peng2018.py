import pandas as pd, json, re, os, sys
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
d=pd.read_excel('/mnt/user-data/uploads/ae7164d2-Data_Sheet_1_3.XLSX','Supplementary Table S4',header=None,dtype=str).iloc[2:]
reps=[]
for _,r in d.iterrows():
    c=[str(x).strip() if str(x)!='nan' else '' for x in r.tolist()]
    if not re.fullmatch(r'[1-7][ABD]',c[4]) or not c[5].isdigit(): continue
    mb=int(c[5])/1e6; ch=c[4]
    vals='; '.join(f"{k} {v}" for k,v in zip(['QTN effect','LOD score (P value for MLM)','r2 (%)','MAF'],c[6:10]) if v)
    gene=f" Gene in the region: {c[11]} {c[12]} {c[13]}".rstrip()+'.' if c[11] or c[12] else ''
    res=R.L.lift(ch,mb,mb,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
    if 'start' in res: o['peak']=res['start']
    reps.append({"id":f"SX-P{len(reps)+1:04d}","name":c[3],"cls":"QTN","disease":"Grain quality","chr":ch,"start":None,"end":None,"peak":mb,"ref":"RefSeq v1.0","marker":c[3],"pve":"","stat":"","source":"SX_PENG2018","grade":"B",
      "curation":"owner-supplied Data Sheet 1 (Supplementary Table S4) of Peng et al. 2018 (Front Plant Sci); Dec 2026","evidence":f"Free amino acid level: {c[1]} ({c[0]}); model {c[2]}",
      "note":f"QTN for free amino acid level ({c[1]}, metabolite {c[0]}) detected with {c[2]} among six multi-locus GWAS models (Peng et al. 2018). Position {ch} {c[5]} bp (taken as RefSeq v1.0). Values as given in the table ({vals}); the column order of the source table is not the same for every model, so check against the paper before reuse. Allele coded 1: {c[10]}.{gene}",
      "asm":{"RefSeq v1.0":{"chr":ch,"flag":"as_reported","peak":mb},"RefSeq v2.1":o}})
src={"SX_PENG2018":{"citation":"Peng Y, Liu H, Chen J, Shi T, Zhang C, Sun D, He Z, Hao Y, Chen W (2018) Genome-Wide Association Studies of Free Amino Acid Levels by Six Multi-Locus Models in Bread Wheat. Frontiers in Plant Science 9:1196. https://doi.org/10.3389/fpls.2018.01196","url":"https://doi.org/10.3389/fpls.2018.01196","short":"Peng et al. (2018)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx19.json','w'),ensure_ascii=False,separators=(',',':')); print(len(reps)); print(reps[-1]['note'][:400])
