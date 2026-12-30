"""Place chromosome-only atlas records (no position on RefSeq v1.0 or v2.1) from the markers they name, using
(1) a marker with a known RefSeq v1.0 position on the chromosome the record states (anchors.py, tables already in the repo),
(2) interpolation on the two new genetic maps of 30 Dec 2026 (Consensus_map_2026, Maccaferri et al. 2015) between markers that have a position.
Rules as in consensus_maps_nov25: hit on the stated chromosome only; anchors out of collinear order dropped; a query marker takes the Mb range of anchors
within 1 cM (>=2) or its two flanking anchors (each within 2 cM); ranges > 10 Mb not used; several markers give an interval when <= 30 Mb apart.
python3 -I place_new.py <dump_dir> [--apply]"""
import json,glob,re,sys,bisect,collections,pandas as pd
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import anchors as AN, note as NT_
DUMP=sys.argv[1]; APPLY='--apply' in sys.argv
keys=AN.keys
A=AN.build()
NT=AN.new_tables(A)                      # Liu 2024 (v2.1 lifted to v1.0), Data Sheet 3 (v2.0 = v2.1 lifted), Hu 2021 (v1.0)
for fn,(conv,rate,tot) in NT.items():
    if tot and rate<0.9: print('table not used (agreement with older tables too low):',fn); continue
    for name,ch,mb,src in conv:
        for k in keys(name): A[k].add((ch,round(mb,4),src+' (30 Dec 2026)'))
M=pd.read_csv('/home/claude/work/m30/maps_parsed.tsv',sep='\t')
O=pd.read_csv('/home/claude/wheatnhr-atlas/curation/consensus_maps_nov25/consensus_maps_anchored.tsv.gz',sep='\t')[['map','chr','marker','cM']]
O=O[O.chr.isin(sorted(set(M.chr)))].dropna(subset=['cM'])
M=pd.concat([M,O],ignore_index=True)    # the older consensus maps are re-anchored with the full position table
def anch(name,ch):
    e=AN.encoded(name)
    if e and e[0]==ch: return [(e[1],'name carries the position')]
    out=set()
    for k in keys(name):
        for c,mb,src in A.get(k,()):
            if c==ch: out.add((mb,src))
    return sorted(out)
# anchors on the new maps
def lis(v):
    tails=[];prev=[-1]*len(v)
    for i,x in enumerate(v):
        j=bisect.bisect_right([v[t] for t in tails],x)
        if j==len(tails): tails.append(i)
        else: tails[j]=i
        prev[i]=tails[j-1] if j>0 else -1
    out=[];i=tails[-1] if tails else -1
    while i>=0: out.append(i);i=prev[i]
    return set(out)
