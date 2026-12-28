"""Build the page's fast-load bundles from a dump of st.reports (see README.md).

fast/core##.json      columnar core: everything the atlas needs for statistics, maps, tables,
                      filters and analyses, including RefSeq v1.0/v2.1 positions
fast/pa.json          paper entries (PA_*) verbatim
fast/rare.json        rarely used fields (arm, primers, snpseq, effect_unit, gene, race, effector, copies, product)
fast/sources.json     st.sources ; fast/papers.json  st.papers
fast/det##.json       note and evidence - loaded in the background after first paint
fast/asmc_<asm>##.json cultivar-assembly positions - fetched when that assembly is selected

At the end core, det and asmc are packed (pack_fast.py): core01.json becomes core01.json.gz.txt (gzip, base64).
"""
import json,glob,os,sys,collections,re
DUMP=sys.argv[1] if len(sys.argv)>1 else '/home/claude/work/d1/dump'
OUT=sys.argv[2] if len(sys.argv)>2 else '/home/claude/wheatnhr-atlas/web/fast'
os.makedirs(OUT,exist_ok=True)
for f in glob.glob(OUT+'/*.json')+glob.glob(OUT+'/*.json.gz.txt'):
    if os.path.basename(f)!='community.json': os.remove(f)  # community.json is the consortium overlay, not a bundle
REF={'RefSeq v1.0','RefSeq v2.1'}
RARE=('arm','primers','snpseq','effect_unit','gene','race','effector','copies','product')
rows=[]
for f in sorted(glob.glob(DUMP+'/part*.json')): rows.extend(json.load(open(f)))
pa=[r for r in rows if str(r['id']).startswith('PA_')]
rows=[r for r in rows if not str(r['id']).startswith('PA_')]
print('records',len(rows),'| paper entries',len(pa))
def table(key):
    c=collections.Counter(r.get(key) for r in rows)
    vals=[v for v,_ in c.most_common() if v not in (None,'')]
    return vals,{v:i for i,v in enumerate(vals)}
TKEYS=('cls','disease','chr','ref','grade','source','curation','donor','country','trait','species')
cols={k:table(k) for k in TKEYS}
CH=list(cols['chr'][0]);CHI=dict(cols['chr'][1])
def chi(v):
    if v in (None,''): return -1
    if v not in CHI: CHI[v]=len(CH);CH.append(v)
    return CHI[v]
ANOTE=[];ANI={}
def ani(v):
    if v in (None,''): return -1
    if v not in ANI: ANI[v]=len(ANOTE);ANOTE.append(v)
    return ANI[v]
FLAG=[];FLI={}
def fli(v):
    if v in (None,''): return -1
    if v not in FLI: FLI[v]=len(FLAG);FLAG.append(v)
    return FLI[v]
for k in TKEYS: print(f'  {k}: {len(cols[k][0])}')
num=lambda v: None if v in (None,'') else round(float(v),6)
KNOWN_ASM=('chr','flag','start','end','peak')
def enc(a):
    """[chrIdx, flagIdx, start, end, peak] plus, where the entry has any, an object of its other keys"""
    if not isinstance(a,dict): return None
    e=[chi(a.get('chr')),fli(a.get('flag')),num(a.get('start')),num(a.get('end')),num(a.get('peak'))]
    extra={k:v for k,v in a.items() if k not in KNOWN_ASM}
    if extra: e.append(extra)
    return e
C=collections.defaultdict(list); det={}; rare={}; asmc=collections.defaultdict(dict)
LX=[];LXI={}
def lxi(v):
    """one index into a table of whole location bundles: a paper's sites repeat across its records"""
    if not isinstance(v,dict): return -1
    k=json.dumps(v,sort_keys=True,separators=(',',':'))
    if k not in LXI: LXI[k]=len(LX);LX.append(v)
    return LXI[k]
