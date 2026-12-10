import pandas as pd, re, json, glob, os
df=pd.read_pickle('loci.pkl'); n0=len(df)
x=pd.ExcelFile('/mnt/user-data/uploads/Downloads/WheatBase_Supplementary_Atlas.xlsx'); fs=x.parse('Folder_Summaries',dtype=str); fs.to_pickle('fs.pkl')
def ndoi(d):
    d=str(d).strip().lower(); d=re.sub(r'^(10\.\d{4,9})_', r'\1/', d)
    return re.sub(r'^(10\.1093/[a-z0-9]+)_', r'\1/', d)
df['doi_n']=df.study_doi.map(ndoi)
have=set()
for g in glob.glob('/home/claude/wheatnhr-atlas/web/seed_*.json'):
    if 'seed_sx' in g: continue
    t=open(g).read()
    if g.endswith('seed_ab01.json'):
        d=json.load(open(g)); t=json.dumps([r for r in d['reports'] if not str(r.get('id','')).startswith('PA_SX_')]+[d.get('sources',{})])
    for m in re.finditer(r'10\.\d{4,9}/[^\s"\\<>]+',t): have.add(m.group(0).rstrip('.,;)').lower())
reason=pd.Series('',index=df.index)
def mark(m,r): reason[m&(reason=='')]=r
tr=df.trait_as_reported.fillna('NS').str.strip(); tf=df.trait_full_name.fillna('NS').str.strip()
J=r'(?i)(NS|main|all chromosomes|eigenvector\d*|pc\d+|chr\.?\s*[1-7][ABD]|\d+(\.\d+)?|trait not named.*|.*p-?value.*|.*eqtl.*|table.*|suppl.*|sheet.*|s\d+|data.*)'
mark(tr.str.fullmatch(J)&tf.str.fullmatch(J),'no real trait')
mark(tr.str.contains(r'(?i)eqtl|Table_Gene_List')|tf.str.contains(r'(?i)eqtl|expression'),'eQTL / gene list, not a trait locus')
mark(df.locus_name.fillna('').str.match(r'(?i)Traes|LOC\d'),'gene ID list, not a locus')
mark(~df.chr.fillna('').str.strip().str.fullmatch(r'[1-7][ABD]'),'chromosome missing or shifted')
key=df[['doi_n','locus_name','trait_as_reported','chr','peak_Mb','start_Mb','end_Mb']].astype(str).agg('|'.join,axis=1)
mark(key.duplicated(),'duplicate row')
mark(df.doi_n.isin(have),'study already in atlas')
num=lambda c: pd.to_numeric(df[c].astype(str).str.replace(',',''),errors='coerce')
P=pd.concat([num('start_Mb'),num('end_Mb'),num('peak_Mb')],axis=1); mx=P.max(axis=1); P[mx>1000]=P[mx>1000]/1e6
def amap(a):
    a=str(a).lower()
    if a in('ns','nan',''):return ''
    if re.search(r'v?2\.[01]',a) and 'zavitan' not in a and 'svevo' not in a: return 'RefSeq v2.1'
    if re.search(r'v?1\.[01]|refseq\s*v?1\b',a): return 'RefSeq v1.0'
    return 'other'
df['ref_atlas']=df.reference_assembly.map(amap); df[['s','e','p']]=P.values
df['place']=P.notna().any(axis=1)&(P.max(axis=1)<=900)&df.ref_atlas.isin(['RefSeq v1.0','RefSeq v2.1'])
df['reason']=reason; k=df[reason=='']
print('total',n0); print(reason.replace('','KEPT').value_counts().to_string())
print('kept',len(k),'placeable',k.place.sum(),'unplaced',(~k.place).sum(),'studies',k.doi_n.nunique())
print(k.groupby('doi_n').size().sort_values(ascending=False).head(8).to_dict())
print(k.trait_category.value_counts().head(12).to_dict())
k.to_pickle('keep.pkl'); df[['doi_n','reason']].value_counts().reset_index().to_pickle('removed.pkl')
