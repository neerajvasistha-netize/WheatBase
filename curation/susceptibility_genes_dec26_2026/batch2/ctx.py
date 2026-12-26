import json,re,os,sys
from picks import PICKS
T='/home/claude/work/sutexts/'
PAT={"TaCAMTA2/3":r"TaCAMTA[23]","TaDND1/2":r"TaDND[12]","TaSWI3B":r"TaSWI3B","TaSWI3D":r"TaSWI3D","TaNAC21/22":r"TaNAC21|TaNAC22","TaHRC":r"TaHRC","tae-miR397":r"miR397|MIR397","TaCSN5":r"TaCSN5","TaCAMTA4":r"TaCAMTA4","TaNPR1":r"NPR1","TaPP2Ac":r"TaPP2Ac","TaZFP8-5B":r"TaZFP8"}
only=sys.argv[1:] 
for g,ds in PICKS.items():
    if only and g not in only: continue
    for x in ds:
        f=T+x.replace('/','_')+'.txt'
        if not os.path.exists(f): continue
        t=open(f).read(); pat=re.compile(PAT.get(g,re.escape(g)),re.I)
        sents=re.split(r'(?<=[.;])\s+(?=[A-Z(])',t); out=[]
        for s in sents:
            if pat.search(s) and re.search(r'chromosom|TraesCS|\b[1-7][ABD][LS]?\b|located|mapped|homoeo|homeo|three copies|subgenome|accession|GenBank',s):
                out.append(s[:330])
        print('##',g,x,len(out))
        for s in out[:4]: print('   -',s)
