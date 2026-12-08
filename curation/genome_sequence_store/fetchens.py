import json,collections,urllib.request,time,os
w=json.load(open('seqwin.json'))
by=collections.defaultdict(list)
for c,s,e in w: by[c].append((s,min(e,s+5999)))
regs=[]
for c,v in by.items():
    v=sorted(set(v)); cs,ce=v[0]
    for s,e in v[1:]:
        if s<=ce+1: ce=max(ce,e)
        else: regs.append((c,cs,ce)); cs,ce=s,e
    regs.append((c,cs,ce))
print('regions',len(regs),sum(e-s+1 for c,s,e in regs)/1e6,flush=True)
out=json.load(open('seqpack/ens.json')) if os.path.exists('seqpack/ens.json') else {}
todo=[r for r in regs if f'{r[0]}:{r[1]}-{r[2]}' not in out]
for k in range(0,len(todo),50):
    batch=todo[k:k+50]
    body=json.dumps({"regions":[f"{c}:{s}..{e}:1" for c,s,e in batch]}).encode()
    for t in range(6):
        try:
            req=urllib.request.Request("https://rest.ensembl.org/sequence/region/triticum_aestivum",data=body,headers={"Content-Type":"application/json","Accept":"application/json"})
            res=json.load(urllib.request.urlopen(req,timeout=180))
            got={x['query']:x['seq'] for x in res}
            for c,s,e in batch:
                sq=got.get(f"{c}:{s}..{e}:1")
                if sq and len(sq)==e-s+1: out[f'{c}:{s}-{e}']=sq
            break
        except Exception as x:
            print('retry',k,str(x)[:80],flush=True); time.sleep(3+5*t)
    if (k//50)%20==0:
        json.dump(out,open('seqpack/ens.json','w')); print(k,len(out),flush=True)
    time.sleep(0.15)
json.dump(out,open('seqpack/ens.json','w')); print('done',len(out),'of',len(regs))
