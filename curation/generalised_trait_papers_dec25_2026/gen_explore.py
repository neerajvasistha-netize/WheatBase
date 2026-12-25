import json,collections,re,pickle,glob
F='/home/claude/wheatnhr-atlas/web/fast/'
tab=json.load(open(F+'core01.json'))['tab']
CORE=['Other agronomic traits','Spike and grain traits (trait not stated)','Yield components (trait not stated)','Grain quality','Grain number (unit not stated)','Phenology (trait not stated)']
ids=[];dis=[];srcs=[];rts=[];chs=[]
for i in range(1,10):
    c=json.load(open(F+'core%02d.json'%i))
    ids+=c['id'];dis+=c['dis'];srcs+=c['src'];rts+=c['rt'];chs+=c['chr']
want={tab['disease'].index(t):t for t in CORE if t in tab['disease']}
sel=[i for i,d in enumerate(dis) if d in want]
print('records in core generalised classes',len(sel),collections.Counter(want[dis[i]] for i in sel))
selids=set(ids[i] for i in sel)
det={}
for f in sorted(glob.glob(F+'det*.json')):
    d=json.load(open(f))
    for k,v in d.items():
        if k in selids: det[k]=v
print('det found',len(det))
rec=[]
for i in sel:
    d=det.get(ids[i],{})
    rec.append({'id':ids[i],'cls':want[dis[i]],'src':tab['source'][srcs[i]],'rt':tab['trait'][rts[i]] if rts[i]>=0 else '','note':d.get('note',''),'ev':d.get('evidence','')})
pickle.dump(rec,open('gen_rec.pkl','wb'))
import random;random.seed(2)
for r in random.sample(rec,25): print(r['cls'][:22],'|rt:',r['rt'][:40],'|ev:',r['ev'][:40],'|note:',r['note'][:110])
