"""Add `species` (species of the mapped germplasm) to every record in web/seed_*.json.
Rules, in order (title = the paper's citation, donor = genotype/panel of the record):
 1 triticale / barley / Aegilops tauschii titles without any wheat word -> that species
 2 durum / turgidum / tetraploid wheat in title (or donor) -> T. turgidum subsp. durum; with bread-wheat words too -> both
 3 emmer / dicoccum, einkorn / monococcum / urartu, spelt in title without bread-wheat words -> that species
 4 everything else -> Triticum aestivum (bread wheat), the atlas default; the paper gives no other species
Run: python3 -I curation/species_dec2026.py [--apply]"""
import json,glob,re,sys,collections
W='web/'
S=json.load(open(W+'fast/sources.json'));S=S if isinstance(S,dict) else {s['id']:s for s in S}
AE='Triticum aestivum (bread wheat)';DU='Triticum turgidum subsp. durum (durum wheat)'
BW=re.compile(r'bread wheat|common wheat|aestivum|hexaploid|spring wheat|winter wheat|synthetic|wheat-|wheat–|wheat and|and wheat',re.I)
WH=re.compile(r'wheat|Triticum',re.I)
def species(title,donor):
    t=title or '';d=donor or ''
    if re.search(r'triticale|Triticosecale',t,re.I) and not re.search(r'bread wheat|common wheat|aestivum',t,re.I) and re.search(r'in (winter |spring )?(triticale|\w* ?triticale)|triticale (populations|lines)|of triticale|triticale\.|triticale ',t,re.I): return 'x Triticosecale (triticale)'
    if re.search(r'barley|Hordeum',t,re.I) and not WH.search(t): return 'Hordeum vulgare (barley)'
    if re.search(r'tauschii',t,re.I) and not WH.search(re.sub(r'Aegilops tauschii','',t,flags=re.I)): return 'Aegilops tauschii'
    bw=bool(BW.search(t))
    if re.search(r'\bdurum|turgidum|tetraploid wheat',t,re.I):
        return AE+'; '+DU if re.search(r'bread wheat|common wheat|aestivum',t,re.I) else DU
    if not bw:
        if re.search(r'dicoccoides',t,re.I): return 'Triticum turgidum subsp. dicoccoides (wild emmer)'
        if re.search(r'\bemmer|dicoccum',t,re.I): return 'Triticum turgidum subsp. dicoccum (emmer)'
        if re.search(r'monococcum|einkorn',t,re.I): return 'Triticum monococcum (einkorn)'
        if re.search(r'urartu',t,re.I): return 'Triticum urartu'
        if re.search(r'\bspelt\b|spelta',t,re.I): return 'Triticum spelta (spelt)'
    if re.search(r'\bdurum|turgidum|tetraploid',d,re.I) and not re.search(r'aestivum|bread wheat|common wheat|hexaploid',d,re.I): return DU
    return AE
if __name__=='__main__':
    apply='--apply' in sys.argv;cnt=collections.Counter();ids=set()
    for fn in sorted(glob.glob(W+'seed_*.json')):
        t=open(fn,encoding='utf-8').read();d=json.loads(t);ch=0
        for r in d['reports']:
            if str(r['id']).startswith('PA_'):continue
            sp=species((S.get(r.get('source')) or {}).get('citation',''),r.get('donor',''))
            if r.get('species')!=sp: r['species']=sp;ch+=1
            if r['id'] not in ids: ids.add(r['id']);cnt[sp]+=1
        if apply and ch:
            compact=json.dumps(d,separators=(',',':'),ensure_ascii=False)==t
            open(fn,'w',encoding='utf-8').write(json.dumps(d,separators=(',',':'),ensure_ascii=False) if compact else json.dumps(d,ensure_ascii=False))
    for k,v in cnt.most_common():print(v,k)
