"""Place chromosome-only records whose marker/name itself carries the physical position: Chr1A_23348272, S3A_64027637, 1A_752500000, chr1A:39537153-39636615.
The position is taken in the reference the record already states (`ref`: RefSeq v1.0, or v2.1 for 703 records) and the chromosome in the token must equal the record's
chromosome. Several tokens: interval min-max when the span <= 100 Mb, else skipped. Lifted to the other RefSeq and to the 13 cultivars (relift.py).
python3 -I place_encoded.py <dump_dir> [--apply]"""
import json,glob,re,sys,gzip,collections
sys.path.insert(0,'curation/liftover_tools'); import liftover_atlas as L
DUMP=sys.argv[1];APPLY='--apply' in sys.argv
c=json.load(gzip.open('curation/liftover_tools/_ref_cache.json.gz','rt'))
v1={g:tuple(v) for g,v in c['ref'].items()};v21={g:tuple(v) for g,v in c['v21'].items()}
a1=collections.defaultdict(list);a21=collections.defaultdict(list)
for g,(ch,p) in v1.items(): a1[ch].append((g,(ch,p)))
for g,(ch,p) in v21.items(): a21[ch].append((g,(ch,p)))
R=[]
for f in sorted(glob.glob(DUMP+'/part*.json')):
    x=json.load(open(f));R+=x if isinstance(x,list) else x['reports']
def placed(r):
    a=(r.get('asm') or {}).get('RefSeq v2.1') or {}
    return a.get('peak') not in (None,'') or a.get('start') not in (None,'')
P1=re.compile(r'(?<![A-Za-z0-9])(?:chr|S)(\d[ABD])_(\d{4,9})(?!\d)',re.I);P2=re.compile(r'(?<![A-Za-z0-9])(\d[ABD])_(\d{5,9})(?!\d)',re.I)
P3=re.compile(r'chr(\d[ABD]):(\d+)-(\d+)',re.I)
PL={};sk=collections.Counter()
for r in R:
    if str(r['id']).startswith('PA_') or placed(r): continue
    t=str(r.get('marker') or '')+' '+str(r.get('name') or '');pos=[]
    for a,b in P1.findall(t)+P2.findall(t):
        if a.upper()==r.get('chr'): pos.append(int(b)/1e6)
    for a,b,e in P3.findall(t):
        if a.upper()==r.get('chr'): pos+= [int(b)/1e6,int(e)/1e6]
    if not pos: 
        if re.search(P1,t) or re.search(P2,t) or re.search(P3,t): sk['token on another chromosome than the record']+=1
        continue
    if max(pos)>850: sk['position beyond chromosome length']+=1;continue
    if max(pos)-min(pos)>100: sk['span>100 Mb']+=1;continue
    PL[r['id']]=(r['chr'],min(pos),max(pos),'RefSeq v2.1' if r.get('ref')=='RefSeq v2.1' else 'RefSeq v1.0')
print('placed',len(PL),collections.Counter(v[3] for v in PL.values()),dict(sk))
n=0
for fn in sorted(glob.glob('web/seed_*.json')):
    raw=open(fn,encoding='utf-8').read();d=json.loads(raw);ch=False;compact=json.dumps(d,ensure_ascii=False,separators=(',',':'))==raw.rstrip('\n')
    for r in d['reports']:
        v=PL.get(r['id'])
        if not v: continue
        chn,lo,hi,ref=v;mid=round((lo+hi)/2,6);r['ref']=ref;r['peak']=mid
        a={'chr':chn,'flag':'as_reported','peak':mid}
        if hi-lo>0.01: r['start']=round(lo,6);r['end']=round(hi,6);a['start']=r['start'];a['end']=r['end']
        asm={ref:a}
        if ref=='RefSeq v1.0':
            res=L.lift(chn,mid,mid,a1,v21);oth='RefSeq v2.1'
        else:
            res=L.lift(chn,mid,mid,a21,v1);oth='RefSeq v1.0'
        if 'start' in res: asm[oth]={'chr':chn,'flag':'converted from '+ref,'peak':res['start']}
        r['asm']=asm
        if 'position taken from the marker name' not in (r.get('curation') or ''): r['curation']=(r.get('curation') or '')+' | position taken from the marker name ('+ref+', Dec 2026)'
        if r.get('grade') in (None,''): r['grade']='C'
        ch=True;n+=1
    if ch and APPLY: open(fn,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')) if compact else json.dumps(d,ensure_ascii=False))
print('record copies placed',n)
