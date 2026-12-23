"""Place chromosome-only atlas records from the owner's marker files (Downloads/Map), always on the chromosome the source stated (a hit elsewhere never moves a record):
 1. WM-800 SNP map physical positions (File_D, Alaux 2018 = RefSeq v1.0; 96% agree with the 660K table) and QTL-hotspot flanking markers (Table 1)  -> marker_tables_dec2026/
 2. Wheat_Marker_Catalogue.xlsx sheets Physical SSR / MAS / DArT (RefSeq v1.0 coordinates)                                                  -> phys_positions.tsv
 3. catalogue Consensus 90K / DArT / PCR sequences aligned to the stated chromosome (minimap2 sr; >=80% of the sequence at >=92% identity)  -> hits_<chr>.json
 4. in-silico PCR of the SSR primer pairs not scanned before (catalogue SSR / SSR reference, durum consensus map Table S2, SSR_marker_sequences) -> out_<chr>.json
Several markers of one record must span <= 20 Mb (one in-silico PCR marker: several products within 10 Mb -> best; further apart -> left unplaced).
python3 -I place_catalogue.py <dump_dir> <scratch_dir_with_results> [--apply]   (run from the repo root)"""
import json,glob,re,sys,gzip,collections
sys.path.insert(0,'curation/liftover_tools'); import liftover_atlas as L
DUMP,SC=sys.argv[1],sys.argv[2];APPLY='--apply' in sys.argv
norm=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
def keys(t):
    t=str(t).strip();k={norm(t)};n=norm(t)
    if n.startswith('x'): k.add(n[1:])
    b=re.sub(r'_\d+$','',t.lower()); k.add(norm(b))
    if norm(b).startswith('x'): k.add(norm(b)[1:])
    m=re.match(r'^x?([a-z]+)(\d+)(?:[.\-][\dab]+)?$',b)
    if m: k.add(m.group(1)+m.group(2))
    return {x for x in k if len(x)>2}
POS=collections.defaultdict(list)   # key -> [(chr,start_bp,end_bp,source,detail,grade)]
def addpos(name,ch,s,e,src,detail,grade='C',extra_keys=()):
    ch=str(ch).upper().replace('CHR','')
    for k in keys(name)|set(extra_keys): POS[k].append((ch,int(s),int(e),src,detail,grade))
n1=0
for l in list(gzip.open('curation/marker_tables_dec2026/marker_positions_tables_refseq.tsv.gz','rt'))[1:]:
    k,ch,s,e,src=l.rstrip('\n').split('\t')
    if src.startswith('WM-800') or src.startswith('QTL hotspot'): addpos(k,ch,s,e,'WM-800 SNP map' if src.startswith('WM') else 'QTL hotspot flanking marker table',k);n1+=1
n2=0
for l in open(SC+'/phys_positions.tsv'):
    nm,ch,s,e,sh=l.rstrip('\n').split('\t')
    ex=[norm('d'+nm),norm(nm)] if sh=='Physical DArT' else []
    for part in nm.split('/'): addpos(part,ch,s,e,'catalogue '+sh,nm,'C',ex);n2+=1
n3=0
for f in sorted(glob.glob(SC+'/hits_*.json')):
    ch=f.split('hits_')[1][:-5]
    for h,hs in json.load(open(f)).items():
        m=h.split('|')[0];sc=[(mlen-nm,rs,re_,st,mlen/blen) for rs,re_,st,mlen,blen,nm,qs,qe,ql in hs if (qe-qs)>=0.8*ql and mlen/blen>=0.92]
        sc.sort(reverse=True)
        if not sc: continue
        top=[x for x in sc if x[0]>=sc[0][0]-2]
        if len(top)>1 and max(x[1] for x in top)-min(x[1] for x in top)>2e6: continue
        addpos(m,ch,top[0][1]+1,top[0][2],'catalogue sequence alignment',m,'C');n3+=1
n4=0;EP=collections.defaultdict(list)
for f in sorted(glob.glob(SC+'/out_*.json')):
    ch=f.split('out_')[1][:-5]
    for m,s,e,ln,mf,mr in json.load(open(f)): EP[(m,ch)].append((s,e,ln,mf,mr))
for (m,ch),ps in EP.items():
    ps.sort(key=lambda p:(p[3]+p[4],p[2]))
    if max(p[0] for p in ps)-min(p[0] for p in ps)>10_000_000: continue
    s,e,ln,mf,mr=ps[0];addpos(m,ch,s+1,e,'in-silico PCR',f'{ln} bp product'+(f', {mf+mr} mismatches outside the 3-prime anchor' if mf+mr else '')+('' if len(ps)==1 else f'; best of {len(ps)} products within 10 Mb'),'B');n4+=1
