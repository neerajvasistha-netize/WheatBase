import pandas as pd, json, re, gzip, os, sys, collections
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
M=json.load(gzip.open('/home/claude/wheatnhr-atlas/data/markerpos_all.json.gz','rt')); k=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
def mpos(n,ch):
    L=[x for x in M.get(k(n),[]) if x[0]==ch]; v1=[x for x in L if x[2]=='RefSeq v1.0']; v2=[x for x in L if x[2]=='RefSeq v2.1']; return (v1 or v2 or [None])[0]
rows=[]
for f,tab in (('d42c80ce-11032_2019_1040_MOESM7_ESM','Suppl. Table 4'),('68b4a089-11032_2019_1040_MOESM8_ESM','Suppl. Table 5')):
    d=pd.read_excel(f'/mnt/user-data/uploads/{f}.xlsx',header=1,dtype=str).dropna(subset=['Trait','Chromosome'])
    d['tab']=tab; rows.append(d)
Q=pd.concat(rows); Q.columns=[c.strip() for c in Q.columns]
T={'GY':('Grain yield','Yield and yield components'),'TGW':('Thousand-grain weight','Yield and yield components'),'GN':('Grain number','Yield and yield components'),'DTH':('Days to heading','Phenology'),'PH':('Plant height','Plant height')}
reps=[];i=0;un=0
for (tr,lg,lm,rm),g in Q.groupby(['Trait','Linkage group','Left marker','Right marker'],sort=False):
    b=g.loc[pd.to_numeric(g.LOD,errors='coerce').idxmax()]; ch=str(b.Chromosome)[:2]; full,cat=T[tr]; i+=1
    envs='; '.join(f"{e} (LOD {round(float(l),2)}, PVE {round(float(p),2)}%)" for e,l,p in zip(g.Environment,g.LOD,g['PVE (%)']))
    a,bb=mpos(lm,ch),mpos(rm,ch)
    rec={"id":f"SX-B{i:04d}","name":f"Q{tr}.{b.Chromosome}_{lm}-{rm}","cls":"QTL","disease":cat,"chr":ch,"start":None,"end":None,"peak":None,"ref":"RefSeq v1.0","marker":f"{lm} - {rm}",
      "pve":str(round(float(b['PVE (%)']),2)),"stat":f"LOD {round(float(b.LOD),2)}","source":"SX_LIU2019SB","grade":"C",
      "curation":"owner-supplied Suppl. Tables 4-5 of Liu et al. 2019 (Mol Breeding); QTL placed in silico from flanking markers; Dec 2026","evidence":f"{full}; Seri/Babax RIL",
      "note":f"QTL for {full} ({tr}) in the Seri/Babax RIL population reported by Liu et al. (2019): linkage group {lg} ({b.Chromosome}), {b.Position} cM, CI {b['Left confidence interval']}-{b['Right confidence interval']} cM, flanking markers {lm} and {rm}, additive effect {b['Additive effect']}. Detected in: {envs}. Source: {', '.join(sorted(set(g.tab)))}. "}
    P=[x for x in (a,bb) if x]
    if P:
        ref=P[0][2]; P=[x for x in P if x[2]==ref]; lo,hi=min(x[1] for x in P),max(x[1] for x in P); rec['ref']=ref
        if hi-lo>0: rec['start'],rec['end']=lo,hi
        else: rec['peak']=lo
        rec['note']+=f"Placed in silico from the flanking marker(s) in the atlas marker table ({ref})."
        rec['asm']={ref:{'chr':ch,'flag':'as_reported',**({'start':lo,'end':hi} if hi-lo>0 else {'peak':lo})}}
        if ref=='RefSeq v1.0':
            res=R.L.lift(ch,lo,hi,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
            if 'start' in res: o.update({'start':res['start'],'end':res['end']} if hi-lo>0 else {'peak':res['start']})
            rec['asm']['RefSeq v2.1']=o
    else: un+=1; rec['grade']='D'; rec['note']+="Flanking markers not in the atlas marker table; awaiting in silico placement."
    reps.append(rec)
src={"SX_LIU2019SB":{"citation":"Liu C, Khodaee M, Lopes MS, et al. (2019) Multi-environment QTL analysis using an updated genetic map of a widely distributed Seri x Babax spring wheat population. Molecular Breeding 39:134. https://doi.org/10.1007/s11032-019-1040-1","url":"https://doi.org/10.1007/s11032-019-1040-1","short":"Liu et al. (2019)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx11.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(Q),'rows ->',len(reps),'QTL; unplaced',un,collections.Counter(r['disease'] for r in reps))
