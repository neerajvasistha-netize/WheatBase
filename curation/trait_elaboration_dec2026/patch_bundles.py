"""Patch the published bundles with the trait elaboration, without a full rebuild:
core gains an interned `rt` column and fl bit 4; corrected records get their new disease index;
det notes/evidence are rewritten for the two decoded papers. Mirrors build_core.py exactly."""
import json,glob,re,collections,os
A=json.load(open('curation/trait_elaboration_dec2026/assign.json'))
W='web/fast/'
core=sorted(glob.glob(W+'core0*.json'))
C0=json.load(open(core[0])); TAB=C0['tab']
DIST=TAB['disease']
NEW=['Stem strength and lodging resistance','Peduncle length','Germination and seedling vigour']
for d in NEW:
    if d not in DIST: DIST.append(d)
dmap={d:i for i,d in enumerate(DIST)}
# intern table for the reported trait, most common first (as table() does)
cnt=collections.Counter(v['trait'][8:] if v['trait'].startswith('__CODE__') else v['trait'] for v in A.values())
TR=[v for v,_ in cnt.most_common()]
tmap={v:i for i,v in enumerate(TR)}
TAB['trait']=TR
stat=collections.Counter()
for f in core:
    Cf=json.load(open(f))
    nrec=len(Cf['id'])
    rt=[-1]*nrec
    for i,rid in enumerate(Cf['id']):
        a=A.get(rid)
        if not a: continue
        t=a['trait']; code=t.startswith('__CODE__')
        if code: t=t[8:]
        rt[i]=tmap[t]
        if code: Cf['fl'][i]=(Cf['fl'][i]|0)|4; stat['code']+=1
        else: stat['named']+=1
        if a.get('disease'):
            j=dmap[a['disease']]
            if Cf['dis'][i]!=j: Cf['dis'][i]=j; stat['disease']+=1
    assert len(rt)==nrec
    Cf['rt']=rt
    if 'tab' in Cf: Cf['tab']=TAB
    json.dump(Cf,open(f,'w'),separators=(',',':'))
print('core patched:',dict(stat),'| trait table',len(TR),'| disease table',len(DIST))

# --- det: rewrite the placeholder trait wording for the two decoded papers ---
PLACE=re.compile(r'(Mineral\s*/\s*heavy metal trait|Agronomic\s*/\s*complex trait)')
seed={}
for f in glob.glob('web/seed_*.json'):
    if 'asm' in os.path.basename(f) or 'fields' in f: continue
    try: D=json.load(open(f))
    except Exception: continue
    for r in D.get('reports') or []:
        if r.get('id') in A and ('note' in r or 'evidence' in r):
            seed[r['id']]={k:r[k] for k in ('note','evidence') if k in r}
nd=0
for f in sorted(glob.glob(W+'det*.json')):
    D=json.load(open(f)); ch=False
    for k,v in D.items():
        s=seed.get(k)
        if not s: continue
        for fld in ('note','evidence'):
            if fld in s and v.get(fld)!=s[fld] and PLACE.search(v.get(fld) or ''):
                v[fld]=s[fld]; ch=True; nd+=1
    if ch: json.dump(D,open(f,'w'),separators=(',',':'))
print('det fields rewritten:',nd)
