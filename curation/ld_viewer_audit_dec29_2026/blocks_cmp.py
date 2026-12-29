import json, subprocess, sys, numpy as np
from ref import counts, stats
def run(chr_,lo,hi,cap=200,maxD=0):
    out=subprocess.check_output(['node','run_blocks.js','example.tsv',chr_,str(lo),str(hi),'0.05','0.2',str(cap),str(maxD)])
    return json.loads(out)
def pairstats(d,grid):
    g=np.array(d['geno']);n=len(g);P={}
    for i in range(n-1):
        for j in range(i+1,n):
            s=stats(counts(g[i],g[j]),grid)
            if s: P[(i,j)]=s
    return P
def page_blocks(P,pos,n,frac_ge=True,small=False):
    # page rule applied to a given pair table (to isolate CI effect)
    ST={};RC={}
    for (i,j),s in P.items():
        if s['lo']>0.70 and s['hi']>=0.98: ST[(i,j)]=1
        elif s['hi']<0.90: RC[(i,j)]=1
    cand=[]
    for (i,j) in ST:
        s=r=0
        for a in range(i,j):
            for b in range(a+1,j+1):
                s+=ST.get((a,b),0);r+=RC.get((a,b),0)
        if (s/(s+r)>=0.95 if frac_ge else s/(s+r)>0.95): cand.append((i,j,pos[j]-pos[i]))
    cand.sort(key=lambda t:(-t[2],-(t[1]-t[0])));used=set();out=[]
    for i,j,_ in cand:
        if any(k in used for k in range(i,j+1)):continue
        used.update(range(i,j+1));out.append((i,j))
    return sorted(out)
def hv_blocks(P,pos,n):
    cutHigh,cutLow=0.98,0.70;cutVar=[0,0,0.80,0.50,0.50];maxDist=[0,0,20000,30000,1000000]
    strong=[]
    for (i,j),s in P.items():
        if s['hi']<cutHigh or s['lo']<cutLow: continue
        strong.append((pos[j]-pos[i],i,j))
    strong.sort(reverse=True)
    used=set();blocks=[]
    for sep,first,last in strong:
        if first in used or last in used: continue
        nin=last-first+1
        if nin<4 and sep>maxDist[nin]: continue
        ns_=nr=0
        for y in range(first+1,last+1):
            for x in range(first,y):
                s=P.get((x,y))
                if s is None: continue
                if s['lod']==0 and s['lo']==0 and s['hi']==0: continue
                if nin<5:
                    if s['lo']>cutVar[nin] and s['hi']>=cutHigh: ns_+=1
                else:
                    if s['lo']>cutLow and s['hi']>=cutHigh: ns_+=1
                if s['hi']<0.90: nr+=1
        need=6 if nin>3 else 3 if nin>2 else 1
        if ns_+nr<need: continue
        if ns_/(ns_+nr)>0.95:
            blocks.append((first,last));used.update(range(first,last+1))
    return sorted(blocks)
if __name__=="__main__":
    wins=[("1A",10,70),("1A",100,160),("1A",200,260),("1A",330,390),("1A",450,510),("1A",530,590),("2B",20,80),("2B",600,660),("3D",100,160),("5A",400,460)]
    tot=dict(pg=0,pg_hvCI=0,hv=0,pg_exact=0,hv_exact=0,pg_hvCI_exact=0)
    sizes_pg=[];sizes_hv=[]
    for (c,lo,hi) in wins:
        d=run(c,lo,hi);n=d['n'];pos=d['pos']
        if n<10: print(c,lo,hi,'markers',n,'skip');continue
        Pp=pairstats(d,'page');Ph=pairstats(d,'hv')
        pg=[tuple(b) for b in d['blocks']]
        chk=page_blocks(Pp,pos,n)           # my port of the page rule with page CI (must equal node output)
        pg_hv=page_blocks(Ph,pos,n)         # page rule, Haploview CI
        pg_hv_gt=page_blocks(Ph,pos,n,frac_ge=False)
        hv=hv_blocks(Ph,pos,n)              # Haploview rule + CI
        print(f"{c}:{lo}-{hi} markers {n} | page {len(pg)} blocks (my port of page rule agrees: {chk==sorted(pg)}) | page rule+HV CI {len(pg_hv)} | Haploview full {len(hv)}")
        print("   page :",[(a,b) for a,b in pg][:12]);print("   pgHV :",pg_hv[:12]);print("   HV   :",hv[:12])
        sizes_pg+= [b-a+1 for a,b in pg];sizes_hv+=[b-a+1 for a,b in hv]
    import collections
    print("block sizes page:",sorted(collections.Counter(sizes_pg).items())[:10]);print("block sizes Haploview:",sorted(collections.Counter(sizes_hv).items())[:10])
