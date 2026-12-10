import pandas as pd, json, re, math, collections, os, sys, glob
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir('/home/claude/work/sx')
df=pd.read_pickle('loci.pkl'); W='/home/claude/wheatnhr-atlas/web/'
BIG={'10.1007/s00122-019-03522-x':'10.1007/s00122-019-03522-x','10.1093/plphys_kiaf154':'10.1093/plphys/kiaf154','10.1007/s00122-025-04980-2':'10.1007/s00122-025-04980-2'}
df['d0']=df.study_doi.str.strip().str.lower()
b=df[df.d0.isin(BIG)].copy(); b['doi']=b.d0.map(BIG)
tr=b.trait_as_reported.fillna('NS').str.strip()
junk=tr.str.fullmatch(r'(?i)(NS|main|all chromosomes|eigenvector\d*|pc\d+)')|tr.str.match(r'(?i)(table|suppl|sheet|s\d+\b|data)')
b=b[~junk & ~b.locus_name.fillna('').str.match(r'(?i)Traes|LOC\d') & b.chr.fillna('').str.strip().str.fullmatch(r'[1-7][ABD]')]
key=b[['doi','locus_name','trait_as_reported','chr','peak_Mb','start_Mb','end_Mb']].astype(str).agg('|'.join,axis=1); b=b[~key.duplicated()]
print('rows',len(b),b.doi.value_counts().to_dict())
fs=pd.read_pickle('fs.pkl'); ref={str(x).strip().lower().replace('plphys_','plphys/'):y for x,y in zip(fs.DOI,fs.Reference)}
for d in BIG.values(): print(d,'|',str(ref.get(d,''))[:200])
num=lambda c: pd.to_numeric(b[c].astype(str).str.replace(',',''),errors='coerce')
P=pd.concat([num('start_Mb'),num('end_Mb'),num('peak_Mb')],axis=1); mx=P.max(axis=1); P[mx>1000]=P[mx>1000]/1e6
def amap(a):
    a=str(a).lower()
    if a in('ns','nan',''):return ''
    if re.search(r'v?2\.[01]',a) and 'zavitan' not in a: return 'RefSeq v2.1'
    if re.search(r'v?1\.[01]|refseq\s*v?1\b',a): return 'RefSeq v1.0'
    return 'other'
b['ref_atlas']=b.reference_assembly.map(amap)
b[['s','e','p']]=P.values
b['place']=P.notna().any(axis=1)&(P.max(axis=1)<=900)&b.ref_atlas.isin(['RefSeq v1.0','RefSeq v2.1'])
print('placeable',b.place.sum(),'unplaced',(~b.place).sum()); print(b.trait_category.value_counts().head(8).to_dict()); print(b.trait_full_name.value_counts().head(10).to_dict())
b.to_pickle('bulk.pkl')
