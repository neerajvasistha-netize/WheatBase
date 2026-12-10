import pandas as pd, json, re, gzip, os, sys, collections, statistics
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
f='/mnt/user-data/uploads/c49b69a8-tpg2plantgenome2015090081-sup-0001.xlsx'; W='/home/claude/wheatnhr-atlas/web/'
M=json.load(gzip.open('/home/claude/wheatnhr-atlas/data/markerpos_all.json.gz','rt')); k=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
def mpos(name,ch):
    L=[x for x in M.get(k(name),[]) if x[0]==ch and x[2]=='RefSeq v1.0']; return L[0][1] if L else None
mp=pd.read_excel(f,'Suppl. Table 1',header=1,dtype=str); mp.columns=['ord','lgord','snp','lg','dist','cm','region']
mp['cm']=pd.to_numeric(mp.cm,errors='coerce')
q=pd.read_excel(f,'Suppl. Table 2',header=None,dtype=str); env=None; rows=[]
for _,r in q.iterrows():
    c0=str(r[0]).strip()
    if c0.startswith('Environment'): env=c0; continue
    if str(r[1]).startswith('Q') and str(r[1]).strip()!='QTL name': rows.append(dict(trait=c0,qtl=r[1].strip(),other=r[2],region=r[3],lg=str(r[4]).strip(),cm=float(r[5]),lod=float(r[6]),add=r[7],r2=r[8],L=float(r[10]),Rr=float(r[11]),env=env))
Q=pd.DataFrame(rows); print(len(Q),'QTL rows', Q.qtl.nunique(),'unique QTL')
CAT={'Kernel Length':'Spike and grain morphology','Kernel Width':'Spike and grain morphology','Kernel length-width ratio':'Spike and grain morphology','Kernel Area':'Spike and grain morphology','Thousand kernel weight':'Yield and yield components','Test weight':'Grain quality'}
print(Q.trait.unique())
reps=[];i=0;miss=0
for (qn,tr),g in Q.groupby(['qtl','trait'],sort=False):
    b=g.loc[g.lod.idxmax()]; ch=b.lg[:2]
    seg=mp[(mp.lg==b.lg)&(mp.cm>=b.L-0.01)&(mp.cm<=b.Rr+0.01)]
    P=[(s,mpos(s,ch)) for s in seg.snp]; P=[p for p in P if p[1] is not None]
    if len(P)>=2:
        med=statistics.median(p[1] for p in P); P=[p for p in P if abs(p[1]-med)<=50]
    near=mp[(mp.lg==b.lg)].assign(d=lambda x:(x.cm-b.cm).abs()).sort_values('d')
    pk=next(((s,mpos(s,ch)) for s in near.snp if mpos(s,ch) is not None and abs(near[near.snp==s].d.iloc[0])<5),(None,None))
    i+=1; envs='; '.join(g.env)
    rec={"id":f"SX-K{i:04d}","name":qn,"cls":"QTL","disease":('Yield and yield components' if 'thousand' in tr.lower() else 'Grain quality' if 'test weight' in tr.lower() else 'Spike and grain morphology'),"chr":ch,"start":None,"end":None,"peak":None,"ref":"RefSeq v1.0",
      "marker":(pk[0] or '')+(f" ({P[0][0]} - {P[-1][0]})" if P else ''),"pve":str(round(float(b.r2),2)) if b.r2 not in (None,'nan') else "","stat":f"LOD {round(b.lod,2)}","source":"SX_KUMAR2016","grade":"C",
      "curation":"owner-supplied Suppl. Tables 1-2 (Dec 2026); QTL interval placed in silico from the paper's own genetic map markers",
      "evidence":f"{tr}; other associated traits: {b.other}",
      "note":f"QTL {qn} for {tr} reported by Kumar et al. (2016), ND 705 x PI 414566 RIL population. Linkage group {b.lg}, {b.cm} cM (LOD-2 CI {b.L}-{b.Rr} cM), LOD {round(b.lod,2)}, additive effect {b['add']}, R2 {b.r2}% (best environment: {b.env}; detected in: {envs}). Other associated traits: {b.other}. Source: Suppl. Table 2. "}
    if P:
        lo,hi=min(p[1] for p in P),max(p[1] for p in P); rec['start'],rec['end']=lo,hi
        if pk[1] is not None and lo<=pk[1]<=hi: rec['peak']=pk[1]
        rec['note']+=f"Placed in silico: {len(P)} map markers of the LOD-2 interval found in the atlas marker table on {ch} (RefSeq v1.0), {lo}-{hi} Mb."
        if rec['start']==rec['end']: rec['peak']=lo; rec['start']=rec['end']=None
        a={'chr':ch,'flag':'as_reported',**({'start':rec['start'],'end':rec['end']} if rec['start'] is not None else {'peak':rec['peak']})}; rec['asm']={'RefSeq v1.0':a}
        s,e=(rec['start'],rec['end']) if rec['start'] is not None else (rec['peak'],rec['peak'])
        res=R.L.lift(ch,s,e,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
        if 'start' in res: o.update({'start':res['start'],'end':res['end']} if rec['start'] is not None else {'peak':res['start']})
        rec['asm']['RefSeq v2.1']=o
    else:
        miss+=1; rec['grade']='D'; rec['note']+="No map marker of the interval found in the atlas marker table; awaiting in silico placement."
    reps.append(rec)
src={"SX_KUMAR2016":{"citation":"Kumar A, Mantovani EE, Seetan R, Soltani A, Echeverry-Solarte M, Jain S, Simsek S, Doehlert D, Alamri MS, Elias EM, Kianian SF, Mergoum M (2016) Dissection of Genetic Factors underlying Wheat Kernel Shape and Size in an Elite x Nonadapted Cross using a High Density SNP Linkage Map. The Plant Genome 9: plantgenome2015.09.0081. https://doi.org/10.3835/plantgenome2015.09.0081","url":"https://doi.org/10.3835/plantgenome2015.09.0081","short":"Kumar et al. (2016)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx07.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(reps),'QTL records; unplaced',miss, collections.Counter(r['disease'] for r in reps)); print([ (r['name'],r['chr'],r['start'],r['end'],r['peak']) for r in reps[:5]])
