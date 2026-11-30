import json,os,re,glob,collections
D='/tmp/claude-0/-home-claude/00583e43-a309-532b-9f1b-7957bcf4ea95/scratchpad/'
A=json.load(open(D+'tag219/atlas.json'));S=A['sources'];R=A['reports']
ok=json.load(open(D+'donor/src2txt.json'))
used=collections.Counter(r['source'] for r in R)
norm=lambda x: re.sub(r'[^a-z0-9]+',' ',x.lower())
files=glob.glob(D+'lod/_pdf_text_tmp/*.txt')+glob.glob(D+'papers/txt/*.txt')+glob.glob(D+'own/*.txt')
heads={}
for f in files:
    try: heads[f]=norm(open(f,errors='ignore').read()[:5000])
    except: pass
def title(c):
    m=re.search(r'\((?:19|20)\d\d[a-z]?\)\.?\s*(.+?)[\.\?]\s',c) or re.search(r'(?:19|20)\d\d[a-z]?\)?[\.,;]?\s+(.+?)[\.\?]\s',c)
    return m.group(1) if m else ''
add=0
for k,v in S.items():
    if k in ok or not used[k]: continue
    t=norm(title(v.get('citation','')))
    w=t.split()
    if len(w)<5: continue
    key=' '.join(w[:7])
    hit=[f for f,h in heads.items() if key in h]
    if len(hit)>=1: ok[k]=hit[0];add+=1
print('added',add,'total',len(ok),'records covered',sum(used[k] for k in ok))
json.dump(ok,open(D+'donor/src2txt.json','w'))
miss=[(used[k],k,S[k]['citation'][:120]) for k in S if used[k] and k not in ok];miss.sort(reverse=True)
print(len(miss));[print(x) for x in miss[:25]]
