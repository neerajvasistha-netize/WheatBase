"""Place unplaced atlas records (no start/peak) whose locus name or marker matches a marker with a known physical position.
Marker table: data/markerpos_all.json.gz (+ SNP positions from Roth et al. 2024 JXB Dataset S1). Chromosome must agree."""
import json,gzip,glob,re,os,sys,collections
import pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(H,'..','..'); W=os.path.join(ROOT,'web')+'/'
MP=os.path.join(ROOT,'data','markerpos_all.json.gz'); M=json.load(gzip.open(MP,'rt'))
k=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
add=0
if len(sys.argv)>1:
    d=pd.read_excel(sys.argv[1],'Table_Gene_List_MTA_dist',dtype=str); d=d[d['type'].isin(['SNP','associated SNP'])]
    for _,r in d.iterrows():
        e=[r.chr,round(int(float(r.pos))/1e6,4),'RefSeq v1.0','Roth et al. 2024 JXB Dataset S1']
        L=M.setdefault(k(r.ID),[])
        if not any(x[3]==e[3] for x in L): L.append(e); add+=1
    json.dump(M,gzip.open(MP,'wt'),separators=(',',':'))
print('marker entries added',add,'table size',len(M))
def look(name,ch):
    L=[x for x in M.get(k(name),[]) if x[0]==ch]
    v1=[x for x in L if x[2]=='RefSeq v1.0']; v2=[x for x in L if x[2]=='RefSeq v2.1']
    return (v1 or v2 or [None])[0]
stat=collections.Counter()
for f in sorted(glob.glob(W+'seed_*.json')):
    try: d=json.load(open(f))
    except Exception: continue
    if not isinstance(d,dict) or not isinstance(d.get('reports'),list): continue
    ch_=0
    for r in d['reports']:
        if not isinstance(r,dict) or r.get('start') is not None or r.get('peak') is not None: continue
        c=str(r.get('chr','')); 
        if not re.fullmatch(r'[1-7][ABD]',c): continue
        stat['unplaced']+=1
        toks=[r.get('name','')]+re.split(r'[\s(),;/]+| - ',str(r.get('marker','')))
        hits=[(t,look(t,c)) for t in toks if t and len(k(t))>=5]; hits=[h for h in hits if h[1]]
        if not hits: continue
        refs={h[1][2] for h in hits}; ref='RefSeq v1.0' if 'RefSeq v1.0' in refs else 'RefSeq v2.1'
        P=sorted(h[1][1] for h in hits if h[1][2]==ref)
        r['ref']=ref
        if len(P)>1 and P[-1]-P[0]>0: r['start'],r['end'],r['peak']=P[0],P[-1],None
        else: r['peak']=P[0]
        a=r.get('asm') if isinstance(r.get('asm'),dict) else {}; a.pop('_note',None)
        a[ref]={'chr':c,'flag':'as_reported',**({'start':r['start'],'end':r['end']} if r.get('start') is not None else {'peak':r['peak']})}; r['asm']=a
        r['grade']='C'
        r['note']=str(r.get('note',''))+f" Placed in silico (Dec 2026) from the atlas marker table: {', '.join(h[0] for h in hits)} on {c} ({ref}; source {hits[0][1][3]})."
        ch_+=1; stat['placed']+=1; stat['placed '+os.path.basename(f)]+=1
    if ch_:
        raw=open(f).read(); compact=raw.count('\n')<5 and ', ' not in raw[:2000]
        json.dump(d,open(f,'w'),ensure_ascii=False,**({'separators':(',',':')} if compact else {}))
print(dict(stat))

