"""Place chromosome-only records whose marker is an iSelect 90K / BobWhite / Kukri / Excalibur / RAC875 / Tdurum / wsnp / IWB SNP, using the RefSeq v1.0 alignment of its
probe sequence (iselect_all.tdt.gz; IWB -> name via the durum consensus map pbi12288 Table S2) on the chromosome the source stated (aln_relaxed.py + post_iselect.py).
Several markers must span <= 20 Mb. python3 -I place_probe.py <dump_dir> <Map_dir> [--apply]"""
import json,glob,re,sys,gzip,csv,collections,openpyxl
sys.path.insert(0,'curation/liftover_tools'); import liftover_atlas as L
DUMP,MAP=sys.argv[1],sys.argv[2];APPLY='--apply' in sys.argv
T={r['Marker'].lower():r for r in csv.DictReader(gzip.open('curation/dart_positions_dec2026/snp_probe_positions_refseq_v1.tsv.gz','rt'),delimiter='\t')}
isel=set();bs=set()
for i,l in enumerate(gzip.open(MAP+'/iselect_all.tdt.gz','rt')):
    a=l.rstrip('\n').split('\t')
    if i: isel.add(a[1].lower()); a[3] and bs.add(a[3].lower())
iwb={}
for r in openpyxl.load_workbook(MAP+'/pbi12288-sup-0005-tables2.xlsx',read_only=True).worksheets[0].iter_rows(values_only=True):
    if r[2] and str(r[2]).startswith('IWB') and r[3] and not str(r[3]).startswith('='): iwb[str(r[2]).lower()]=str(r[3]).lower()
c=json.load(gzip.open('curation/liftover_tools/_ref_cache.json.gz','rt'))
v21={g:tuple(v) for g,v in c['v21'].items()};anc=collections.defaultdict(list)
for g,(ch,p) in c['ref'].items(): anc[ch].append((g,(ch,p)))
R=[]
for f in sorted(glob.glob(DUMP+'/part*.json')):
    x=json.load(open(f));R+=x if isinstance(x,list) else x['reports']
def placed(r):
    a=(r.get('asm') or {}).get('RefSeq v2.1') or {}
    return a.get('peak') not in (None,'') or a.get('start') not in (None,'')
PL={};sk=collections.Counter()
for r in R:
    if str(r['id']).startswith('PA_') or placed(r): continue
    pts=[];seen=False
    for t in set(re.split(r'[\s,;/–|]+',str(r.get('marker') or '')+' '+str(r.get('name') or ''))):
        tl=t.lower().strip('()');k=None
        if tl in isel:k=tl
        elif tl in iwb and iwb[tl] in isel:k=iwb[tl]
        else:
            b=re.sub(r'_\d+$','',tl)
            if b in bs:k='bs:'+b
        if not k: continue
        seen=True;h=T.get(k)
        if h and h['RefSeq v1.0 chromosome']==r.get('chr'): pts.append((int(h['Start (bp)'])/1e6,int(h['End (bp)'])/1e6,k))
    if not seen: continue
    if not pts: sk['probe not aligned on the stated chromosome']+=1;continue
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
        if 'SNP probe alignment' not in (r.get('curation') or ''): r['curation']=(r.get('curation') or '')+' | placed from the RefSeq v1.0 alignment of the probe sequence of '+', '.join(ms)+' (SNP probe alignment, Dec 2026)'
        if r.get('grade') in (None,''): r['grade']='C'
        ch=True;n+=1
    if ch and APPLY: open(fn,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')) if compact else json.dumps(d,ensure_ascii=False))
print('record copies placed',n)
