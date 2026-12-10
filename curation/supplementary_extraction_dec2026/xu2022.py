import pandas as pd, json, os, sys, re
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
d=pd.read_excel('/mnt/user-data/uploads/6661a9cc-Table_1.XLSX','Sheet3',header=None,dtype=str).iloc[3:]
envs=['IHC','17-OHC','18-OHC','19-OHC']; reps=[]
for _,r in d.iterrows():
    m=re.match(r'\s*([1-7][ABD])\s*,\s*([\d.]+)(?:\s*-\s*([\d.]+))?',str(r[0]))
    if not m: continue
    ch=m.group(1); s=float(m.group(2)); e=float(m.group(3)) if m.group(3) else None
    det=[f"{envs[j]}: {r[j+1]} SNP(s)" for j in range(4) if str(r[j+1]) not in ('nan','None','')]
    lp=str(r[5]); r2=str(r[6]); i=len(reps)+1
    nm=f"Radicle length GWAS region {ch} {m.group(2)}"+(f"-{m.group(3)}" if e else "")+" Mb"
    rec={"id":f"SX-X{i:03d}","name":nm,"cls":"MTA","disease":"Root system architecture","chr":ch,"start":s if e else None,"end":e,"peak":None if e else s,"ref":"RefSeq v1.0","marker":"","pve":r2,
      "stat":"-log10(P) "+(lp if '-' in lp else str(round(float(lp),2))),"source":"SX_XU2022","grade":"B",
      "curation":"owner-supplied Table S3 of Xu et al. 2022 (Front Plant Sci); Dec 2026","evidence":"radicle (primary root) length; "+"; ".join(det),
      "note":f"Significant SNP region for radicle (primary root) length reported by Xu et al. (2022) (threshold -log10(P) > 3.5, four environments: {'; '.join(det)}). Position {ch}:{str(r[0]).split(',',1)[1].strip()} Mb; the table does not name the assembly, taken as RefSeq v1.0 (the study's candidate genes in Table S9 carry v1.1 IDs on the same coordinates). R2 {r2}%. Source: Table S3."}
    a={'chr':ch,'flag':'as_reported',**({'start':s,'end':e} if e else {'peak':s})}; rec['asm']={'RefSeq v1.0':a}
    res=R.L.lift(ch,s,e or s,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
    if 'start' in res: o.update({'start':res['start'],'end':res['end']} if e else {'peak':res['start']})
    rec['asm']['RefSeq v2.1']=o; reps.append(rec)
src={"SX_XU2022":{"citation":"Xu F, Chen S, Zhou S, Yue C, Yang X, Zhang X, Zhan K, He D (2022) Genome-wide association, RNA-seq and iTRAQ analyses identify candidate genes controlling radicle length of wheat. Frontiers in Plant Science 13:939544. https://doi.org/10.3389/fpls.2022.939544","url":"https://doi.org/10.3389/fpls.2022.939544","short":"Xu et al. (2022)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx10.json','w'),ensure_ascii=False,separators=(',',':')); print(len(reps),[ (x['chr'],x['start'],x['end'],x['peak']) for x in reps[:4]])
