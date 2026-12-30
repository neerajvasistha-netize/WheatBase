"""List the ids of the records of a source that are still in 'Grain quality': python3 -I ids_r10.py SOURCE"""
import sys, json, glob
WEB='/home/claude/wheatnhr-atlas/web/'
s=sys.argv[1]; seen=[]
for f in sorted(glob.glob(WEB+'seed_*.json')):
    for r in json.load(open(f))['reports']:
        if r.get('source')==s and not r['id'].startswith('PA_') and r.get('disease')=='Grain quality' and r['id'] not in seen: seen.append(r['id'])
print(len(seen)); print(seen)
