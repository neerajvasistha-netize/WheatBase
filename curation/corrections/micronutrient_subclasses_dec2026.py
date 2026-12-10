"""Owner, 10 Dec 2026: subclasses of Grain micronutrients, one trait per element (Fe, Zn, Mn, Cu, Se, Mo, B, Ni); records that report
two or more elements together go to 'Grain micronutrients (several elements)'. The element is read from the reported trait
(evidence, 'trait as reported', 'Trait:'), e.g. Grain iron concentration, GFeC, GFe, Fe -> Grain iron (Fe)."""
import json,re,collections
h=open('index.html').read(); seeds=list(dict.fromkeys(re.findall(r'"(seed_[a-z0-9_]+\.json)"',h)))
EL=[('Grain iron (Fe)',r'\biron\b|\bFe\b|GFeC|GFe\b|FeC\b'),('Grain zinc (Zn)',r'\bzinc\b|\bZn\b|GZnC|GZn\b|ZnC\b|GrZnc'),('Grain manganese (Mn)',r'\bmanganese\b|\bMn\b|GMnC'),
    ('Grain copper (Cu)',r'\bcopper\b|\bCu\b|GCuC'),('Grain selenium (Se)',r'\bselenium\b|\bSe\b|GSeC'),('Grain molybdenum (Mo)',r'\bmolybdenum\b|\bMo\b'),
    ('Grain boron (B)',r'\bboron\b'),('Grain nickel (Ni)',r'\bnickel\b|\bNi\b')]
def trait_text(r):
    n=str(r.get('note') or ''); m=re.search(r'trait as reported:\s*([^)]*)\)',n) or re.search(r'\bTrait:\s*([^.;]*)',n)
    return m.group(1) if m else str(r.get('evidence') or '').split(';')[0]
C=collections.Counter()
for s in seeds:
    try: raw=open(s).read(); d=json.loads(raw)
    except: continue
    ch=False
    for r in d.get('reports',[]):
        if r.get('disease')!='Grain micronutrients': continue
        t=trait_text(r)+' '+str(r.get('evidence') or '')
        hit=[name for name,p in EL if re.search(p,t,re.I if 'iron' in p else 0) or re.search(p.split('|')[0],t,re.I)]
        hit=list(dict.fromkeys(hit))
        new=hit[0] if len(hit)==1 else 'Grain micronutrients (several elements)' if hit else 'Grain micronutrients (several elements)'
        r['disease']=new; r['note']=str(r.get('note','')).rstrip()+f" Trait subclass: {new} (Dec 2026)."; C[new]+=1; ch=True
    if ch:
        c='\n' not in raw.strip(); json.dump(d,open(s,'w'),ensure_ascii=False,**({'separators':(',',':')} if c else {}))
print(dict(C))