print('position sets: WM-800/hotspot',n1,'catalogue physical',n2,'aligned',n3,'in-silico PCR',n4)
c=json.load(gzip.open('curation/liftover_tools/_ref_cache.json.gz','rt'))
v21={g:tuple(v) for g,v in c['v21'].items()};anc=collections.defaultdict(list)
for g,(ch,p) in c['ref'].items(): anc[ch].append((g,(ch,p)))
R=[]
for f in sorted(glob.glob(DUMP+'/part*.json')): R+=json.load(open(f))
def placed(r):
    a=(r.get('asm') or {}).get('RefSeq v2.1') or {}
    return a.get('peak') not in (None,'') or a.get('start') not in (None,'')
PL={};sk=collections.Counter();src=collections.Counter()
for r in R:
    if str(r['id']).startswith('PA_') or placed(r) or not r.get('chr'): continue
    ch=str(r['chr']).upper();pts=[];seen=False
    toks=set(re.split(r'[\s,;/–|()+]+',str(r.get('marker') or '')+' '+str(r.get('name') or '')))
    for t in list(toks):
        if re.match(r'^x?[a-z]+\d+[a-z]*-x?[a-z]+\d',t,flags=re.I): toks|=set(re.split(r'-(?=x?[a-z]+\d)',t,flags=re.I))
    for t in toks:
        if not t: continue
        cand=[]
        for k in keys(t): cand+=POS.get(k,[])
        if not cand: continue
        seen=True;here=[p for p in set(cand) if p[0]==ch]
        if not here: continue
        # prefer the most specific source (physical/probe) and require one locus (<=10 Mb)
        if max(p[1] for p in here)-min(p[1] for p in here)>10_000_000: sk['same marker, loci >10 Mb apart']+=1;continue
        order=['catalogue Physical SSR','catalogue Physical MAS','catalogue Physical DArT','WM-800 SNP map','QTL hotspot flanking marker table','catalogue sequence alignment','in-silico PCR']
        here.sort(key=lambda p:order.index(p[3]) if p[3] in order else 9)
        pts.append((here[0][1]/1e6,here[0][2]/1e6,t,here[0]))
    if not seen: continue
    if not pts: sk['marker known, no hit on the stated chromosome']+=1;continue
    lo=min(p[0] for p in pts);hi=max(p[1] for p in pts)
    if hi-lo>20: sk['span>20 Mb']+=1;continue
    PL[r['id']]=(r['chr'],lo,hi,pts);src[pts[0][3][3]]+=1
print('placed',len(PL),dict(sk),dict(src))
n=0
for fn in sorted(glob.glob('web/seed_*.json')):
    raw=open(fn,encoding='utf-8').read();d=json.loads(raw);chg=False;compact=json.dumps(d,ensure_ascii=False,separators=(',',':'))==raw.rstrip('\n')
    for r in d['reports']:
        v=PL.get(r['id'])
        if not v: continue
        chn,lo,hi,pts=v;mid=round((lo+hi)/2,6);r['ref']='RefSeq v1.0';r['peak']=mid
        a={'chr':chn,'flag':'as_reported','peak':mid}
        if hi-lo>0.01: r['start']=round(lo,6);r['end']=round(hi,6);a['start']=r['start'];a['end']=r['end']
        r['asm']={'RefSeq v1.0':a};res=L.lift(chn,mid,mid,anc,v21)
        if 'start' in res: r['asm']['RefSeq v2.1']={'chr':chn,'flag':'converted from RefSeq v1.0','peak':res['start']}
        how=sorted({p[3][3]+(' ('+p[3][4]+')' if p[3][3]=='in-silico PCR' else '') for p in pts})
        if 'marker file placement' not in (r.get('curation') or ''): r['curation']=((r.get('curation') or '')+' | placed on RefSeq v1.0 from '+'; '.join(how)+' for '+', '.join(sorted({p[2] for p in pts})[:3])+' (marker file placement, Dec 2026)').strip(' |')
        if r.get('grade') in (None,''): r['grade']='B' if all(p[3][5]=='B' for p in pts) else 'C'
        chg=True;n+=1
    if chg and APPLY: open(fn,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')) if compact else json.dumps(d,ensure_ascii=False))
print('record copies placed',n,'(applied)' if APPLY else '(dry run)')