for r in rows:
    C['id'].append(r['id']); C['name'].append(r.get('name') or '')
    for col,key in (('cls','cls'),('dis','disease'),('chr','chr'),('ref','ref'),('grade','grade'),
                    ('src','source'),('cur','curation'),('don','donor'),('cty','country'),('rt','trait'),('sp','species')):
        C[col].append(chi(r.get(key)) if key=='chr' else cols[key][1].get(r.get(key),-1))
    C['start'].append(num(r.get('start'))); C['end'].append(num(r.get('end'))); C['peak'].append(num(r.get('peak')))
    C['lx'].append(lxi(r.get('locx')))
    C['marker'].append(r.get('marker') or ''); C['pve'].append('' if r.get('pve') in (None,'') else r['pve'])
    C['stat'].append(r.get('stat') or ''); C['effect'].append(r.get('effect') or '')
    a=r.get('asm'); A=a or {}
    C['v1'].append(enc(A.get('RefSeq v1.0'))); C['v21'].append(enc(A.get('RefSeq v2.1')))
    C['fl'].append((1 if A.get('_note') else 0)|(2 if a is not None else 0)|(4 if r.get('trait_kind')=='code' else 0))
    C['an'].append(ani(A.get('_note')))
    d={k:r[k] for k in ('note','evidence') if k in r}
    if d: det[r['id']]=d
    x={k:r[k] for k in RARE if r.get(k)}
    if x: rare[r['id']]=x
    for k,v in A.items():
        if k not in REF and isinstance(v,dict):
            e=enc(v)
            if e: asmc[k][r['id']]=e
print('detail',len(det),'| rare',len(rare),'| cultivar assemblies',len(asmc))
def parts(items,prefix,limit=3_400_000):
    out=[];cur={};size=0
    def flush():
        nonlocal cur,size
        if not cur: return
        fn=f'{prefix}{len(out)+1:02d}.json'
        json.dump(cur,open(OUT+'/'+fn,'w'),ensure_ascii=False,separators=(',',':'));out.append(fn);cur={};size=0
    for k,v in items:
        j=len(json.dumps({k:v},ensure_ascii=False,separators=(',',':')))
        if size+j>limit: flush()
        cur[k]=v;size+=j
    flush();return out
LIST=list(C); step=20000; corefiles=[]
for i in range(0,len(rows),step):
    part={k:C[k][i:i+step] for k in LIST};part['from']=i
    if i==0: part.update({'tab':dict({k:cols[k][0] for k in TKEYS},chr=CH),'asmflag':FLAG,'asmnote':ANOTE,'n':len(rows),'locs':LX})
    fn=f'core{len(corefiles)+1:02d}.json';json.dump(part,open(OUT+'/'+fn,'w'),ensure_ascii=False,separators=(',',':'))
    corefiles.append(fn)
json.dump(pa,open(OUT+'/pa.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(rare,open(OUT+'/rare.json','w'),ensure_ascii=False,separators=(',',':'))
for n in ('sources','papers'):
    s=open(DUMP+'/'+n+'.json').read();open(OUT+'/'+n+'.json','w').write(s)
detfiles=parts(sorted(det.items()),'det')
asmfiles={a:parts(sorted(m.items()),'asmc_'+re.sub(r'[^A-Za-z0-9]','',a)+'_') for a,m in sorted(asmc.items())}
def ranges(fs):
    out=[]
    for f in fs:
        ks=sorted(json.load(open(OUT+'/'+f)));out.append([f,ks[0],ks[-1]])
    return out
json.dump({'core':corefiles,'det':ranges(detfiles),'asmc':{a:ranges(fs) for a,fs in asmfiles.items()},
           'records':len(rows),'built':'2026-12-14'},open(OUT+'/manifest.json','w'),ensure_ascii=False,separators=(',',':'))
mb=lambda fs: round(sum(os.path.getsize(OUT+'/'+f) for f in fs)/2**20,1)
print('core',len(corefiles),mb(corefiles),'MB | pa+rare+src+papers',
      mb(['pa.json','rare.json','sources.json','papers.json']),'MB | det',len(detfiles),mb(detfiles),
      'MB | asmc',sum(len(v) for v in asmfiles.values()),mb([f for v in asmfiles.values() for f in v]),'MB')
# pack core, det and asmc as gzip+base64 text (see pack_fast.py); pass --no-pack as a third argument to keep plain JSON
if '--no-pack' not in sys.argv:
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import pack_fast;pack_fast.pack_dir(OUT)
