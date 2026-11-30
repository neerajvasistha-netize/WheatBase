import json,os,re,csv,collections
D='/tmp/claude-0/-home-claude/00583e43-a309-532b-9f1b-7957bcf4ea95/scratchpad/'
A=json.load(open(D+'tag219/atlas.json'));S=A['sources'];R=A['reports']
m={}
for line in open(D+'lod/copylist.tsv'):
    p=line.rstrip('\n').split('\t')
    if len(p)>=3 and p[2]:
        t=D+'papers/txt/'+p[1].replace('.pdf','.txt')
        if os.path.exists(t): m.setdefault(p[2],[]).append(t)
s2p=json.load(open(D+'lod/src2pdf.json'))
for k,v in s2p.items():
    t=D+'lod/'+v
    if os.path.exists(t): m.setdefault(k,[]).append(t)
used=collections.Counter(r['source'] for r in R)
def surname(c):
    mm=re.match(r"\s*([A-Z][^\s,]+(?:[ -][A-Z][a-z]+)?)",c or '');return mm.group(1) if mm else ''
ok={};bad=[]
for k,ts in m.items():
    if k not in S: continue
    c=S[k].get('citation','');sn=surname(c).strip(',')
    yr=(re.search(r'(19|20)\d\d',c) or [None])[0]
    for t in ts:
        head=open(t,errors='ignore').read()[:6000]
        if sn and (sn.lower() in head.lower() or sn.split('-')[0].lower() in head.lower()):
            ok[k]=t;break
    else: bad.append(k)
print('sources',len(S),'used',len(used),'mapped',len(m),'verified',len(ok),'bad',len(bad))
print('records covered',sum(used[k] for k in ok),'of',len(R))
json.dump(ok,open(D+'donor/src2txt.json','w'))