MB=[]
for r in M.itertuples():
    a=anch(r.marker,r.chr); MB.append(sorted(x[0] for x in a)[len(a)//2] if a and max(x[0] for x in a)-min(x[0] for x in a)<=10 else None)
M['Mb']=MB
CLEAN={};IDX=collections.defaultdict(list)
for (mp,ch),g in M[M.Mb.notna()].groupby(['map','chr']):
    g=g.sort_values(['cM','Mb']);v=list(g.Mb)
    if len(v)<15: continue
    if pd.Series(v).corr(pd.Series(list(g.cM)),method='spearman')<0: v=[-x for x in v]
    c=g.iloc[sorted(lis(v))]; CLEAN[(mp,ch)]=(list(c.cM),list(c.Mb))
for r in M[M.Mb.isna()].itertuples():
    for k in keys(r.marker): IDX[(r.chr,k)].append((r.map,r.cM))
print('maps:',M.groupby('map').size().to_dict(),'anchored',M[M.Mb.notna()].groupby('map').size().to_dict(),'collinear anchors',{k:len(v[0]) for k,v in list(CLEAN.items())[:0]})
def place_one(mp,ch,cm):
    if (mp,ch) not in CLEAN: return None
    cms,mbs=CLEAN[(mp,ch)]
    w=[mbs[i] for i,c in enumerate(cms) if abs(c-cm)<=1]
    if len(w)>=2: lo,hi,how=min(w),max(w),f'{len(w)} anchors within 1 cM'
    else:
        i=bisect.bisect_left(cms,cm)
        if i==0 or i==len(cms) or cm-cms[i-1]>2 or cms[i]-cm>2: return None
        lo,hi=sorted([mbs[i-1],mbs[i]]);how=f'flanking anchors at {cms[i-1]:.1f} and {cms[i]:.1f} cM'
    if hi-lo>10: return None
    return (round(lo,4),round(hi,4),f'{mp} {cm:.1f} cM, {how}')
def interp(name,ch):
    P=[]
    for k in keys(name):
        for mp,cm in IDX.get((ch,k),()):
            p=place_one(mp,ch,cm)
            if p: P.append(p)
    if not P: return None
    P.sort(key=lambda p:p[1]-p[0]);b=P[0]
    for p in P[1:]:
        if p[0]>b[1]+20 or p[1]<b[0]-20: return None
    return b
CEN={'1A':215,'1B':237,'1D':166,'2A':326,'2B':344,'2D':264,'3A':316,'3B':346,'3D':237,'4A':264,'4B':303,'4D':185,'5A':252,'5B':199,'5D':188,'6A':283,'6B':323,'6D':211,'7A':360,'7B':308,'7D':336}
def split_markers(s):
    out=[]
    for x in re.split(r'[;,/]| and |–|—| - |\s+',s or ''):
        x=x.strip()
        if len(x)<4 or not re.search(r'[A-Za-z]',x) and len(x)<6 or not re.search(r'\d',x): continue
        if AN.encoded(x): continue            # position-named markers belong to place_encoded.py (assembly checked there)
        out.append(x)
    return out
def arm_of(r):
    t=' '.join([str(r.get('name') or ''),str(r.get('note') or '')])
    m=re.findall(r'(?<![0-9A-Za-z])'+r['chr']+r'([SL])(?![a-z])',t)
    return m[0] if len(set(m))==1 else None
R=[]
for f in sorted(glob.glob(DUMP+'/part*.json')):
    x=json.load(open(f));R+=x if isinstance(x,list) else x['reports']
def pl(r,k):
    a=(r.get('asm') or {}).get(k) or {}
    return a.get('peak') not in (None,'') or a.get('start') not in (None,'')
PL={};sk=collections.Counter();how=collections.Counter()
for r in R:
    a_=r.get('asm') or {}
    if isinstance(a_,dict) and a_.get('_note'): sk['asm note: position on another assembly or deliberately not placed']+=1;continue
    if str(r['id']).startswith('PA_') or pl(r,'RefSeq v2.1') or pl(r,'RefSeq v1.0') or r.get('peak') not in (None,'') or r.get('start') not in (None,''): continue
    ch=r.get('chr')
    if re.search(r'reject|not placed|deliberately',' '.join(str(r.get(k) or '') for k in ('note','curation')),re.I): sk['note says rejected / not placed']+=1;continue
    if ch not in CEN: sk['no chromosome']+=1;continue
    toks=split_markers(r.get('marker'))
    if not toks: sk['no marker named']+=1;continue
    P=[];seen=False
    for t in toks:
        a=anch(t,ch)
        if a:
            mbs=[x[0] for x in a]
            if max(mbs)-min(mbs)<=10: P.append((t,min(mbs),max(mbs),'position table ('+a[0][1]+')'));continue
        q=interp(t,ch)
        if q: P.append((t,q[0],q[1],'interpolated on the '+q[2]))
    if not P: sk['no position for the markers named']+=1;continue
    lo=min(p[1] for p in P);hi=max(p[2] for p in P)
    if hi-lo>30: sk['markers >30 Mb apart: skipped']+=1;continue
    arm=arm_of(r)
    if arm and ((arm=='S' and lo>CEN[ch]+15) or (arm=='L' and hi<CEN[ch]-15)): sk['rejected: arm opposite to the one stated']+=1;continue
    PL[r['id']]=(ch,lo,hi,P)
    for p in P: how[p[3].split(' (')[0].split(' on the ')[0]+(' '+p[3].split('on the ')[1].split(' ')[0] if 'on the' in p[3] else '')]+=1
print('placed',len(PL),dict(sk));print(how)
json.dump({k:[v[0],v[1],v[2],v[3]] for k,v in PL.items()},open('/home/claude/work/m30/proposals.json','w'))

# ---- leave-one-out check of the interpolation: take anchored markers, hide each, interpolate from the others
import random
random.seed(7);err=[];tot=0
for (mp,ch),(cms,mbs) in CLEAN.items():
    n=len(cms)
    for i in random.sample(range(n),min(60,n)):
        c2=cms[:i]+cms[i+1:];m2=mbs[:i]+mbs[i+1:];cm=cms[i];tot+=1
        w=[m2[j] for j,c in enumerate(c2) if abs(c-cm)<=1]
        if len(w)>=2: lo,hi=min(w),max(w)
        else:
            k=bisect.bisect_left(c2,cm)
            if k==0 or k==len(c2) or cm-c2[k-1]>2 or c2[k]-cm>2: continue
            lo,hi=sorted([m2[k-1],m2[k]])
        if hi-lo>10: continue
        err.append(0 if lo<=mbs[i]<=hi else min(abs(mbs[i]-lo),abs(mbs[i]-hi)))
import statistics
if err: print(f'leave-one-out: {len(err)} of {tot} anchored markers interpolated; true position inside the range for {sum(e==0 for e in err)/len(err):.3f}; within 5 Mb of the range {sum(e<=5 for e in err)/len(err):.3f}; within 10 Mb {sum(e<=10 for e in err)/len(err):.3f}; median miss {statistics.median(err):.2f} Mb')

# ---- apply
if APPLY:
    import gzip
    sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/liftover_tools'); import liftover_atlas as L
    c=json.load(gzip.open('/home/claude/wheatnhr-atlas/curation/liftover_tools/_ref_cache.json.gz','rt'))
    v21={g:tuple(v) for g,v in c['v21'].items()};anc=collections.defaultdict(list)
    for g,(ch_,p) in c['ref'].items(): anc[ch_].append((g,(ch_,p)))
    n=0;os_=__import__('os')
    for fn in sorted(glob.glob('/home/claude/wheatnhr-atlas/web/seed_*.json')):
        raw=open(fn,encoding='utf-8').read();d=json.loads(raw);chg=False;compact=json.dumps(d,ensure_ascii=False,separators=(',',':'))==raw.rstrip('\n')
        for r in d['reports']:
            v=PL.get(r['id'])
            if not v: continue
            if r.get('peak') not in (None,'') or r.get('start') not in (None,'') or (r.get('asm') or {}).get('_note'): continue   # changed since the dump
            chn,lo,hi,pts=v;mid=round((lo+hi)/2,6);r['ref']='RefSeq v1.0';r['peak']=mid
            a={'chr':chn,'flag':'as_reported','peak':mid}
            if hi-lo>0.01: r['start']=round(lo,6);r['end']=round(hi,6);a['start']=r['start'];a['end']=r['end']
            r['asm']={'RefSeq v1.0':a};res=L.lift(chn,mid,mid,anc,v21)
            if 'start' in res: r['asm']['RefSeq v2.1']={'chr':chn,'flag':'converted from RefSeq v1.0','peak':res['start']}
            note=' | '+NT_.build(pts,split_markers(r.get('marker')))
            if NT_.TAG not in (r.get('curation') or ''): r['curation']=((r.get('curation') or '')+note).strip(' |')
            if r.get('grade') in (None,''): r['grade']='C'
            chg=True;n+=1
        if chg: open(fn,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')) if compact else json.dumps(d,ensure_ascii=False))
    print('record copies placed (applied):',n)
