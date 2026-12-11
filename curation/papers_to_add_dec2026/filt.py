import json,re,glob,collections,html
raw=json.load(open('crossref_raw.json')); A=json.load(open('atlas_dois.json'))
nt=lambda s: re.sub(r'[^a-z0-9]','',re.sub(r'<[^>]+>','',s.lower()))[:70]
AT=set()
for s in glob.glob('/home/claude/wheatnhr-atlas/web/seed_*.json'):
    d=json.load(open(s))
    for v in d.get('sources',{}).values():
        c=re.sub(r'<[^>]+>','',str(v.get('citation','')))
        m=re.search(r'\(\d{4}[a-z]?\)\.?\s*(.+?)\.\s',c) or re.search(r'\d{4}[a-z]?\)?[.,]\s*(.{25,}?)\.',c)
        if m: AT.add(nt(m.group(1)))
    for r in d.get('reports',[]):
        if r.get('id','').startswith('PA_') and r.get('title'): AT.add(nt(r['title']))
    for v in (d.get('papers') or {}).values():
        if v.get('title'): AT.add(nt(v['title']))
WHEAT=re.compile(r'\bwheat|triticum|\bspelt|\bdurum\b|aegilops tauschii',re.I)
MAP=re.compile(r'\bQTLs?\b|\bQTNs?\b|quantitative trait (loc|nucleot)|genome[- ]wide association|\bGWAS\b|association (mapping|analysis|study)|marker[- ]trait|\bMTAs?\b|fine[- ]mapping|fine map|map[- ]based clon|molecular(ly)? (mapping|mapped|characteri[sz]ation and mapping)|genetic (mapping|analysis and mapping)|\bmapping (of|and)\b|\bmapped\b|bulked[- ]segregant|BSR-?seq|QTL-?seq|\blinkage\b|genomic regions? (associated|controlling|for|underlying)|loci (associated|controlling|for|conferring|underlying)|locus (associated|controlling|for|conferring)|positional cloning',re.I)
EXC=re.compile(r'\breview\b|meta-?QTL|meta-?analys|\bMQTL|genomic (selection|prediction)(?!.*(QTL|GWAS|association))|erratum|correction to|retraction|corrigendum|book|chapter|\bperspective\b|\bprotocol\b|\bdatabase\b|\bsoftware\b|satellite|remote sensing|hyperspectral|\bUAV\b|image analysis',re.I)
NONWHEAT=re.compile(r'\b(rice|maize|barley|sorghum|soybean|arabidopsis|oat|rye|cotton|tomato|brassica)\b',re.I)
def cat(t):
    if re.search(r'genome[- ]wide association|\bGWAS\b|association (mapping|analysis|study)|marker[- ]trait|\bMTAs?\b|\bQTNs?\b|quantitative trait nucleot',t,re.I): return 'GWAS / QTN'
    if re.search(r'fine[- ]map|map[- ]based clon|positional cloning|\bgene\b.*\bmap|mapping of .*(gene|locus)\b|\b(Lr|Yr|Sr|Pm|Fhb|Tsn|Snn|Stb|H)\d+[a-z]?\b|resistance gene|novel gene|\bgene (for|conferring)|BSR-?seq|bulked[- ]segregant|QTL-?seq',t,re.I): return 'Gene mapping'
    return 'QTL mapping'
TR=[('Rusts',r'rust|(?-i:\b(Lr|Yr|Sr)\d)|puccinia'),('Powdery mildew',r'powdery mildew|blumeria|(?-i:\bPm\d)'),('Fusarium head blight',r'fusarium|head blight|\bFHB'),('Spot blotch / tan spot / Septoria / other leaf spots',r'spot blotch|bipolaris|tan spot|pyrenophora|septoria|zymoseptoria|leaf spot|\bblotch'),
    ('Other diseases',r'blast|virus|bunt|smut|eyespot|take-all|crown rot|nematode|disease|pathogen|resistance to'),('Insect pests',r'aphid|hessian|sawfly|insect|\bmites?\b|midge|\bpests?\b'),
    ('Yield and components',r'yield|grain weight|kernel weight|\bTKW|\bTGW|grain number|spikes?\b|spikelet|tiller|grain size|kernel size|grain shape|kernel'),('Phenology / height',r'heading|flowering|plant height|dwarf|maturity|vernali|photoperiod|earliness|height'),
    ('Abiotic stress',r'drought|\bheat\b|\bsalt|salinity|cold|frost|freezing|waterlogg|alumin|\bboron|stress|toleran'),('Grain quality / nutrition',r'quality|protein|gluten|zinc|\biron|\bZn\b|\bFe\b|mineral|nutri|hardness|colou?r|carotenoid|sprouting|dormancy|starch|milling|baking|cadmium|selenium'),
    ('Root / NUE / physiology',r'root|nitrogen|phosphorus|chlorophyll|stomata|canopy|photosynth|senescence|biomass|lodging|leaf|coleoptile|seedling')]
def trait(t):
    for n,p in TR:
        if re.search(p,t,re.I): return n
    return 'Other / several'
keep=[];C=collections.Counter()
for doi,p in raw.items():
    ti=html.unescape(html.unescape(p.get('title') or '')); su=html.unescape(html.unescape(p.get('subtitle') or ''))
    ti=re.sub(r'<[^>]+>','',ti); su=re.sub(r'<[^>]+>','',su)
    t=re.sub(r'\s+',' ',ti+((' '+su) if su and su.strip().lower()[:40] not in ti.lower() else '')).strip()
    if p.get('type') not in ('journal-article',): C['type']+=1; continue
    if not WHEAT.search(t): C['notwheat']+=1; continue
    if NONWHEAT.search(t) and not re.search(r'\bwheat\b',t,re.I): C['other crop']+=1; continue
    if not MAP.search(t): C['notmapping']+=1; continue
    if EXC.search(t): C['excluded type']+=1; continue
    if doi in A: C['in atlas/screened: '+A[doi].split(':')[0]]+=1; continue
    if nt(t) in AT: C['title in atlas']+=1; continue
    y=p.get('year')
    if not y or y<2000: C['year']+=1; continue
    keep.append(dict(doi=doi,title=t.strip(),authors=p.get('author_names') or p.get('authors'),year=y,journal=p.get('journal'),cited_by=p.get('cited_by'),category=cat(t),trait=trait(t)))
print(C); print(len(keep)); print(collections.Counter(k['category'] for k in keep)); print(collections.Counter(k['trait'] for k in keep))
json.dump(keep,open('candidates.json','w'))
import random; random.seed(1)
for k in random.sample(keep,15): print(k['year'],k['category'],'|',k['title'][:110])
CHK=re.compile(r'\b(pathogen|isolates?|virulence|populations? of (puccinia|zymoseptoria|fusarium|blumeria)|fungal|differentially expressed|expression analysis|linkage disequilibrium|diversity|segregation distortion|cytogenetic|karyotyp|consensus map|genetic map construction|construction of|transcriptom|proteom|metabolom|in the fungal|of the wheat (pathogen|fungus)|aphid genome)\b',re.I)
for k in keep:
    t=k['title']
    k['flag']='check: may not report wheat loci (pathogen, expression, diversity or map-only study)' if CHK.search(t) and not re.search(r'\bQTL|GWAS|genome-wide association|marker-trait|resistance gene',t,re.I) else ''
[k.update(journal=html.unescape(html.unescape(k['journal'] or ''))) for k in keep]; json.dump(keep,open('candidates.json','w')); print('flagged',sum(1 for k in keep if k['flag']))
