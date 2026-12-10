"""Owner, 10 Dec 2026: grain micronutrients and grain protein are separate traits from the rest of 'Grain quality'.
Records in 'Grain quality' whose reported trait(s) are all grain protein go to 'Grain protein content'; all grain micronutrient
(Fe, Zn, Mn, Cu, Se, Mo, B, Ni) go to 'Grain micronutrients'. The reported trait is read from the evidence field, else from
'trait as reported: ...' or 'Trait: ...' in the note. Records reporting both, or protein/micronutrients together with other quality
traits, stay in 'Grain quality' (one record has one trait). Element concentrations of roots, shoots or leaves are not grain traits
and are left as they are. Usage: python3 split_grain_quality_dec2026.py [--dry]"""
import json,re,collections,sys
DRY='--dry' in sys.argv
h=open('index.html').read(); seeds=list(dict.fromkeys(re.findall(r'"(seed_[a-z0-9_]+\.json)"',h)))
PROT=re.compile(r'\bprotein\b|\bG?P[CD]\b|\bGpc\b|\bGPC\b|\bGPD\b|\bFPROT\b|\bGPRO\b',re.I)
MICRO=re.compile(r'\b(zinc|iron|manganese|copper|selenium|molybdenum|boron|nickel|micronutrients?)\b',re.I)
MTOK=re.compile(r'\b(Zn|Fe|Mn|Cu|Se|Mo|Ni|GZnC|GFeC|GZn|GFe|ZnC|FeC|GMnC|GCuC|GSeC)\b')
TISSUE=re.compile(r'\b(root|shoot|leaf|leaves|straw|stem|flag leaf|seedling)\b',re.I)
OTHER_EL=re.compile(r'\b(Ca|Mg|K|P|S|Na|Cd|calcium|magnesium|potassium|phosphorus|sulphur|sulfur|sodium|cadmium)\b')
def trait_text(r):
    e=str(r.get('evidence') or '').strip(); n=str(r.get('note') or '')
    m=re.search(r'trait as reported:\s*([^)]*)\)',n) or re.search(r'\bTrait:\s*([^.;]*)',n)
    if m: return m.group(1)
    return e.split(';')[0]
def cls(item):
    if TISSUE.search(item): return 'x'
    p=bool(PROT.search(item)); m=bool(MICRO.search(item) or MTOK.search(item))
    if p and not m: return 'p'
    if m and not p and not OTHER_EL.search(item): return 'm'
    return 'o'
C=collections.Counter();ex=collections.defaultdict(list)
for s in seeds:
    try: raw=open(s).read(); d=json.loads(raw)
    except: continue
    ch=False
    for r in d.get('reports',[]):
        if r.get('disease')!='Grain quality' or r['id'].startswith('PA_'): continue
        t=trait_text(r); t2=re.sub(r'_E\d+\b','',re.sub(r'\([^)]*\)','',t)); items=[x.strip() for x in re.split(r',|;|\band\b',t2) if x.strip()]
        if not items: continue
        k={cls(x) for x in items}
        new='Grain protein content' if k=={'p'} else 'Grain micronutrients' if k=={'m'} else None
        if not new: continue
        C[(new,s)]+=1
        if len(ex[new])<8: ex[new].append((r['id'],t[:70]))
        if not DRY:
            r['disease']=new; r['note']=str(r.get('note','')).rstrip()+f" Trait class changed from Grain quality to {new} (Dec 2026)."; ch=True
    if ch:
        c='\n' not in raw.strip(); json.dump(d,open(s,'w'),ensure_ascii=False,**({'separators':(',',':')} if c else {}))
tot=collections.Counter();[tot.update({k[0]:v}) for k,v in C.items()]
print(dict(tot)); print(sorted({k[1] for k in C}))
for k,v in ex.items(): print(k,v)
