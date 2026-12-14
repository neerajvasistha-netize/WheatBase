"""Trim float round-trip noise in PVE values ('14.000000000000002' -> '14').

The December 2026 bulk import carried PVE through a float conversion, which left long decimal tails on
values the sources printed with one or two decimals. Only the PVE field is touched, and only where the
value is a bare number: anything with text, a range or a sign is left exactly as the source gave it.
"""
import json,glob,re,os
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','web')
num=re.compile(r'^\s*\d+\.\d{7,}\s*$')
changed=0;files=0
for f in sorted(glob.glob(os.path.join(W,'seed_*.json'))):
    raw=open(f).read()
    try: d=json.loads(raw)
    except: continue
    if not isinstance(d,dict) or not isinstance(d.get('reports'),list): continue
    n=0
    for r in d['reports']:
        v=r.get('pve')
        if isinstance(v,str) and num.match(v):
            t=('%.4f'%float(v)).rstrip('0').rstrip('.')
            if t!=v: r['pve']=t;n+=1
    if n:
        compact='\n' not in raw.strip() and ', ' not in raw[:2000]
        json.dump(d,open(f,'w'),ensure_ascii=False,**({'separators':(',',':')} if compact else {}))
        print(os.path.basename(f),n,flush=True);changed+=n;files+=1
print('PVE values tidied:',changed,'in',files,'files')
