"""Reader aid (round 5): python3 -I show_r5.py SOURCE [maxrec]: the source's records still in a general class, and for each distinct locus name the lines of the paper text that carry it, with the nearest table caption above."""
import json, glob, re, sys, collections
WEB='/home/claude/wheatnhr-atlas/web/'
s=sys.argv[1]; mx=int(sys.argv[2]) if len(sys.argv)>2 else 60
G=('Other agronomic traits','Yield components (trait not stated)','Grain quality','Spike and grain traits (trait not stated)','Grain number (unit not stated)')
recs={}
for f in sorted(glob.glob(WEB+'seed_*.json')):
    for r in json.load(open(f))['reports']:
        if r.get('source')==s and not r['id'].startswith('PA_') and r.get('disease') in G: recs[r['id']]=r
L=open('/home/claude/work/txt/'+s+'.txt',errors='replace').read().split('\n')
CAP=re.compile(r'^\s*(Supplementary\s+)?(Table|TABLE|Tab\.)\s*S?\d+',re.I)
print('SOURCE',s,'records',len(recs))
seen=set(); n=0
for rid,r in recs.items():
    nm=(r.get('name') or '').strip(); mk=(r.get('marker') or '').strip()
    print(rid,'|',nm[:40],'|',mk[:30],'| chr',r.get('chr'),'| pve',r.get('pve'),'| stat',(r.get('stat') or '')[:40],'|',r.get('disease')[:12])
    n+=1
    if n>=mx: print('...'); break
