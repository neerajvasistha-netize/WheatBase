# 3,000 random pairs (with 10% missing data): page ldPair against ref.py (independent Python, Haploview/PLINK interval convention)
import json,subprocess,numpy as np
from ref import counts,stats
rng=np.random.default_rng(7);pairs=[]
for t in range(3000):
    ns=int(rng.integers(20,400));pA=rng.uniform(.05,.5);pB=rng.uniform(.05,.5);mode=rng.integers(0,4)
    a=(rng.random(ns)<pA).astype(int)
    if mode==0:b=(rng.random(ns)<pB).astype(int)
    elif mode==1:b=np.where(rng.random(ns)<0.9,a,(rng.random(ns)<pB).astype(int))
    elif mode==2:b=np.where(rng.random(ns)<0.97,a,1-a)
    else:b=np.where(rng.random(ns)<0.7,1-a,(rng.random(ns)<pB).astype(int))
    a=a.copy();b=b.copy();a[rng.random(ns)<0.1]=-1;b[rng.random(ns)<0.1]=-1;pairs.append([a.tolist(),b.tolist()])
json.dump(pairs,open('pairs.json','w'))
js=json.loads(subprocess.check_output(['node','run_pairs.js','pairs.json']))
mx={k:0 for k in ['N','D','r2','dp','lod','chi2','p','lo','hi']};n=0;lo_clip=0
for (a,b),q in zip(pairs,js):
    h=stats(counts(a,b),"hv")
    if h is None or q is None: assert (h is None)==(q is None);continue
    n+=1
    for k in mx:
        d=abs(h[k]-q[k])
        if k=='p' and h[k]>1e-12:d/=h[k]
        if k=='lo' and h[k]<0 and q[k]==0:lo_clip+=1;continue   # Haploview writes -0.01; the page writes 0
        mx[k]=max(mx[k],d)
print(n,"pairs; largest difference per statistic:",{k:float('%.3g'%v) for k,v in mx.items()},"| lower limit -0.01 shown as 0 in",lo_clip,"pairs")
