"""Reader aid: for SOURCE print each table caption of the paper text and how many of the source's general-class record names occur in the lines that follow it (up to the next caption)."""
import json, glob, re, sys, collections
WEB='/home/claude/wheatnhr-atlas/web/'
s=sys.argv[1]
G=('Other agronomic traits','Yield components (trait not stated)','Grain quality','Spike and grain traits (trait not stated)','Grain number (unit not stated)')
recs={}
for f in sorted(glob.glob(WEB+'seed_*.json')):
    for r in json.load(open(f))['reports']:
        if r.get('source')==s and not r['id'].startswith('PA_') and r.get('disease') in G: recs[r['id']]=r
L=open('/home/claude/work/txt/'+s+'.txt',errors='replace').read().split('\n')
CAP=re.compile(r'^\s*(Supplementary\s+)?(Table|TABLE|Tab\.|Fig\.|Figure)\s*S?\d+',re.I)
caps=[i for i,l in enumerate(L) if CAP.match(l) or l.startswith(('--- SHEET','--- SUPP FILE','--- TABLE'))]
keys={r['id']:[k.strip().strip('*') for k in (r.get('name'),r.get('marker')) if k and len(k.strip().strip('*'))>=3] for r in recs.values()}
print('records',len(recs))
for a,b in zip(caps,caps[1:]+[len(L)]):
    blk=L[a:b]
    n=sum(1 for rid,ks in keys.items() if any(k in l for k in ks for l in blk))
    if n: print(a, n, '|', re.sub(r'\s+',' ',L[a])[:170])
