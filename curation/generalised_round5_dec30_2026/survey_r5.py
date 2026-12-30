"""Survey: for each source still general after round 4 that has a newly downloaded paper, how many of its records have the locus name or marker on a line of the paper text."""
import csv, json, glob, re, collections, os
WEB='/home/claude/wheatnhr-atlas/web/'
scope=json.load(open('r5_scope_new.json')); srcs={o[1] for o in scope}
recs=collections.defaultdict(list)
for f in glob.glob(WEB+'seed_*.json'):
    for r in json.load(open(f))['reports']:
        if r.get('source') in srcs and not r['id'].startswith('PA_') and r.get('disease') in ('Other agronomic traits','Yield components (trait not stated)','Grain quality','Spike and grain traits (trait not stated)','Grain number (unit not stated)'): recs[r['source']].append(r)
out=[]
for o in scope:
    s=o[1]; R={r['id']:r for r in recs[s]}
    L=open('/home/claude/work/txt/'+s+'.txt',errors='replace').read().split('\n')
    low=[l for l in L]
    hit=0; sheet=0
    for r in R.values():
        keys=[k.strip().strip('*') for k in (r.get('name'),r.get('marker')) if k and len(k.strip().strip('*'))>=4]
        if any(any(k in l for l in low) for k in keys): hit+=1
    out.append((s,o[2],o[3],len(R),hit,'SHEET' if any(l.startswith('--- SHEET') for l in L) else ''))
for x in sorted(out,key=lambda x:-x[3]): print(x)
