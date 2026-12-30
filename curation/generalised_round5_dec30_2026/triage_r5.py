"""Triage aid (round 5): for every source of r5_scope_new.json, the table or sheet blocks of the paper text that carry the most of the source's still-general record names, with caption and one example line."""
import json, glob, re, sys, collections
WEB='/home/claude/wheatnhr-atlas/web/'
G=('Other agronomic traits','Yield components (trait not stated)','Grain quality','Spike and grain traits (trait not stated)','Grain number (unit not stated)')
scope=json.load(open('r5_scope_new.json'))
srcs=[x[1] for x in scope]
bysrc=collections.defaultdict(list)
for f in sorted(glob.glob(WEB+'seed_*.json')):
    for r in json.load(open(f))['reports']:
        if r.get('source') in srcs and not r['id'].startswith('PA_') and r.get('disease') in G: bysrc[r['source']].append(r)
CAP=re.compile(r'^\s*(Supplementary\s+)?(Table|TABLE|Tab\.|Fig\.|Figure)\s*S?\d+',re.I)
def tok(k): return re.compile(r'(?<![A-Za-z0-9_.-])'+re.escape(k)+r'(?![A-Za-z0-9_-])')
out=[]
for s in sorted(srcs, key=lambda s:-len(bysrc[s])):
    recs=bysrc[s]
    try: L=open('/home/claude/work/txt/'+s+'.txt',errors='replace').read().split('\n')
    except Exception: out.append(f'## {s} NO TEXT'); continue
    caps=[i for i,l in enumerate(L) if CAP.match(l) or l.startswith(('--- SHEET','--- SUPP FILE','--- TABLE'))]
    keys={r['id']:[tok(k.strip().strip('*')) for k in (r.get('name'),r.get('marker')) if k and len(k.strip().strip('*'))>=3] for r in recs}
    best=[]
    for a,b in zip(caps,caps[1:]+[len(L)]):
        blk=L[a:b]
        hit=[rid for rid,ks in keys.items() if any(k.search(l) for k in ks for l in blk)]
        if hit: best.append((len(hit),a,hit))
    best.sort(reverse=True)
    out.append(f'## {s} | {len(recs)} recs | classes {dict(collections.Counter(r["disease"][:14] for r in recs))} | e.g. {recs[0].get("name")}')
    for n,a,hit in best[:3]:
        out.append(f'   [{n}] L{a}: '+re.sub(r'\s+',' ',L[a])[:150])
    if not best: out.append('   (no table block holds any record name)')
open('triage_r5.txt','w').write('\n'.join(out))
print(len(out))
