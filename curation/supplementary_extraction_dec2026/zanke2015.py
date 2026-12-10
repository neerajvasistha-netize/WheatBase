import pandas as pd, json, re, gzip, os, sys, collections, glob
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
M=json.load(gzip.open('/home/claude/wheatnhr-atlas/data/markerpos_all.json.gz','rt')); k=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
def mpos(n,ch):
    L=[x for x in M.get(k(n),[]) if x[0]==ch]; v1=[x for x in L if x[2]=='RefSeq v1.0']; v2=[x for x in L if x[2]=='RefSeq v2.1']; return (v1 or v2 or [None])[0]
rows=[]
for f,s,typ in (('Table_3','Suppl. File 10A','SSR'),('Table_3','Suppl. File 10B','SSR'),('Table_4','Suppl. File 11A','SNP'),('Table_4','Suppl. File 11B','SNP')):
    d=pd.read_excel(f'zanke/Supplementary/152871_R#U00f6der_{f}.XLSX',s,header=1,dtype=str); d.columns=[c.strip() for c in d.columns]
    d=d.rename(columns={'-log10(P)':'lp','-log10(p)':'lp'}); d['tab']=s; d['typ']=typ; rows.append(d)
Q=pd.concat(rows,ignore_index=True).dropna(subset=['Marker','Chr.']); Q['lpv']=pd.to_numeric(Q.lp,errors='coerce')
reps=[];i=0;un=0
for m,g in Q.groupby('Marker',sort=False):
    b=g.loc[g.lpv.idxmax()]; ch=str(b['Chr.']).strip()[:2]
    if not re.fullmatch(r'[1-7][ABD]',ch): continue
    i+=1; p=mpos(m,ch); envs='; '.join(f"{e} ({v})" for e,v in zip(g['Year.Loc'],g.lp))
    allele=str(b.get('Allele','')) if str(b.get('Allele','')) not in ('nan','None') else ''
    rec={"id":f"SX-Z{i:04d}","name":m,"cls":"MTA","disease":"Yield and yield components","chr":ch,"start":None,"end":None,"peak":None,"ref":"RefSeq v1.0","marker":m,
      "pve":str(round(float(b['R2_BLUEs'])*100,2)) if str(b.get('R2_BLUEs')) not in ('nan','None') else "","stat":f"-log10(P) {b.lp}","source":"SX_ZANKE2015","grade":"C",
      "curation":"owner-supplied Supplemental Files 10A/B and 11A/B of Zanke et al. 2015 (Front Plant Sci); Dec 2026","evidence":f"thousand grain weight; {b.typ} marker",
      "note":f"{b.typ} marker associated with thousand grain weight (TGW) reported by Zanke et al. (2015) (-log10(P) > 3.0; European winter wheat panel). Map position {ch} {b['Pos.']} cM. Detected in: {envs}. "+(f"Allele {allele}; " if allele else "")+f"mean additive effect {b.get('Eff_Mean',b.get('Eff_mean',''))} g (positive increases TGW). Sources: {', '.join(sorted(set(g.tab)))}. "}
    if p:
        rec['ref']=p[2]; rec['peak']=p[1]; rec['note']+=f"Placed in silico from the atlas marker table ({p[2]}; {p[3]})."
        rec['asm']={p[2]:{'chr':ch,'flag':'as_reported','peak':p[1]}}
        if p[2]=='RefSeq v1.0':
            res=R.L.lift(ch,p[1],p[1],R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
            if 'start' in res: o['peak']=res['start']
            rec['asm']['RefSeq v2.1']=o
    else: un+=1; rec['grade']='D'; rec['note']+="Marker not in the atlas marker table; awaiting in silico placement."
    reps.append(rec)
src={"SX_ZANKE2015":{"citation":"Zanke CD, Ling J, Plieske J, Kollers S, Ebmeyer E, Korzun V, Argillier O, Stiewe G, Hinze M, Neumann F, Eichhorn A, Polley A, Jaenecke C, Ganal MW, Röder MS (2015) Analysis of main effect QTL for thousand grain weight in European winter wheat (Triticum aestivum L.) by genome-wide association mapping. Frontiers in Plant Science 6:644. https://doi.org/10.3389/fpls.2015.00644","url":"https://doi.org/10.3389/fpls.2015.00644","short":"Zanke et al. (2015)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx13.json','w'),ensure_ascii=False,separators=(',',':'))
# drop the 6 earlier Zanke records from the extraction (seed_sx06)
d=json.load(open(W+'seed_sx06.json')); ks={a for a,v in d['sources'].items() if 'fpls.2015.00644' in v['url']}
n0=len(d['reports']); d['reports']=[r for r in d['reports'] if r['source'] not in ks]; [d['sources'].pop(a) for a in ks]
json.dump(d,open(W+'seed_sx06.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(Q),'rows ->',len(reps),'markers; unplaced',un,'; removed old',n0-len(d['reports']),'old keys',ks)
