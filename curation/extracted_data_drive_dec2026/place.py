import json,sys,os,collections,gzip,glob
R0='/home/claude/wheatnhr-atlas/'
sys.path.insert(0,R0+'curation/liftover_tools');import liftover_atlas as L
c=json.load(gzip.open(R0+'curation/liftover_tools/_ref_cache.json.gz','rt'))
ref={g:tuple(v) for g,v in c['ref'].items()};v21={g:tuple(v) for g,v in c['v21'].items()}
anc=collections.defaultdict(list);[anc[ch].append((g,(ch,p))) for g,(ch,p) in ref.items()]
D=json.load(open('dx.json'));R=D['recs'];st=collections.Counter()
for r in R:
    if r['start'] is None or r['ref']!='RefSeq v1.0': continue
    s,e=r['start'],r['end']; iv=e!=s
    res=L.lift(r['chr'],s,e,anc,v21); o={'chr':res.get('chr'),'flag':res['flag']}
    if 'start' in res: o.update({'start':res['start'],'end':res['end']} if iv else {'peak':res['start']})
    r['asm']['RefSeq v2.1']=o; st[res['flag']]+=1
print(st)
W=R0+'web/'
for f in glob.glob(W+'seed_dx*.json'): os.remove(f)
n=0;files=[];chunk=[];size=0
def flush():
    global n,chunk,size; n+=1; f=f'seed_dx{n:02d}.json'; used={r['source'] for r in chunk}
    json.dump({'reports':chunk,'sources':{k:v for k,v in D['srcs'].items() if k in used}},open(W+f,'w'),ensure_ascii=False,separators=(',',':')); files.append(f); chunk=[]; size=0
for r in R:
    chunk.append(r); size+=len(json.dumps(r,ensure_ascii=False))+ (950 if r['start'] is not None else 0)
    if size>3.6e6: flush()
if chunk: flush()
json.dump(files,open('files.json','w')); print(files)
