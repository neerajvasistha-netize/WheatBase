"""Apply trait descriptions from WheatBase_trait_evidence.xlsx (owner, 23 Dec 2026) to atlas records matched by 'Archive IDs'.
Only rows with Identifier match = 'Archive match' are used. A record whose rows give one description (or several that all map to the
same class) takes the description as `trait` and the mapped class as `disease`; records with conflicting traits are listed, not changed.
python3 -I this.py <xlsx> [--apply]"""
import openpyxl,collections,json,glob,re,sys
X=sys.argv[1];APPLY='--apply' in sys.argv
RULES=[ # (regex on lower-case description, class)
(r'carbon isotope','Carbon isotope discrimination'),(r'principal component','Multi-trait principal component'),
(r'spike internode length','Spike internode length'),(r'uppermost internode|peduncle','Peduncle length'),
(r'stem (bending|cross)','Stem strength'),(r'inner stem diameter|outer stem diameter|stem wall','Stem diameter'),(r'solidness','Stem solidness'),
(r'straw potassium use','Potassium use efficiency'),(r'straw nitrogen use','Nitrogen use efficiency'),(r'straw phosphorus use','Phosphorus use efficiency'),
(r'straw potassium conc','Straw potassium (K)'),(r'straw phosphorus conc','Straw phosphorus (P)'),(r'straw nitrogen conc','Nitrogen content'),
(r'straw nitrogen accum','Nitrogen accumulation'),(r'straw phosphorus accum','Phosphorus accumulation'),(r'grain potassium accum','Potassium accumulation'),
(r'grain nitrogen use','Nitrogen use efficiency'),(r'grain potassium use','Potassium use efficiency'),(r'phosphorus utili[sz]ation|phosphorus use','Phosphorus use efficiency'),
(r'total phosphorus uptake|tissue phosphorus','Phosphorus accumulation'),(r'grain nitrogen conc','Nitrogen content'),(r'grain phosphorus conc','Grain phosphorus (P)'),(r'grain potassium conc','Grain potassium (K)'),
(r'effective tiller|tiller number|number of tillers|tillers per|maximum tiller','Tiller number'),
(r'water use efficiency','Water use efficiency'),(r'photosynthetic rate','Photosynthetic rate'),(r'stomatal conductance|transpiration','Stomatal traits'),
(r'days to heading|heading date|heading time|relative heading','Days to heading'),(r'days to flowering|flowering duration','Days to flowering'),(r'days to booting','Days to booting'),
(r'days to maturity|physiological maturity|seed maturation','Days to maturity'),(r'grain filling (duration|period)','Grain filling period'),(r'grain filling rate','Grain filling rate'),
(r'thousand.(kernel|grain) weight|1000-grain|relative thousand','Thousand grain weight'),
(r'spikes per unit area|spike number per square|spike number per m|spikes per m','Spike number per unit area'),
(r'spikes per plant|spike number per plant|number of spikes per plant|ears per plant|number of fertile spikes','Spike number per plant'),
(r'basal sterile|apical sterile|^sterile spikelet','Sterile spikelet number'),(r'fertile spikelet','Fertile spikelet number'),
(r'spikelet number|total number of spikelets|number of spikelets','Spikelet number per spike'),(r'spikelet density|spike density','Spike density'),(r'spike compactness','Spike compactness'),
(r'spike length','Spike length'),(r'spike weight','Spike weight'),
(r'grain weight per (ear|spike)|kernel weight per spike','Grain weight per spike'),(r'grain weight per plant','Grain weight per plant'),
(r'grain number per|kernels per spike|kernel number per|seeds per spike|grains per ear|grains per spike|number of grains','Grain number per spike'),
(r'grain length','Grain length'),(r'grain width|kernel width','Grain width'),(r'grain thickness','Grain thickness'),(r'grain area|kernel area|kernel diameter|grain perimeter|kernel perimeter|kernel roundness','Grain area and shape'),
(r'harvest index','Harvest index'),(r'biological yield|biomass|straw yield|aboveground','Biomass and straw yield'),(r'hybrid seed set','Hybrid seed set'),
(r'grain yield|^yield|total yield','Grain yield'),(r'gluten','Gluten strength and content'),(r'sedimentation|zeleny','Sedimentation value'),
(r'grain hardness|skcs','Grain hardness'),(r'test weight','Test weight'),(r'flour (yield|recovery)','Flour yield'),
(r'protein','Grain protein content'),(r'starch','Starch content'),(r'mixograph|dough|water absorption|water binding','Dough rheology'),
(r'glaucous','Glaucousness and cuticular wax'),(r'awn type','Awn traits'),(r'anther extrusion','Anther extrusion'),
(r'chlorophyll','Chlorophyll content (SPAD)'),(r'flag leaf|leaf area|specific leaf','Leaf morphology'),
(r'germination','Germination and seedling vigour'),(r'seedling habit','Plant growth habit'),(r'coleoptile','Coleoptile length'),
(r'plant height','Plant height'),(r'lodging','Lodging resistance'),
(r'seminal root|nodal root|root dry|root angle|root number|root dry|shoot dry weight divided','Root system architecture'),
]
NEW={'Carbon isotope discrimination':('#2f8f83','Physiology'),'Photosynthetic rate':('#3aa655','Physiology'),'Days to booting':('#c07a2c','Phenology'),
 'Anther extrusion':('#b05fa0','Spike'),'Flour yield':('#b88a3c','Quality'),'Hybrid seed set':('#7a62c9','Hybridization')}
