import pandas as pd, json, re, os, sys, collections
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
d=pd.read_excel('/mnt/user-data/uploads/1bf52f87-mmc12.xlsx',header=1,dtype=str).dropna(subset=['Trait','Chr','Position'])
T={'PH':('Plant height','Plant height'),'HD':('Heading date','Phenology'),'MD':('Maturity date','Phenology'),'TGW':('Thousand grain weight','Yield and yield components'),
   'GL':('Grain length','Spike and grain morphology'),'GW':('Grain width','Spike and grain morphology'),'SL':('Spike length','Spike and grain morphology'),'SPS':('Spikelets per spike','Spike and grain morphology')}
reps=[];i=0
for _,r in d.iterrows():
    t=r.Trait.strip(); full,cat=T.get(t,(t,'Other agronomic traits')); ch=r.Chr.replace('chr','')
    ev=str(r['Env/-log10P-value']); vals=[float(x) for x in re.findall(r'/(\d+(?:\.\d+)?)',ev)]; envs=[x.split('/')[0] for x in re.split(r'[;,\s]+',ev) if '/' in x]
    bp=int(float(r.Position)); mb=round(bp/1e6,6); i+=1
    rec={"id":f"SX-L{i:05d}","name":f"{ch}_{bp}","cls":"MTA","disease":cat,"chr":ch,"start":None,"end":None,"peak":mb,"ref":"RefSeq v1.0","marker":f"{ch}_{bp}","pve":"",
      "stat":f"-log10(P) {max(vals)}" if vals else "","source":"SX_LI2022MP","grade":"B",
      "curation":"owner-supplied Supplemental Table 15 (mmc12) of Li et al. 2022 Mol Plant; Dec 2026","evidence":f"{t}; environments: {r.Repeat}",
      "note":f"Significant SNP for {full}{'' if t in T else ' (abbreviation as in the table; definition in the article)'} (trait as reported: {t}) reported by Li et al. (2022). Position {bp:,} bp on {ch}; Table S15 does not name the reference assembly, taken as IWGSC RefSeq v1.0 (check). Detected in {r.Repeat} environment(s): {ev}. Source: Supplemental Table 15 (mmc12)."}
    rec['asm']={'RefSeq v1.0':{'chr':ch,'flag':'as_reported','peak':round(mb,3)}}
    res=R.L.lift(ch,mb,mb,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
    if 'start' in res: o['peak']=res['start']
    rec['asm']['RefSeq v2.1']=o; reps.append(rec)
src={"SX_LI2022MP":{"citation":"Li A, Hao C, Wang Z, et al. (2022) Wheat breeding history reveals synergistic selection of pleiotropic genomic sites for plant architecture and grain yield. Molecular Plant 15:504-519. https://doi.org/10.1016/j.molp.2022.01.004","url":"https://doi.org/10.1016/j.molp.2022.01.004","short":"Li et al. (2022)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx08.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(reps),collections.Counter(r['disease'] for r in reps), os.path.getsize(W+'seed_sx08.json')//1000,'KB')
