# page blocks against an independent port of Haploview/PLINK block code (blox.cpp) without the 20/30 kb length limits; 14 windows of the simulated example
import json,subprocess,blocks_cmp as B
def run(c,lo,hi):
    return json.loads(subprocess.check_output(['node','run_blocks.js','example.tsv',c,str(lo),str(hi),'0.05','0.2','200','0']))
def hv(P,pos):
    cutVar=[0,0,0.80,0.50,0.50];strong=sorted(((pos[j]-pos[i],i,j) for (i,j),s in P.items() if s['hi']>=0.98 and s['lo']>=0.70),reverse=True)
    used=set();out=[]
    for sep,f,l in strong:
        if f in used or l in used:continue
        k=l-f+1;s_=r_=0
        for y in range(f+1,l+1):
            for x in range(f,y):
                s=P.get((x,y))
                if s is None:continue
                if (s['lo']>cutVar[k] if k<5 else s['lo']>0.70) and s['hi']>=0.98:s_+=1
                if s['hi']<0.90:r_+=1
        if s_+r_<(6 if k>3 else 3 if k>2 else 1):continue
        if s_/(s_+r_)>0.95:out.append((f,l));used.update(range(f,l+1))
    return sorted(out)
wins=[("1A",10,70),("1A",100,160),("1A",200,260),("1A",330,390),("1A",450,510),("1A",530,590),("2B",20,80),("2B",600,660),("3D",100,160),("5A",400,460),("4B",50,110),("6A",300,360),("7D",100,160),("2A",200,260)]
ok=tot=0
for c,lo,hi in wins:
    d=run(c,lo,hi)
    if d['n']<10:continue
    P=B.pairstats(d,'hv');pg=sorted(map(tuple,d['blocks']));h=hv(P,d['pos']);tot+=1;ok+=(pg==h)
    print(c,lo,hi,'markers',d['n'],'page',len(pg),'port',len(h),'agree',pg==h)
print('agree in',ok,'of',tot,'windows')
