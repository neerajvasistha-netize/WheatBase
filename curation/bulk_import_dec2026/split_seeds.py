"""Write the built records into web/seed_ex##.json files below 3.7 MB each, whole studies kept together,
add the seed names to index.html's seed list and one PA_ entry per new study to seed_ab01.json."""
import json,os,re,collections
W='/home/claude/wheatnhr-atlas/web/'
d=json.load(open('build_all.json')); R=d['reports']; S=d['sources']
R.sort(key=lambda r:(r['source'],r['chr'],r['id']))
LIM=3_600_000; files=[];cur=[];size=0;srcs=set()
def flush():
    global cur,size,srcs
    if not cur: return
    n=len(files)+1; fn=f'seed_ex{n:02d}.json'
    json.dump({'reports':cur,'sources':{k:S[k] for k in sorted(srcs)}},open(W+fn,'w'),ensure_ascii=False,separators=(',',':'))
    files.append((fn,len(cur),os.path.getsize(W+fn))); cur=[];size=0;srcs=set()
for r in R:
    j=len(json.dumps(r,ensure_ascii=False,separators=(',',':')))+1
    if size+j>LIM: flush()
    cur.append(r); size+=j; srcs.add(r['source'])
flush()
print(len(files),'files, total MB',round(sum(f[2] for f in files)/1048576,1))
h=open(W+'index.html').read(); a='"seed_sx29.json",'; assert h.count(a)==1
h=h.replace(a,a+''.join(f'"{f[0]}",' for f in files)); open(W+'index.html','w').write(h)
raw=open(W+'seed_ab01.json').read(); ab=json.loads(raw); comp='\n' not in raw.strip()
have={r.get('id') for r in ab['reports']}
cnt=collections.Counter(r['source'] for r in R); dis=collections.defaultdict(collections.Counter)
for r in R: dis[r['source']][r['disease']]+=1
n=0
for k,v in S.items():
    pid='PA_'+k
    if pid in have: continue
    cit=v['citation']; m=re.search(r'\((19|20)\d\d\)\s*(.+?)\.\s',cit)
    ab['reports'].append({"id":pid,"disease":dis[k].most_common(1)[0][0],"type":"Mapping","authors":v['short'],
      "title":(m.group(2) if m else cit)[:300],"journal":"","link":v.get('url',''),"check":"S","in_atlas":True,
      "status":"Added to atlas","assignee":"","where":"owner-supplied extraction workbooks (Dec 2026)",
      "notes":f"{cnt[k]} locus records imported in the December 2026 bulk import"}); n+=1
json.dump(ab,open(W+'seed_ab01.json','w'),ensure_ascii=False,**({'separators':(',',':')} if comp else {}))
print('papers added',n,'seed_ab01 MB',round(os.path.getsize(W+'seed_ab01.json')/1048576,2))
json.dump([f[0] for f in files],open('seed_files.json','w'))
