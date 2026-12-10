"""Place Xu et al. 2022 TAG QTL (seed_sx17) by in-silico PCR of the paper's own primers (ESM2 Table S3) on IWGSC RefSeq v1.0 D chromosomes
(epcr.py, 3' 15-base exact anchor, product 50-1500 bp), and public SSRs via the atlas marker table."""
import json,glob,gzip,re,os,sys,collections
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'; MF='/home/claude/wheatnhr-atlas/data/markerpos_all.json.gz'
H=collections.defaultdict(list)
for f in glob.glob('epcr/hits_*.json'):
    for m,ch,s,e,ln,m1,m2 in json.load(open(f)): H[m].append((ch,s,e,ln,m1+m2))
M=json.load(gzip.open(MF,'rt')); kk=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
d=json.load(open(W+'seed_sx17.json')); n=0; left=[]
for r in d['reports']:
    m,ch=r['marker'],r['chr']; h=sorted([x for x in H.get(m,[]) if x[0]==ch],key=lambda x:(x[4],x[1]))
    base=r['note'].split(' Marker primers (Table S3)')[0].split(' Marker not in the atlas')[0]
    pos=None
    if h:
        x=h[0]; pos=round((x[1]+x[2])/2/1e6,6)
        alt=f"; other products on {ch}: "+', '.join(f"{y[1]/1e6:.3f} Mb ({y[3]} bp)" for y in h[1:]) if len(h)>1 else ''
        src=f"Placed by in silico PCR of the study's own primer pair (Table S3) on IWGSC RefSeq v1.0: product {ch} {x[1]}-{x[2]} ({x[3]} bp, {x[4]} primer mismatches){alt}. Only the D-genome chromosomes were searched."
    else:
        L=[y for y in (M.get(kk(m)) or M.get(kk(m)[1:]) or []) if y[0]==ch and y[2]=='RefSeq v1.0']
        if L: pos=L[0][1]; src=f"Placed from the atlas marker table ({L[0][3]}; RefSeq v1.0)."
    if pos is None: left.append(m); continue
    res=R.L.lift(ch,pos,pos,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
    if 'start' in res: o['peak']=res['start']
    r.update(peak=pos,start=None,end=None,ref='RefSeq v1.0',grade='B',note=base+' '+src,asm={'RefSeq v1.0':{'chr':ch,'flag':'as_reported','peak':pos},'RefSeq v2.1':o}); n+=1
json.dump(d,open(W+'seed_sx17.json','w'),ensure_ascii=False,separators=(',',':'))
# unique products of the study's markers go into the marker table
add=0
for m,h in H.items():
    if len(h)==1 and m[0]!='X' and kk(m) not in M:
        x=h[0]; M[kk(m)]=[[x[0],round((x[1]+x[2])/2/1e6,6),'RefSeq v1.0','in-silico PCR of Xu et al. 2022 TAG primers (this atlas)']]; add+=1
json.dump(M,gzip.open(MF,'wt')); print('placed',n,'of',len(d['reports']),'unplaced markers',sorted(set(left)),'marker table +',add)
