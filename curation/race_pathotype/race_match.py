import openpyxl,json,glob,re,collections,unicodedata
wb=openpyxl.load_workbook('/mnt/user-data/uploads/ad28aa8a-Atlas_Complete_Wheat_Papers_Summary_v4.xlsx',read_only=True)
rows=list(wb['Biotic_Stress_Papers'].iter_rows(values_only=True))[1:]
S={};recsrc=collections.Counter();dis=collections.defaultdict(collections.Counter)
for f in sorted(glob.glob('seed_*.json')):
    if f=='seed_fields.json':continue
    try:d=json.load(open(f))
    except:continue
    if not isinstance(d,dict):continue
    for k,v in (d.get('sources') or {}).items():
        if isinstance(v,dict): S.setdefault(k,{}).update(v)
    for r in d.get('reports',[]): recsrc[r.get('source')]+=1; dis[r.get('source')][r.get('disease')]+=1
def norm(s): s=unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower(); return re.sub(r'[^a-z0-9 ]',' ',s)
def doi(txt):
    m=re.search(r'10\.\d{4,9}/[^\s"<>]+',txt); return m.group(0).rstrip('.,;)').lower() if m else None
STOP=set('a an the of in and for on to with by from wheat triticum aestivum l using its at as genome wide'.split())
def toks(s): return {w for w in norm(s).split() if len(w)>2 and w not in STOP}
X={};T=[]
for r in rows:
    d=doi(str(r[7] or ''));
    if d: X.setdefault(d,r)
    ref=str(r[6] or ''); m=re.search(r'(\d{4})[a-z]?\.\s+(.+?)\.\s',ref)
    if m: T.append((m.group(1),toks(m.group(2)),norm(ref.split(',')[0]).strip(),r))
out={};how=collections.Counter()
for k,s in S.items():
    if not recsrc.get(k): continue
    cit=json.dumps(s); d=doi(cit)
    if d and d in X: out[k]=X[d][5]; how['doi']+=recsrc[k]; continue
    c=s.get('citation','')
    if not c: continue
    yr=re.search(r'\((\d{4})\)|\b(19|20)\d{2}\b',c); y=(yr.group(1) or yr.group(0)) if yr else None
    ct=toks(c); best=None
    for (yy,tt,au,r) in T:
        if y and yy!=y: continue
        if not tt: continue
        ov=len(tt&ct)/len(tt)
        if ov>=0.85 and (best is None or ov>best[0]): best=(ov,r)
    if best: out[k]=best[1][5]; how['title']+=recsrc[k]
print(how, len(out))
biot_total=sum(n for k,n in recsrc.items())
json.dump(out,open('/home/claude/work/race_by_source.json','w'),ensure_ascii=False)
