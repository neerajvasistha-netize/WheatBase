"""Resolve the Grain quality records of chosen sources with the engine (no files written). Usage: python3 -I try_sources.py SRC [SRC ...] | --all"""
import sys, os, json, collections
HERE=os.path.dirname(os.path.abspath(__file__)); TS=HERE+'/../trait_specific_dec24_2026'
os.chdir(TS); sys.path.insert(0,TS)
import engine
full=json.load(open('/home/claude/work/gq_full_records.json')); src={x['source']:x for x in json.load(open(HERE+'/gq_sources.json'))}
args=sys.argv[1:]; sids=list(src) if args==['--all'] else args
tot=collections.Counter()
for sid in sids:
    res=collections.Counter(); fail=collections.Counter(); ex={}
    for i in src[sid]['ids']:
        r=full[i]; out,why=engine.resolve(r)
        if out:
            for cl,lab,how in out: res[(cl,lab[:40],how[:34])]+=1
            tot['resolved']+=1
        else: fail[why[:70]]+=1; tot['left']+=1; ex.setdefault(why[:70],(r['name'],(r.get('marker') or '')[:30],r['chr']))
    print('==',sid,src[sid]['n'],'recs')
    for k,v in res.most_common(12): print('   +',v,k)
    for k,v in fail.most_common(3): print('   -',v,k,ex[k])
print(dict(tot))
