"""Place chromosome-only records whose marker/locus field names an IWGSC gene model (TraesCS..02G / ..03G) at the gene's position.
Positions: RefSeq v1.0 from the v1.1 gene cache (curation/liftover_tools/_ref_cache.json.gz), RefSeq v2.1 through the same cache; ..03G IDs
are mapped back to ..02G with v11_to_v21_HC.tsv.gz. The gene must lie on the chromosome the source itself stated; several genes are used only
when they span <= 10 Mb. python3 -I curation/gene_model_positions_dec2026.py <dump_dir> [--apply]"""
import json,gzip,glob,re,sys,collections,copy
sys.path.insert(0,'curation/liftover_tools'); import liftover_atlas as L
DUMP=sys.argv[1];APPLY='--apply' in sys.argv
c=json.load(gzip.open('curation/liftover_tools/_ref_cache.json.gz','rt'))
ref={g:tuple(v) for g,v in c['ref'].items()};v21={g:tuple(v) for g,v in c['v21'].items()}
anc=collections.defaultdict(list)
for g,(ch,p) in ref.items(): anc[ch].append((g,(ch,p)))
back={}
for ln in gzip.open('curation/liftover_tools/v11_to_v21_HC.tsv.gz','rt'):
    a=ln.split()
    if len(a)>=2: back.setdefault(a[1],a[0])
G=re.compile(r'TraesCS[1-7][ABD]0[23]G\d{6,7}')
R=[]
for f in sorted(glob.glob(DUMP+'/part*.json')):
    x=json.load(open(f));R+=x if isinstance(x,list) else x['reports']
def placed(r):
    a=(r.get('asm') or {}).get('RefSeq v2.1') or {}
    return a.get('start') not in (None,'') or a.get('peak') not in (None,'')
PL={};skip=collections.Counter()
for r in R:
    if str(r['id']).startswith('PA_') or placed(r): continue
    ids=G.findall(str(r.get('marker') or ''))+G.findall(str(r.get('name') or ''))
    if not ids: continue
    ch=r.get('chr');pts=[]
    for g in dict.fromkeys(ids):
        g2=g if '02G' in g else back.get(g)
        if g2 in ref and ref[g2][0]==ch: pts.append((g,ref[g2][1]))
    if not pts: skip['no gene on stated chromosome']+=1;continue
    lo=min(p for _,p in pts);hi=max(p for _,p in pts)
    if hi-lo>10: skip['genes span >10 Mb']+=1;continue
    PL[r['id']]=(ch,lo,hi,[g for g,_ in pts])
print('unplaced records with a usable gene model:',len(PL),dict(skip))
def v21pos(ch,p):
    res=L.lift(ch,p,p,anc,v21);return res.get('start') if 'start' in res else None
n=0
for fn in sorted(glob.glob('web/seed_*.json')):
    raw=open(fn,encoding='utf-8').read()
    if not any(i in raw for i in ('"TraesCS',)):pass
    d=json.loads(raw);ch=False;compact=json.dumps(d,ensure_ascii=False,separators=(',',':'))==raw.rstrip('\n')
    for r in d['reports']:
        v=PL.get(r['id'])
        if not v: continue
        chn,lo,hi,gs=v;mid=round((lo+hi)/2,6)
        r['ref']='RefSeq v1.0';r['peak']=mid
        if hi>lo: r['start']=round(lo,6);r['end']=round(hi,6)
        a={'chr':chn,'flag':'as_reported','peak':mid}
        if hi>lo: a['start']=round(lo,6);a['end']=round(hi,6)
        r['asm']={'RefSeq v1.0':a}
        p21=v21pos(chn,mid)
        if p21 is not None: r['asm']['RefSeq v2.1']={'chr':chn,'flag':'converted from RefSeq v1.0','peak':p21}
        if 'gene model position' not in (r.get('curation') or ''): r['curation']=(r.get('curation') or '')+' | placed at the position of gene model '+', '.join(gs[:3])+' (gene model position, Dec 2026)'
        ch=True;n+=1
    if ch and APPLY: open(fn,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')) if compact else json.dumps(d,ensure_ascii=False))
print('record copies placed',n)
