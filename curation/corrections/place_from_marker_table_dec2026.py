"""Place unplaced records whose listed markers now have a physical position on the record's own chromosome in the atlas
marker table (positions added since the records were imported, e.g. in silico PCR of owner-supplied primers, 90K/35K maps).
Rules: earlier decisions to leave a record unplaced (paralog, arm conflict, rejected) are kept; a marker with several copies on the
chromosome uses the copy nearest the record's other markers, or is skipped if it is the only marker; markers more than 30 Mb apart
are inconsistent and the record stays unplaced; a placement on the wrong arm (arm stated in the note or name) is rejected."""
import json,re,gzip,os,sys,collections
P=os.path.abspath('../curation/pangenome_anchors_dec2026'); sys.path.insert(0,P); cwd=os.getcwd(); os.chdir(P); import relift as R; os.chdir(cwd)
CEN={'1A':215,'1B':237,'1D':166,'2A':326,'2B':344,'2D':264,'3A':316,'3B':346,'3D':237,'4A':264,'4B':303,'4D':185,'5A':252,'5B':199,'5D':188,'6A':283,'6B':323,'6D':211,'7A':360,'7B':308,'7D':336}
M=json.load(gzip.open('../data/markerpos_all.json.gz','rt')); kk=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
h=open('index.html').read(); seeds=list(dict.fromkeys(re.findall(r'"(seed_[a-z0-9_]+\.json)"',h)))
eff={}
for s in seeds:
    try:d=json.load(open(s))
    except:continue
    for r in d.get('reports',[]): eff[r['id']]=s
todo=collections.defaultdict(set)
for i,s in eff.items(): todo[s].add(i)
out=[];skip=collections.Counter()
for s in seeds:
    if s not in todo: continue
    try: raw=open(s).read(); d=json.loads(raw)
    except: continue
    ch_=False
    for r in d['reports']:
        if r['id'] not in todo[s] or r.get('peak') is not None or r.get('start') is not None: continue
        c=r.get('chr'); n=str(r.get('note',''))
        mks=[m.strip() for m in re.split(r'[;,/]|\s[-–]\s|–|\s{2,}|\(|\)',str(r.get('marker') or '')) if m.strip()]
        per=[]
        for m in mks:
            L=M.get(kk(m)) or M.get(kk(m).lstrip('x')) or []
            L=[x for x in L if x[0]==c]
            if L: per.append((m,L))
        if not per: continue
        if re.search(r'left unplaced|paralog|reject',n,re.I): skip['earlier decision kept']+=1; continue
        refs=[x[2] for m,L in per for x in L]; ref='RefSeq v1.0' if 'RefSeq v1.0' in refs else 'RefSeq v2.1'
        per=[(m,sorted({round(x[1],4) for x in L if x[2]==ref})) for m,L in per]; per=[(m,v) for m,v in per if v]
        single=[v[0] for m,v in per if len(v)==1]; pos=[];used=[]
        for m,v in per:
            if len(v)==1: pos.append(v[0]); used.append(f"{m} {v[0]:.3f} Mb")
            elif single:
                ref0=sum(single)/len(single); x=min(v,key=lambda y:abs(y-ref0)); pos.append(x); used.append(f"{m} {x:.3f} Mb (copy nearest the other markers; copies at "+", ".join(f'{y:.2f}' for y in v)+" Mb)")
        if not pos: skip['only a multi-copy marker']+=1; continue
        if max(pos)-min(pos)>30: skip['markers >30 Mb apart']+=1; continue
        arm=None; m_=re.search(r'\barm\s+\d[ABD]([SL])',n) or re.search(r'\d[ABD]([SL])\b',str(r.get('name','')))
        if m_ and c in CEN and ref=='RefSeq v1.0':
            arm=m_.group(1); cen=CEN[c]
            if (arm=='S' and min(pos)>cen) or (arm=='L' and max(pos)<cen): skip['wrong arm']+=1; continue
        s0,e0=min(pos),max(pos)
        if s0==e0: r['peak']=s0; a={'chr':c,'flag':'as_reported','peak':s0}
        else: r['start'],r['end']=s0,e0; a={'chr':c,'flag':'as_reported','start':s0,'end':e0}
        r['ref']=ref; r.setdefault('asm',{})[ref]=a
        if ref=='RefSeq v1.0':
            res=R.L.lift(c,s0,e0,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
            if 'start' in res:
                if s0==e0: o['peak']=res['start']
                else: o['start'],o['end']=res['start'],res['end']
            r['asm']['RefSeq v2.1']=o
        r['grade']='C'; r['note']=n.rstrip()+f" Placed in silico (Dec 2026) from the positions of its markers on {c} in the atlas marker table ({ref}): "+"; ".join(used)+"."
        out.append((s,r['id'],c,s0,e0)); ch_=True
    if ch_:
        cc='\n' not in raw.strip(); json.dump(d,open(s,'w'),ensure_ascii=False,**({'separators':(',',':')} if cc else {}))
print('placed',len(out),collections.Counter(o[0] for o in out)); print('not placed',dict(skip))
json.dump(out,open('/tmp/placed_dec10.json','w'))
