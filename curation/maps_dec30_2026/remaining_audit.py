import json,glob,re,collections,sys
sys.path.insert(0,'.')
P=json.load(open('/home/claude/work/m30/proposals.json'))
R=[]
for f in sorted(glob.glob('/home/claude/work/d8/dump_seed/part*.json')):
    x=json.load(open(f));R+=x if isinstance(x,list) else x['reports']
def pl(r,k):
    a=(r.get('asm') or {}).get(k) or {}
    return a.get('peak') not in (None,'') or a.get('start') not in (None,'')
def shape(t):
    t=re.sub(r'[^A-Za-z0-9._\-]','',t)
    s=re.sub(r'[A-Za-z]+','a',re.sub(r'\d+','9',t))
    return s
C=collections.defaultdict(list)
n=0
for r in R:
    if str(r['id']).startswith('PA_') or pl(r,'RefSeq v2.1') or pl(r,'RefSeq v1.0') or r.get('peak') not in (None,'') or r.get('start') not in (None,''): continue
    if r['id'] in P: continue
    a=r.get('asm') or {}
    if isinstance(a,dict) and a.get('_note'): continue
    if r.get('chr') not in ('1A','1B','1D','2A','2B','2D','3A','3B','3D','4A','4B','4D','5A','5B','5D','6A','6B','6D','7A','7B','7D'): continue
    m=str(r.get('marker') or '').strip()
    if not m: continue
    n+=1
    t=re.split(r'[;,/\s–—]+',m)[0]
    # leading token class by letters
    cl=re.match(r'^[A-Za-z]*',t.lstrip('X')).group(0)[:6].lower() or 'digit'
    C[cl].append((r['id'],m[:40],r.get('source','')[:16]))
print(n,'records with chr and marker, still unplaced')
for k,v in sorted(C.items(),key=lambda x:-len(x[1]))[:40]:
    print(len(v),k,v[0][1],'|',v[1][1] if len(v)>1 else '','|',collections.Counter(x[2] for x in v).most_common(2))
