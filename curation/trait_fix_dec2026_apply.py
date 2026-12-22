#!/usr/bin/env python3
"""Correct unclear trait classes/trait wording from WheatBase_Unclear_Traits_Master_Records_v2.xlsx (Significant_Loci_35col).
Conservative: a record is changed only when (study DOI, locus name or peak marker, chromosome) matches the master and the master gives
one unambiguous trait. usage: apply_trait_fix.py <master.xlsx> [--apply]"""
import pandas as pd,json,glob,re,collections,sys,os
f=sys.argv[1];apply='--apply' in sys.argv
WEB=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','web')
s=pd.read_excel(f,sheet_name='Significant_Loci_35col',dtype=str).fillna('')
inv=pd.read_excel(f,sheet_name='Paper_Inventory_Mac',dtype=str).fillna('') if 'Paper_Inventory_Mac' in pd.ExcelFile(f).sheet_names else pd.DataFrame(columns=['source_id','doi_normalized'])
src=json.load(open(WEB+'/fast/sources.json'));doire=re.compile(r'10\.\d{4,9}/[^\s"<>]+')
def doi(sid):
    v=src.get(sid);u=(v.get('url') or v.get('citation') or '') if isinstance(v,dict) else str(v or '')
    m=doire.search(u);return m.group(0).rstrip('.,)').lower() if m else ''
sidmap={r.source_id:r.doi_normalized.lower() for _,r in inv.iterrows()}
UNCLEAR={"Germination and seedling vigour","Phenology (trait not stated)","Glaucousness and cuticular wax","Multi-trait principal component","Other agronomic traits","Grain number (unit not stated)","Spike and grain traits (trait not stated)","Yield components (trait not stated)","Late maturity alpha-amylase","Male sterility and cytoplasmic male sterility"}
GENERIC={'agronomic / complex trait','drought tolerance','grain yield & components','spike & grain morphology','yield & components','other agronomic traits','plant height'}
CAT={'Disease: Leaf rust':'Leaf rust','Disease: Stem rust':'Stem rust','Disease: Stripe rust':'Stripe rust','Disease: Fusarium head blight':'Fusarium head blight','Disease: BYDV':'Barley yellow dwarf virus','Insect/pest: Wheat pest':'Wheat insect pests','Plant height':'Plant height'}
EXACT=[(r'^harvest index$','Harvest index'),(r'^(grain yield|yield)$','Grain yield'),(r'^(straw yield|aboveground biomass|biomass)$','Biomass and straw yield'),
 (r'^thousand[- ]grain weight$','Thousand grain weight'),(r'tiller number','Tiller number'),(r'^(spike length|length of earhead / spike length)$','Spike length'),
 (r'^spikelets?/spike$','Spikelet number per spike'),(r'^number of grains per (ear|spike)$','Grain number per spike'),(r'^plant height$','Plant height'),(r'^spike internode length$','Spike internode length'),(r'^spike weight$','Spike weight'),(r'^coleoptile length$','Coleoptile length'),(r'^hardness index$','Grain hardness'),(r'^grain number per spike$','Grain number per spike')]
def spec(a,b):
    for x in (b,a):
        x=x.strip()
        if not x or x.lower() in GENERIC or len(x)>70: continue
        if re.search(r'[A-Z0-9_]{6,}.*[A-Z0-9_]{6,}',x) and len(x)>40: continue
        if re.fullmatch(r'[A-Za-z]{1,4}[_0-9]*[A-Za-z0-9_]*',x) and len(x)<=7 and not x.islower(): continue
        if re.search(r'_(BLUP|to_Control)|BLUP$|^\(|;|PW1|nonredundant|^\d',x): continue
        return x
    return None
s['d']=s.study_doi.str.lower().str.strip();idx=collections.defaultdict(list)
for i,r in s.iterrows():
    ks={r.locus_name.lower(),r.peak_marker.lower(),r.left_flanking_marker.lower(),r.right_flanking_marker.lower()}
    ks|={x.lower() for x in re.split(r'[.\s]',r.locus_name) if len(x)>3 and re.match(r'X?[A-Za-z]+\d',x)}
    for k in {k for k in ks if k and k not in('nr','na')}:
        if k: idx[(r.d,k)].append(i)
norm=lambda x:re.sub(r'[^a-z0-9]','',x.lower())
files={};recs=collections.defaultdict(list)
for fn in sorted(glob.glob(WEB+'/seed_*.json')):
    d=json.load(open(fn,encoding='utf-8'));files[fn]=d
    for r in d['reports']:
        if not str(r['id']).startswith('PA_'): recs[r['id']].append(r)
chg={};stat=collections.Counter();moves=collections.Counter()
for rid,cp in recs.items():
    r=cp[0]
    if r.get('disease') not in UNCLEAR: continue
    dd=sidmap.get(r.get('source')) or doi(r.get('source'))
    c=sorted({i for k in (str(r.get('name')).lower(),str(r.get('marker')).lower()) for i in idx.get((dd,k),[])})
    if not c: stat['paper not in master / locus not matched']+=1;continue
    rows=s.loc[c];rc=str(r.get('chr') or '')
    if rc and (rows.chr==rc).any(): rows=rows[rows.chr==rc]
    T=set(zip(rows.trait_as_reported,rows.trait_full_name,rows.trait_category))
    if len(T)>1:
        rt=norm(str(r.get('trait') or ''));m=[t for t in T if rt and (norm(t[0])==rt or norm(t[1])==rt)]
        if len(m)!=1: stat['master lists several traits for the locus']+=1;continue
        T=set(m)
    a,b,cat=list(T)[0];name=spec(a,b);new=None
    if cat in CAT and not (cat=='Plant height' and name and not re.search('height',name,re.I) and a.upper()!='PH'): new=CAT[cat]
    if name:
        for pat,cls in EXACT:
            if re.search(pat,name,re.I): new=cls;break
    if not name and not new: stat['master trait not informative']+=1;continue
    ch={}
    if name and name!=r.get('trait'): ch['trait']=name
    if new and new!=r['disease']: ch['disease']=new;ch['_disease_was']=r['disease']
    if ch: chg[rid]=ch;stat['changed']+=1;moves[(r['disease'],ch.get('disease','(class kept)'))]+=1
    else: stat['already correct']+=1
print(dict(stat));
for k,v in moves.most_common(40):print(v,k)
if apply:
    n=0
    for fn,d in files.items():
        ed=False
        for r in d['reports']:
            ch=chg.get(r['id'])
            if ch:
                r.update(ch);r['trait_kind']='named';r['curation']=(r.get('curation') or '')+' | trait corrected from re-extraction master v2 (Dec 2026)';ed=True;n+=1
        if ed:
            t=open(fn,encoding='utf-8').read();compact=json.dumps(json.loads(t),ensure_ascii=False,separators=(',',':'))==t.rstrip('\n')
            open(fn,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')) if compact else json.dumps(d,ensure_ascii=False))
    print('copies written',n)
