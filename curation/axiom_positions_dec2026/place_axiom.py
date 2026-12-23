"""Place chromosome-only records whose marker (or locus name) is an Axiom AX- probe, from two RefSeq v1.0 position tables in the owner's Downloads/Map:
 - PBI-18-1354-s005.txt   (Sun et al. 2020, Plant Biotechnol J 18:1354: Wheat 660K array, 617,971 SNPs, chromosome + physical position)
 - pbi13361-sup-0007-tables6.xlsx (35K / 660K / 820K arrays, SNP_id, Chr, SNP_pos, gene)
Rule: a probe counts only when it lies on the chromosome the source itself stated; several probes span <= 30 Mb (else the first probe is used).
python3 -I place_axiom.py <dump_dir> <Map_dir> [--apply]"""
import json,gzip,glob,re,sys,collections,openpyxl
sys.path.insert(0,'curation/liftover_tools'); import liftover_atlas as L
DUMP,MAP=sys.argv[1],sys.argv[2];APPLY='--apply' in sys.argv
ax=collections.defaultdict(list)
for i,l in enumerate(open(MAP+'/PBI-18-1354-s005.txt')):
    a=l.split()
    if i and len(a)>=3: ax[a[0]].append((a[1].replace('chr',''),int(a[2])))
n660=len(ax)
ws=openpyxl.load_workbook(MAP+'/pbi13361-sup-0007-tables6.xlsx',read_only=True).active
add=0
for i,r in enumerate(ws.iter_rows(values_only=True)):
    if i and r[0] and r[0] not in ax and r[2]:
        ax[r[0]].append((str(r[1]).replace('chr',''),int(r[2])));add+=1
print('AX positions: 660K table',n660,'+ from the 35K/820K table',add)
with gzip.open('curation/axiom_positions_dec2026/axiom_positions_refseq_v1.tsv.gz','wt') as f:
    for k,v in ax.items(): f.write(f'{k}\t{v[0][0]}\t{v[0][1]}\n')
c=json.load(gzip.open('curation/liftover_tools/_ref_cache.json.gz','rt'))
v21={g:tuple(v) for g,v in c['v21'].items()};anc=collections.defaultdict(list)
for g,(ch,p) in c['ref'].items(): anc[ch].append((g,(ch,p)))
R=[]
for f in sorted(glob.glob(DUMP+'/part*.json')):
    x=json.load(open(f));R+=x if isinstance(x,list) else x['reports']
placed=lambda r:((r.get('asm') or {}).get('RefSeq v2.1') or {}).get('start') not in (None,'') or ((r.get('asm') or {}).get('RefSeq v2.1') or {}).get('peak') not in (None,'')
AX=re.compile(r'AX-\d{8,9}');PL={};skip=collections.Counter()
for r in R:
    if str(r['id']).startswith('PA_') or placed(r): continue
    ids=list(dict.fromkeys(AX.findall(str(r.get('marker') or ''))+AX.findall(str(r.get('name') or ''))))
    if not ids: continue
    pts=[]
    for m in ids:
        for ch,bp in ax.get(m,[]):
            if ch==r.get('chr'): pts.append(bp/1e6);break
    if not pts: skip['probe not in tables or on another chromosome']+=1;continue
    if max(pts)-min(pts)>30: pts=pts[:1];skip['span>30 Mb, first probe used']+=1
    PL[r['id']]=(r['chr'],min(pts),max(pts),ids[:3])
print('records placed',len(PL),dict(skip))
n=0
for fn in sorted(glob.glob('web/seed_*.json')):
    raw=open(fn,encoding='utf-8').read();d=json.loads(raw);ch=False;compact=json.dumps(d,ensure_ascii=False,separators=(',',':'))==raw.rstrip('\n')
    for r in d['reports']:
        v=PL.get(r['id'])
        if not v: continue
        chn,lo,hi,ms=v;mid=round((lo+hi)/2,6);r['ref']='RefSeq v1.0';r['peak']=mid
        if hi>lo: r['start']=round(lo,6);r['end']=round(hi,6)
        a={'chr':chn,'flag':'as_reported','peak':mid}
        if hi>lo: a['start']=round(lo,6);a['end']=round(hi,6)
        r['asm']={'RefSeq v1.0':a};res=L.lift(chn,mid,mid,anc,v21)
        if 'start' in res: r['asm']['RefSeq v2.1']={'chr':chn,'flag':'converted from RefSeq v1.0','peak':res['start']}
        if 'Axiom probe position' not in (r.get('curation') or ''): r['curation']=(r.get('curation') or '')+' | placed from the physical position of Axiom probe '+', '.join(ms)+' (Axiom probe position, Dec 2026)'
        if r.get('grade') in (None,''): r['grade']='C'
        ch=True;n+=1
    if ch and APPLY: open(fn,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')) if compact else json.dumps(d,ensure_ascii=False))
print('record copies placed',n)
