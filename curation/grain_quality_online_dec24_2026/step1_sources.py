"""Step 1: the 1,527 'Grain quality' records of the page (bundle) -> one row per source paper with its DOI.
Reads web/fast/core*.json (what the page shows) and web/seed_*.json (record fields and source metadata, merged by id)."""
import json, glob, sys, re, collections, os
HERE=os.path.dirname(os.path.abspath(__file__)); WEB=os.path.abspath(os.path.join(HERE,'..','..','web'))+'/'
sys.path.insert(0,os.path.join(HERE,'..','fastload_dec2026')); import fastio  # the bundles are packed (.json.gz.txt)
tab=fastio.load(WEB+'fast/core01.json')['tab']; dis=tab['disease']
ids=[]
for f in fastio.files(WEB+'fast','core0*.json'):
    d=fastio.load(f); ids+= [d['id'][i] for i in range(len(d['id'])) if dis[d['dis'][i]]=='Grain quality']
cur={}; meta={}
for f in sorted(glob.glob(WEB+'seed_*.json')):
    d=json.load(open(f,encoding='utf-8')); rr=d['reports'] if isinstance(d,dict) else d
    if isinstance(d,dict): meta.update(d.get('sources',{}))
    for r in rr:
        if r['id'] in cur: cur[r['id']].update(r)
        else: cur[r['id']]=dict(r)
DOI=re.compile(r'10\.\d{4,9}/[^\s"<>]+')
def doi_of(m):
    for k in ('url','citation','doi','link'):
        v=(m or {}).get(k) or ''
        x=DOI.search(v)
        if x: return x.group(0).rstrip('.,;)')
    return None
by=collections.defaultdict(list)
for i in ids: by[cur[i].get('source')].append(i)
out=[]
for s,l in sorted(by.items(), key=lambda t:-len(t[1])):
    m=meta.get(s) or {}
    out.append({'source':s,'n':len(l),'doi':doi_of(m),'citation':(m.get('citation') or '')[:400],'short':m.get('short'),'ids':l})
json.dump(out,open(HERE+'/gq_sources.json','w'),indent=0,ensure_ascii=False)
json.dump({i:cur[i] for i in ids},open('/home/claude/work/gq_full_records.json','w'),ensure_ascii=False)
print(len(ids),'records',len(out),'sources;',sum(1 for o in out if o['doi']),'with a DOI;',sum(o['n'] for o in out if not o['doi']),'records in sources without DOI')
for o in out:
    if not o['doi']: print(' no DOI:',o['n'],o['source'],'|',o['citation'][:120])
