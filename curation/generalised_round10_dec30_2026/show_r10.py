"""Print the records of one atlas source that are still in an umbrella class (round 10, 30 Dec 2026). Usage: python3 -I show_r9.py SOURCE [-a]"""
import sys, json, glob, re
WEB='/home/claude/wheatnhr-atlas/web/'
UMB=('Grain quality','Grain area and shape','Spike and grain traits (trait not stated)','Yield components (trait not stated)','Grain number (unit not stated)')
s=sys.argv[1]; allr=len(sys.argv)>2
seen=set()
for f in sorted(glob.glob(WEB+'seed_*.json')):
    for r in json.load(open(f))['reports']:
        if r.get('source')!=s or r['id'].startswith('PA_') or r['id'] in seen: continue
        if not allr and r.get('disease') not in UMB: continue
        seen.add(r['id'])
        nt=(r.get('note') or '').replace('\n',' '); m=re.search(r'Source: ([^.]*(?:\.[a-z]{2,4})?[^.]*)',nt)
        print(r['id'],'|',r.get('name'),'|',(r.get('disease') or '')[:28],'|',r.get('chr'),'| mk',(r.get('marker') or '')[:30],'| pve',r.get('pve'),'|',r.get('stat'),'| tr',r.get('trait'),'|',(m.group(1)[:70] if m else nt[:70]))
