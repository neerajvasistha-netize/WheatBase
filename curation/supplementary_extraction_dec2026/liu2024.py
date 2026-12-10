import pandas as pd, json, re, gzip, os, sys
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
M=json.load(gzip.open('/home/claude/wheatnhr-atlas/data/markerpos_all.json.gz','rt')); kk=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
def mpos(n,ch):
    L=[x for x in M.get(kk(n),[]) if x[0]==ch]; v1=[x for x in L if x[2]=='RefSeq v1.0']; v2=[x for x in L if x[2]=='RefSeq v2.1']; return (v1 or v2 or [None])[0]
FN={'Gh':'grain hardness','Gpc':'grain protein content','Wgc':'wet gluten content','Sv':'sedimentation value','Tw':'test weight','Ddt':'dough development time','Dst':'dough stability time','Abs':'water absorption'}
d=pd.read_excel('/mnt/user-data/uploads/833f0238-Table_1.XLSX','Table S2',header=None,dtype=str).iloc[3:]
reps=[];un=0;tr=None
for _,r in d.iterrows():
    c=[str(x).strip() if str(x)!='nan' else '' for x in r.tolist()]
    if c[0] and not c[0].startswith('Note'): tr=c[0]
    if not c[1].startswith('Q'): continue
    ch=re.search(r'-(\d[ABD])',c[1]).group(1); fm=re.split(r'-(?=AX)',c[4]); t=FN.get(tr,tr)
    rec={"id":f"SX-H24{len(reps)+1:03d}","name":c[1],"cls":"QTL","disease":"Grain quality","chr":ch,"start":None,"end":None,"peak":None,"ref":"RefSeq v1.0","marker":c[4],"pve":c[8],"stat":f"LOD {c[6]}",
      "source":"SX_LIU2024GH","grade":"B","curation":"owner-supplied Table S2 of Liu et al. 2024 (Front Plant Sci); Dec 2026","evidence":f"Quality trait {tr}"+(f" ({t})" if t!=tr else "")+f"; environments {c[2]}",
      "note":f"QTL for {t} ({tr}) in the ZKM138 x CM44 BC-RIL population (Liu et al. 2024). Interval {c[3]} cM; flanking markers {c[4]}; environments {c[2]}; LOD {c[5]} (mean {c[6]}); PVE {c[7]}% (mean {c[8]}); additive {c[9]} (mean {c[10]}; positive: ZKM138 allele increases). "}
    P=[p for p in (mpos(m,ch) for m in fm) if p]
    if len(P)==2 and P[0][2]!=P[1][2]: P=[p for p in P if p[2]=='RefSeq v1.0']
    if P and (len(P)==1 or abs(P[0][1]-P[1][1])<=50):
        ref=P[0][2]; s,e=min(p[1] for p in P),max(p[1] for p in P)
        rec.update(ref=ref,start=s,end=e); rec['asm']={ref:{'chr':ch,'flag':'as_reported','start':s,'end':e}}
        if ref=='RefSeq v1.0':
            res=R.L.lift(ch,s,e,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
            if 'start' in res: o['start'],o['end']=res['start'],res['end']
            rec['asm']['RefSeq v2.1']=o
        rec['note']+=f"Interval placed in silico from the flanking markers in the atlas marker table ({ref}; {len(P)} of {len(fm)} found)."
    else: un+=1; rec['grade']='D'; rec['note']+="Flanking markers not placed consistently in the atlas marker table; awaiting in silico placement."
    reps.append(rec)
src={"SX_LIU2024GH":{"citation":"Liu X, Xu Z, Feng B, Zhou Q, Guo S, Liao S, Ou Y, Fan X, Wang T (2024) Dissection of a novel major stable QTL on chromosome 7D for grain hardness and its breeding value estimation in bread wheat. Frontiers in Plant Science 15:1356687. https://doi.org/10.3389/fpls.2024.1356687","url":"https://doi.org/10.3389/fpls.2024.1356687","short":"Liu et al. (2024)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx23.json','w'),ensure_ascii=False,separators=(',',':')); print(len(reps),'unplaced',un)