def cls_of(d):
    l=d.lower()
    for p,c in RULES:
        if re.search(p,l): return c
    return None
wb=openpyxl.load_workbook(X,read_only=True);rows=list(wb['Records'].iter_rows(min_row=5,values_only=True));h=rows[0][1:]
A=collections.defaultdict(list)
for r in rows[1:]:
    x=dict(zip(h,r[1:]))
    if x.get('Source ID') and x['Identifier match']=='Archive match' and x.get('Archive IDs'):
        for i in re.split(r'[;,|\s]+',str(x['Archive IDs'])):
            if i and x['Trait description'] not in A[i]: A[i].append(x['Trait description'])
UP={};skip=[];unm=collections.Counter()
for i,ds in A.items():
    cs={cls_of(d) for d in ds}
    if len(cs)==1 and None not in cs: UP[i]=(cs.pop(),ds[0] if len(ds)==1 else '; '.join(ds[:4])+(' …' if len(ds)>4 else ''))
    elif len(ds)==1: UP[i]=(None,ds[0]);unm[ds[0]]+=1
    else: skip.append((i,ds))
print('records',len(A),'update',len(UP),'(class too:',sum(1 for v in UP.values() if v[0]),') conflicting-traits skipped',len(skip))
print('unmapped descriptions',unm.most_common(15))
if '--list' in sys.argv: sys.exit()
n=0;cc=collections.Counter()
for fn in sorted(glob.glob('web/seed_*.json')):
    raw=open(fn,encoding='utf-8').read();d=json.loads(raw);ch=False
    compact=json.dumps(d,ensure_ascii=False,separators=(',',':'))==raw.rstrip('\n')
    for r in d['reports']:
        u=UP.get(r['id'])
        if not u or str(r['id']).startswith('PA_'):continue
        c,t=u
        if c and r.get('disease')!=c: r['_disease_was']=r.get('disease');r['disease']=c
        r['trait']=t;r['trait_kind']='named'
        if 'trait evidence workbook' not in (r.get('curation') or ''): r['curation']=(r.get('curation') or '')+' | trait description from the owner\'s trait evidence workbook (Dec 2026)'
        ch=True;n+=1;cc[c]+=1
    if ch and APPLY: open(fn,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')) if compact else json.dumps(d,ensure_ascii=False))
print('record copies changed',n);print(cc.most_common(12))
if APPLY:
    p='web/index.html';t=open(p,encoding='utf-8').read();mm=re.search(r'const DIS=(\[.*?\]);\n',t,re.S);D=json.loads(mm.group(1));have={e[0] for e in D}
    need={c for c,_ in UP.values() if c}
    for k,(col,sec) in NEW.items():
        if k in need and k not in have: D.append([k,col,sec])
    miss=[c for c in need if c not in {e[0] for e in D}];print('classes missing from DIS:',miss)
    open(p,'w',encoding='utf-8').write(t[:mm.start(1)]+json.dumps(D,ensure_ascii=False,separators=(',',':'))+t[mm.end(1):])
    json.dump(skip,open('curation/trait_evidence_conflicts_dec2026.json','w'),indent=0)
