"""PVE fields that hold a marker or environment code (e.g. IWB6924 in Yu et al. 2021 rows, 22MY in Yan et al. rows) instead of a PVE:
the code is moved into the note and the PVE field emptied. Same pattern as pveRaw() in index.html."""
import json,re,collections
h=open('index.html').read(); seeds=list(dict.fromkeys(re.findall(r'"(seed_[a-z0-9_]+\.json)"',h)))
pat=re.compile(r'^[A-Za-z]+[\w.\-]*\d|^\d+[A-Za-z]{2,}')
C=collections.Counter()
for s in seeds:
    if s=='seed_live.json': continue
    try: raw=open(s).read(); d=json.loads(raw)
    except: continue
    ch=False
    for r in d.get('reports',[]):
        v=str(r.get('pve') or '').strip()
        if v and pat.match(v):
            r['note']=str(r.get('note','')).rstrip()+f" The PVE field of the source extraction held '{v}', which is a marker or environment code, not a PVE; removed (Dec 2026)."
            r['pve']=''; C[(s,r['source'])]+=1; ch=True
    if ch:
        c='\n' not in raw.strip(); json.dump(d,open(s,'w'),ensure_ascii=False,**({'separators':(',',':')} if c else {}))
print(sum(C.values()),dict(C))
