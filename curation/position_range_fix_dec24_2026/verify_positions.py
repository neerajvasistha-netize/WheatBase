"""Re-scan every record of a page dump against the exact chromosome lengths (chr_lengths.json).
usage: python3 -I verify_positions.py <dump folder with part*.json>
Reports primary positions and asm entries that lie past the end of their chromosome."""
import json,glob,os,sys,collections
HERE=os.path.dirname(os.path.abspath(__file__))
L=json.load(open(os.path.join(HERE,'chr_lengths.json')))
def end(asm,ch):
    if asm=='RefSeq v1.0': x=L['refseq_v1.0'].get(ch); return x/1e6+0.0005 if x else None
    if asm=='RefSeq v2.1': x=L['refseq_v2.1_extent'].get(ch); return x/1e6+0.005 if x else None
    x=L['cultivars_Mb'].get(asm,{}).get(ch); return x+0.05 if x else None
n=0;prim=[];asmb=collections.Counter();ids=set()
for f in sorted(glob.glob(os.path.join(sys.argv[1],'part*.json'))):
    d=json.load(open(f)); rs=d if isinstance(d,list) else d.get('reports',d)
    for r in rs:
        n+=1
        lab=r.get('ref') or ''
        a='RefSeq v1.0' if str(lab).startswith('RefSeq v1') else ('RefSeq v2.1' if lab=='RefSeq v2.1' else lab)
        e=end(a,r.get('chr'))
        vals=[r.get(k) for k in ('start','end','peak') if r.get(k) is not None]
        if e is not None and any(v>e for v in vals): prim.append((r['id'],a,r.get('chr'),vals))
        for an,x in (r.get('asm') or {}).items():
            if not isinstance(x,dict) or an=='_note': continue
            e=end(an,x.get('chr'))
            vs=[x.get(k) for k in ('start','end','peak') if x.get(k) is not None]
            if e is not None and any(v>e for v in vs): asmb[an]+=1; ids.add(r['id'])
print('records',n); print('primary beyond end',len(prim),prim[:10]); print('asm entries beyond end',sum(asmb.values()),dict(asmb)); print('records with such asm entries',len(ids))
