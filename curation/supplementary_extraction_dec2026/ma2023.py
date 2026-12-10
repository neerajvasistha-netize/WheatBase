import pandas as pd, json, re, gzip, os, sys
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
M=json.load(gzip.open('/home/claude/wheatnhr-atlas/data/markerpos_all.json.gz','rt')); kk=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
def mpos(n,ch):
    L=[x for x in M.get(kk(n),[]) if x[0]==ch]; v1=[x for x in L if x[2]=='RefSeq v1.0']; v2=[x for x in L if x[2]=='RefSeq v2.1']; return (v1 or v2 or [None])[0]
TR={'TKW':('Thousand kernel weight','Yield and yield components'),'KWS':('Kernel weight per spike','Yield and yield components'),'KNS':('Kernel number per spike','Yield and yield components'),
'SL':('Spike length','Spike and grain morphology'),'SCN':('Spikelet compactness','Spike and grain morphology'),'TSS':('Total spikelet number per spike','Spike and grain morphology'),
'SSS':('Sterile spikelet number per spike','Spike and grain morphology'),'FSS':('Fertile spikelet number per spike','Spike and grain morphology'),'SNPP':('Spike number per plant','Yield and yield components'),
'PH':('Plant height','Plant height'),'KYP':('Kernel yield per plant','Yield and yield components'),'BYP':('Biomass yield per plant','Yield and yield components'),'SYP':('Straw yield per plant','Yield and yield components'),'HI':('Harvest index','Yield and yield components')}
d=pd.read_excel('/mnt/user-data/uploads/6d948c3a-Table_2.XLSX',header=None,dtype=str)
reps=[];un=0;tr=None
for i,r in d.iloc[2:].iterrows():
    c=[str(x).strip() for x in r.tolist()]
    m=re.match(r'^\((\w+)\)$',c[0])
    if m: tr=m.group(1)
    if not re.match(r'^Q\w',c[1]) or not re.fullmatch(r'[1-7][ABD]',c[3]): continue
    q=c[1]; t=tr or re.match(r'Q([A-Za-z]+)-',q).group(1).upper()
    if re.match(r'Q([A-Za-z]+)-',q).group(1).upper()!=t: t=re.match(r'Q([A-Za-z]+)-',q).group(1).upper()
    full,cat=TR[t]; ch=c[3]
    rec={"id":f"SX-M{len(reps)+1:04d}","name":q,"cls":"QTL","disease":cat,"chr":ch,"start":None,"end":None,"peak":None,"ref":"RefSeq v1.0","marker":f"{c[5]}-{c[6]}","pve":c[8],"stat":f"LOD {c[7]}",
      "source":"DX_WB_B1_0039","grade":"B","curation":"owner-supplied Supplementary Table S2 of Ma et al. 2023 (Front Plant Sci); Dec 2026","evidence":f"{full} ({t}); environment {c[2]}",
      "note":f"QTL for {full} ({t}) in the Xiaoyan 54 x Jing 411 RIL population, environment {c[2]} (Ma et al. 2023). Map position {ch} {c[4]} cM; flanking markers {c[5]} and {c[6]}; LOD {c[7]}; PVE {c[8]}%; additive effect {c[9]} (positive: Xiaoyan 54 allele increases). "}
    a,b=mpos(c[5],ch),mpos(c[6],ch)
    P=[p for p in (a,b) if p]
    if len(P)==2 and P[0][2]!=P[1][2]: P=[p for p in P if p[2]=='RefSeq v1.0']
    if P and (len(P)==1 or abs(P[0][1]-P[1][1])<=50):
        ref=P[0][2]; s,e=min(p[1] for p in P),max(p[1] for p in P)
        rec.update(ref=ref,start=s,end=e); rec['asm']={ref:{'chr':ch,'flag':'as_reported','start':s,'end':e}}
        if ref=='RefSeq v1.0':
            res=R.L.lift(ch,s,e,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
            if 'start' in res: o['start'],o['end']=res['start'],res['end']
            rec['asm']['RefSeq v2.1']=o
        rec['note']+=f"Interval placed in silico from the flanking markers' positions in the atlas marker table ({ref}; {len(P)} of 2 markers found)."
    else:
        un+=1; rec['grade']='D'; rec['note']+="Flanking markers not placed consistently in the atlas marker table; awaiting in silico placement."
    reps.append(rec)
json.dump({"reports":reps,"sources":{}},open(W+'seed_sx16.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(reps),'unplaced',un)
