"""Place chromosome-only records whose marker/name is a DArT (wPt/tPt/rPt) or DArTseq clone that was sequence-aligned to RefSeq v1.0
(curation/dart_positions_nov25: map 4.0 tags + wPt clones + Sansaloni 2020 MOESM7 tags). A hit is used only when it lies on the chromosome the source stated;
ambiguous multi-chromosome hits are skipped; several markers must span <= 20 Mb.
python3 -I place_dart.py <dump_dir> [--apply] [--extra tsv]"""
import json,glob,re,sys,gzip,csv,collections
sys.path.insert(0,'curation/liftover_tools'); import liftover_atlas as L
DUMP=sys.argv[1];APPLY='--apply' in sys.argv
T={}
files=['curation/dart_positions_nov25/dart_marker_positions_refseq_v1.tsv.gz']+(['curation/dart_positions_dec2026/dart_extra_positions_refseq_v1.tsv.gz'] if glob.glob('curation/dart_positions_dec2026/dart_extra_positions_refseq_v1.tsv.gz') else [])
for fn in files:
    for r in csv.DictReader(gzip.open(fn,'rt'),delimiter='\t'): T[r['Marker'].lower()]=r
print('table',len(T))
OK=('unique','map chromosome copy chosen','unique region')
c=json.load(gzip.open('curation/liftover_tools/_ref_cache.json.gz','rt'))
v21={g:tuple(v) for g,v in c['v21'].items()};anc=collections.defaultdict(list)
for g,(ch,p) in c['ref'].items(): anc[ch].append((g,(ch,p)))
R=[]
for f in sorted(glob.glob(DUMP+'/part*.json')):
    x=json.load(open(f));R+=x if isinstance(x,list) else x['reports']
def placed(r):
    a=(r.get('asm') or {}).get('RefSeq v2.1') or {}
    return a.get('peak') not in (None,'') or a.get('start') not in (None,'')
WP=re.compile(r'(?<![A-Za-z])([wtr]Pt)[-_ ]?(\d{1,6})(?!\d)',re.I)
NUM=re.compile(r'(?<![\w.:])(\d{6,8})(?![\w.:]*\d)(?!:)')
PL={};sk=collections.Counter()
for r in R:
    if str(r['id']).startswith('PA_') or placed(r): continue
    t=str(r.get('marker') or '')+' '+str(r.get('name') or '')
    if re.search(r'AX-|BS0|rs\d|wsnp|Kukri|BobWhite|Excal|Tdurum',t): pass
    keys=[(a.lower()+'-'+b) for a,b in WP.findall(t)]+NUM.findall(t)
    if not keys: continue
    pts=[]
    for k in dict.fromkeys(keys):
        h=T.get(k)
        if not h: continue
        if not any(h['Status'].startswith(s) for s in OK): continue
        if h['RefSeq v1.0 chromosome']!=r.get('chr'): continue
        pts.append((int(h['Start (bp)'])/1e6,int(h['End (bp)'])/1e6,k))
    if not pts: sk['no accepted hit on the stated chromosome']+=1;continue
    lo=min(p[0] for p in pts);hi=max(p[1] for p in pts)
    if hi-lo>20: sk['span>20 Mb']+=1;continue
    PL[r['id']]=(r['chr'],lo,hi,[p[2] for p in pts][:3])
print('placed',len(PL),dict(sk))
n=0
for fn in sorted(glob.glob('web/seed_*.json')):
    raw=open(fn,encoding='utf-8').read();d=json.loads(raw);ch=False;compact=json.dumps(d,ensure_ascii=False,separators=(',',':'))==raw.rstrip('\n')
    for r in d['reports']:
        v=PL.get(r['id'])
        if not v: continue
        chn,lo,hi,ms=v;mid=round((lo+hi)/2,6);r['ref']='RefSeq v1.0';r['peak']=mid
        a={'chr':chn,'flag':'as_reported','peak':mid}
        if hi-lo>0.01: r['start']=round(lo,6);r['end']=round(hi,6);a['start']=r['start'];a['end']=r['end']
        r['asm']={'RefSeq v1.0':a};res=L.lift(chn,mid,mid,anc,v21)
        if 'start' in res: r['asm']['RefSeq v2.1']={'chr':chn,'flag':'converted from RefSeq v1.0','peak':res['start']}
        if 'DArT tag alignment' not in (r.get('curation') or ''): r['curation']=(r.get('curation') or '')+' | placed from the RefSeq v1.0 alignment of DArT tag '+', '.join(ms)+' (DArT tag alignment, Dec 2026)'
        if r.get('grade') in (None,''): r['grade']='C'
        ch=True;n+=1
    if ch and APPLY: open(fn,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')) if compact else json.dumps(d,ensure_ascii=False))
print('record copies placed',n)
