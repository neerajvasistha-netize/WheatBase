import json,re
A=json.load(open('atlas_index.json')); AD=set(A['dois']); AT=set(A['titles'])
norm=lambda t: re.sub(r'[^a-z0-9]','',(t or '').lower())[:80]
STRESS=r"\b(drought|water[- ]?deficit|water stress|water[- ]limited|rain-?fed|heat|high[- ]temperature|thermotoleran\w*|salin\w*|salt|sodium|cold|frost|freez\w*|chill\w*|low[- ]temperature|winter hardiness|alumin\w*|acid soils?|waterlog\w*|flooding|submerg\w*|cadmium|heavy metals?|toxicity|boron|nitrogen[- ](use|uptake|stress|deficien\w*|limit\w*)|phosphorus|potassium|low[- ](n|p)|nutrient[- ]use|nitrogen efficiency|abiotic|osmotic|peg|stress\w*|tolerance|late[- ]sown|terminal|water (conditions|regimes?|availability)|irrigat\w*|nutrient availability|low nitrogen|nitrogen (levels?|fertili[sz]ation|regimes?)|contrasting water|moisture|limited water|elevated co2|ozone)\b"
BIOTIC=r"rust|yellow spot|leaf spot|spot blotch|streak|ergot|stinking|blight|mildew|blotch|septoria|fusarium|head scab|\bscab\b|disease|pathogen|resistan(ce|t) to|aphid|hessian|midge|nematode|virus|mosaic|bunt|smut|tan spot|eyespot|take-all|blast|insect|pest|fungal|bacterial|puccinia|zymoseptoria|bipolaris|mycotoxin|\bdon\b|deoxynivalenol|\bsawfly\b|mite"
MAPT=r"\bqtls?\b|quantitative trait|gwas|genome-wide association|association (mapping|analysis|study|studies)|linkage|fine[- ]mapping|map-based|positional cloning|bulked segregant|bsr-seq|qtl-seq|bsa\b|genetic mapping|mapping of|mapped|marker-trait|\bmtas?\b|\bqtns?\b|haplotype"
WH=r"wheat|triticum|durum|emmer|spelt|aegilops|einkorn"
OTHER=r"\b(rice|maize|barley|sorghum|soybean|arabidopsis|oat|rye|triticale|brachypodium|millet|cotton|tomato)\b"
GROUPS=[("Pre-harvest sprouting and dormancy",r"sprout|dormancy|germinat|seedling vigo|seed vigo|seed longevity"),
 ("Root system architecture",r"\broots?\b|root system|rooting"),
 ("Vegetation indices and phenomics",r"ndvi|vegetation ind|spectral|reflectance|uav|drone|high-throughput phenotyp|canopy temperature|remote sensing|image-based|imaging"),
 ("Grain colour and pigments",r"colou?r|pigment|anthocyan|carotenoid|lutein|purple|blue aleurone|red grain|black grain|flavon"),
 ("Grain quality",r"quality|protein content|grain protein|gluten|glutenin|gliadin|hardness|starch|amylose|amylopectin|dough|baking|bread-?making|milling|flour|zinc|\biron\b|\bfe\b|\bzn\b|micronutrient|mineral|element|arabinoxylan|fructan|polyphenol oxidase|ppo|lipoxygenase|falling number|semolina|noodle|phytate|phytic|selenium|dietary fib|test weight|vitreous|mixograph|farinograph|rheolog|sedimentation|puroindoline|biofortif|nutritional|oil content|lipid|tocopherol|phenolic|antioxidant"),
 ("Plant height",r"plant height|dwarf|reduced height|\brht|peduncle|internode|lodging|stem strength|culm|semi-dwarf|stature"),
 ("Phenology",r"heading|flowering|anthesis|maturity|earliness|vernali|photoperiod|\bvrn|\bppd|phenolog|developmental|grain filling|days to"),
 ("Spike and grain morphology",r"spike|spikelet|ear |floret|awn|grain size|kernel size|grain shape|kernel shape|grain length|kernel length|grain width|kernel width|grain morpholog|kernel morpholog|grain dimension|branch|glume|rachis|compact|sterile|fertility|male steril|seed size"),
 ("Tillering and plant architecture",r"tiller|architecture|leaf angle|flag leaf|leaf area|leaf size|leaf width|leaf length|leaf shape|leaf morph|stem diameter|stay-?green|chlorophyll|canopy|coleoptile|glaucous|wax|senescence|trichome|pubescen|photosynth|stomat|hairy|leaf colou?r|leaf rolling|carbon isotope|water-soluble carbohydrate|stem reserve|biomass"),
 ("Yield and yield components",r"yield|grain weight|kernel weight|thousand|grain number|kernel number|harvest index|productiv|agronomic|yield component|grains per|kernels per|grain filling rate"),
]
def classify(t,ab,fallback):
    for g,p in GROUPS:
        if re.search(p,t,re.I): return g
    for g,p in GROUPS:
        if len(re.findall(p,ab,re.I))>=3: return g
    return fallback
def mtype(s):
    s=s.lower(); m=[]
    if re.search(r'gwas|genome-wide association|association (mapping|analysis|study)|marker-trait|\bmta|\bqtn',s): m.append('GWAS')
    if re.search(r'\bqtls?\b|quantitative trait loc|linkage|\bril|doubled haploid|\bdh\b|recombinant inbred|f2 population|biparental|bi-parental',s): m.append('QTL mapping')
    if re.search(r'fine[- ]mapp|map-based|positional cloning|clon(ed|ing)',s): m.append('Fine mapping / cloning')
    if re.search(r'bulked segregant|bsr-seq|qtl-seq|\bbsa\b|bsa-seq',s): m.append('BSA')
    return '; '.join(m) or 'Mapping'
def keep(t,ab,journal,pt=()):
    T=t.lower(); X=(t+' '+ab).lower()
    if any(p in ('Review','Systematic Review','Meta-Analysis','Comment','Editorial','Erratum','Published Erratum','Retracted Publication','Retraction of Publication') for p in pt): return 'review/other type'
    if re.search(r'\breview\b|\boverview\b|perspective|advances in|progress in|recent advances|meta-?qtl|mqtl|meta-analys|meta analysis|erratum|correction to|retraction',T): return 'review/meta'
    if not re.search(WH,X) or (re.search(OTHER,T) and not re.search(WH,T)): return 'not wheat'
    if not re.search(MAPT,X): return 'no mapping'
    if re.search(STRESS,T,re.I): return 'abiotic stress'
    if re.search(BIOTIC,T,re.I): return 'biotic'
    if len(re.findall(r'drought|heat stress|salt stress|salinity|water[- ]deficit|abiotic stress|cold stress|frost',ab.lower()))>=3: return 'abiotic stress (abstract)'
    if len(re.findall(BIOTIC,ab.lower()))>=4: return 'biotic (abstract)'
    if re.search(r'gene family|genome-wide identification|genome-wide analysis of the|transcriptome analysis|expression analysis of|genomic selection|genomic prediction',T) and not re.search(r'\bqtl|gwas|association|mapping',T): return 'not mapping (gene family/GS/expression)'
    return ''
