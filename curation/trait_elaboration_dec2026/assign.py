"""Build id -> {trait, disease} for every record under an umbrella trait label.
trait = the trait as the source paper reports it, elaborated where the paper or the
record itself defines it; never invented."""
import json,glob,re,csv,collections,os

# ---- decoded abbreviation keys, each read from the source paper (see README) ----
GLUTO={'PMT':'peak maximum time','BEM':'maximum torque','AM':'torque 15 s before the maximum torque (BEM)',
 'PM':'torque 15 s after the maximum torque (BEM)','A1':'area from the start of the test to the first maximum',
 'A2':'area from the first maximum to the first minimum','A3':'area from the first minimum to AM',
 'A4':'area from AM to BEM','A5':'area from BEM to PM'}
REN={'SS':'stem strength','SSE':'single stem elasticity','LI1':'lodging index 1',
 'LI2':'lodging index 2','LI3':'lodging index 3'}
WU='EX_10_1186_S12870_022_03874_5'; RENS='EX_10_1007_S00122_025_04929_5'
GUO='EX_10_1007_S00122_023_04494_9'; ZHAO='EX_10_3389_FPLS_2022_1098560'
GUOMAP={'KNPS':('Kernel number per spike (KNPS)','Grain number per spike'),
        'SNPS':('Spikelet number per spike (SNPS)','Spikelet number per spike')}
ZHAOMAP={'GW.DT':('Grain width under drought treatment (GW.DT)','Grain width'),
         'GW.NC':('Grain width under normal conditions (GW.NC)','Grain width')}

PLACE=re.compile(r'^(agronomic\s*/\s*complex trait|mineral\s*/\s*heavy metal trait|grain & flour quality|'
 r'spike & grain morphology|insect/pest resistance|root architecture traits|quality trait|grain quality traits|'
 r'abiotic stress tolerance|biotic stress resistance|other|unknown|n/?a|complex trait|agronomic trait|'
 r'yield( and)? components?|phenology|foliar / spike disease resistance|grain yield & components|'
 r'gwas-derived qtl region|p value|log10 p value|significance|threshold)$',re.I)
JUNK=re.compile(r'^(model\s|pc\d|principal component)',re.I)
CODE=re.compile(r'^[0-9A-Z][0-9A-Za-z_\-/\.]{0,14}$')
CATCODE=re.compile(r'^[A-Za-z][A-Za-z /&-]*trait \(([A-Za-z0-9_.-]{1,12})\)$')  # "Agronomic/root trait (PH)"

def clean(s):
    s=s.strip().rstrip('.').strip()
    m=CATCODE.match(s)
    if m: return ('code',m.group(1))
    if PLACE.match(s) or JUNK.match(s): return ('none','')
    s=re.sub(r'\s*-\s*20\d\d[A-Za-z]*-?\d*h?$','',s)        # "... - 2020ABA-25h"
    s=re.sub(r'\s*-\s*environment\s*\d+$','',s,flags=re.I)   # "...-environment2"
    s=re.sub(r'^(19|20)\d\d(?=[A-Za-z])','',s)               # "2021Root length"
    s=s.strip().rstrip('-').strip()
    if not s: return ('none','')
    if CODE.match(s): return ('code',s)
    return ('trait',s[:1].upper()+s[1:])

PROMOTE=[(re.compile(r'pre-?harvest sprouting|sprouting tolerance|germination index|falling number',re.I),'Pre-harvest sprouting and dormancy'),
 (re.compile(r'^peduncle length',re.I),'Peduncle length'),
 (re.compile(r'^germination rate|^seed germination|^germination percentage',re.I),'Germination and seedling vigour'),
 (re.compile(r'^(shoot|seedling) length|^seedling (dry )?(weight|biomass)|^coleoptile',re.I),'Germination and seedling vigour'),
 (re.compile(r'^plant height$',re.I),'Plant height'),
 (re.compile(r'^grain width$',re.I),'Grain width'),
 (re.compile(r'^spike length$',re.I),'Spike length'),
 (re.compile(r'^lodging|stem strength|stem elasticity|culm strength|^stem breaking',re.I),'Stem strength and lodging resistance')]

rows=list(csv.DictReader(open('curation/trait_elaboration_dec2026/harvest.tsv'),delimiter='\t'))
# per-record environment label (holds the trait code for Ren 2025)
envof={}
ids=set(r['id'] for r in rows)
import sys; sys.path.insert(0,'curation/fastload_dec2026'); import fastio  # the bundles are packed (.json.gz.txt)
for f in fastio.files('web/fast','det*.json'):
    D=fastio.load(f)
    for k,v in D.items():
        if k in ids:
            m=re.search(r'environments:\s*([^;]+)',v.get('evidence') or '')
            if m: envof[k]=m.group(1).strip()

ASSIGN={}; stat=collections.Counter()
for r in rows:
    rid=r['id']; src=r['source']; raw=r['raw_trait'].strip(); exp=r['expansion'].strip()
    trait=''; dis=''
    if src==WU:
        m=re.match(r'^(1[79]|20)?(PMT|BEM|AM|PM|A[1-5])(blup)?$',raw)
        if m:
            p=GLUTO[m.group(2)]
            where=('BLUP across the three environments' if m.group(3) else
                   'environment code '+m.group(1)) if (m.group(3) or m.group(1)) else ''
            trait=f"Gluten aggregation: {p} ({m.group(2)})"+(f" — {where}" if where else '')
            dis='Grain quality'; stat['wu']+=1
    elif src==RENS:
        e=envof.get(rid,''); c=e.split('-',1)[1] if '-' in e else ''
        if c in REN:
            env=e.split('-',1)[0]
            where='BLUE across environments' if env.upper()=='BLUE' else f"environment {env}"
            trait=f"{REN[c][:1].upper()+REN[c][1:]} ({c}) — {where}"
            dis='Stem strength and lodging resistance'; stat['ren']+=1
    elif src==GUO and raw in GUOMAP:
        trait,dis=GUOMAP[raw]; stat['guo']+=1
    elif src==ZHAO and raw in ZHAOMAP:
        trait,dis=ZHAOMAP[raw]; stat['zhao']+=1
    elif src==ZHAO and raw.startswith('STI'):
        y=raw[3:]
        trait=f"Stress tolerance index ({raw})"+(" — across years" if y=='A' else f" — 20{y}" if y.isdigit() else '')
        dis='Drought stress'; stat['zhao']+=1
    if not trait:
        kind,val=clean(exp or raw)
        if kind=='trait': trait=val; stat['expansion']+=1
        elif kind=='code': trait='__CODE__'+val; stat['code']+=1
        else: stat['none']+=1
    if trait and not dis and not trait.startswith('__CODE__'):
        for rx,target in PROMOTE:
            if rx.search(trait) and target!=r['umbrella']: dis=target; stat['promoted']+=1; break
    if trait: ASSIGN[rid]={'trait':trait,**({'disease':dis} if dis else {})}
json.dump(ASSIGN,open('curation/trait_elaboration_dec2026/assign.json','w'),indent=0,sort_keys=True)
print('assigned',len(ASSIGN),'of',len(rows)); print(dict(stat))
c=collections.Counter(v['trait'] for v in ASSIGN.values() if not v['trait'].startswith('__CODE__'))
print('\ndistinct elaborated traits:',len(c))
for s,n in c.most_common(25): print(f"{n:6d}  {s[:78]}")
cc=collections.Counter(v['trait'][8:] for v in ASSIGN.values() if v['trait'].startswith('__CODE__'))
print('\ncode-only, distinct:',len(cc),' top:',', '.join(f"{k}({n})" for k,n in cc.most_common(12)))
