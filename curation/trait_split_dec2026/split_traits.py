"""Owner, 11 Dec 2026: phenology, spike, grain and yield traits must each be specific (days to heading, anthesis, maturity,
grain filling period; spike and grain traits in their own sections). Records of the general categories are re-assigned from the
trait they report (evidence, 'trait as reported'/'Trait:' in the note, or the trait code of a standard QTL name such as QTkw, QHd,
QSl). Records whose trait cannot be read keep a 'trait not stated' class. Usage: split_traits.py [--dry]"""
import json,re,collections,sys,os
DRY='--dry' in sys.argv
os.chdir('/home/claude/wheatnhr-atlas/web')
h=open('index.html').read(); seeds=list(dict.fromkeys(re.findall(r'"(seed_[a-z0-9_]+\.json)"',h)))
SRC={'Phenology','Yield and yield components','Spike and grain morphology','Other agronomic traits'}
RENAME={'Phenology':'Phenology (trait not stated)','Yield and yield components':'Yield components (trait not stated)','Spike and grain morphology':'Spike and grain traits (trait not stated)'}
# (trait, regex on full text, case-insensitive)
FULL=[('Root system architecture',r'emergence angle|tip angle|root angle'),
 ('Grain quality',r'b-glucan|beta-glucan|\bfructan|gluten|\bglutenin|sedimentation'),
 ('Stem elongation timing',r't\[PH\[(start|stop)\]\]'),
 ('Vernalization and photoperiod response',r'vernali[sz]|photoperiod|\bVRN|\bPpd|FLOWERING LOCUS T|MADS-box|pseudo-response regulator'),
 ('Grain filling period',r'grain[- ]filling|heading to (seed )?maturation|\bGFP\b|\bGFD\b|filling duration|filling period'),
 ('Days to maturity',r'maturity|maturation|vegetation period|\bDTM\b|\bDMA\b|\bMD\b|\bDPM\b'),
 ('Days to anthesis (flowering)',r'anthesis|flowering|\bFT(begin|end)?\b|\bFD\b|\bDTA\b|\bDTF\b|\bDFL?\b'),
 ('Days to heading',r'heading|ear emergence|\bHD\b|\bDTH\b|\bDHE\b|\bHDI\b|\bHED\b'),
 ('Fertile spikelet number',r'fertile spikelet|\bFSN\b|\bFSS\b'),
 ('Sterile spikelet number',r'sterile spikelet|\bSSN\b|\bSSS\b|\bBSSN\b'),
 ('Spike compactness and density',r'compactness|spike density|ear density|\bSCN?\b|\bSPD\b'),
 ('Grain number per spike',r'(kernels?|grains?|seeds?) (number )?per (spike|ear)|(kernel|grain) number per (spike|ear)|grains? per ear|\bKNS\b|\bKPS\b|\bGNS\b|\bGNPS\b|\bTKNS\b|\bGpS\b|\bGNE\b'),
 ('Grain weight per spike',r'(kernel|grain) weight per (spike|ear)|\bKWS\b|\bGWS\b|\bGWPS\b'),
 ('Spikelet number per spike',r'spikelets? (number )?per spike|spikelet number|total spikelet|number of spikelets|\bSNS\b|\bSPS\b|\bTSN\b|\bTSS\b|\bSPSP\b'),
 ('Spike length',r'spike length|ear length|\bSPL\b|\bSL\b'),
 ('Spike number per plant or area',r'spikes? (number )?per (plant|square|m)|spike number|ear number|ears per|spikes/m|\bSNPP\b|\bSM2\b|\bEN\b'),
 ('Spike weight',r'ear weight|spike weight|\bSPW\b|\bEW\b'),
 ('Fruiting efficiency',r'fruiting efficiency|\bFEh?\b'),
 ('Awn traits',r'\bawn'),
 ('Spike branching and supernumerary spikelets',r'supernumerary|multirow|branched spike|spike branching|paired spikelet'),
 ('Thousand grain weight',r'thousand|1000|1,000|\bTKW\b|\bTGW\b|grain weight \(TGW|#-grain weight|# kernel weight'),
 ('Single grain weight',r'single (kernel|grain) weight|\bSKW\b|kernel weight\b(?! per)|grain weight \(GW'),
 ('Grain length-width ratio',r'ratio of (grain|kernel) length to (grain|kernel) width|length.{0,12}width ratio|length[- /]?(to[- ])?width|\bLWR\b|\bGLWR\b|\bKLW\b|length width ratio'),
 ('Grain length',r'(grain|kernel|seed) length|\bGL\b|\bKL\b'),
 ('Grain width',r'(grain|kernel|seed) width|\bKW\b(?! weight)'),
 ('Grain thickness',r'thickness|\bKT\b'),
 ('Grain area and shape',r'(grain|kernel|seed) (area|perimeter|roundness|size|shape|circularity|diameter)|grain area ratio|seed size'),
 ('Grain number per unit area',r'grain number ?/ ?m|grains? per (square|m)|\bGNO\b|grain number per m'),
 ('Grain number (unit not stated)',r'^grain number$|^GN$|^grain number \(GN\)$'),
 ('Harvest index',r'harvest index|\bHI\b'),
 ('Biomass and straw yield',r'biomass|straw yield|dry weight|\bBYP\b|\bSYP\b|\bBM\b'),
 ('Grain yield',r'grain yield|\byield\b|\bGY\b|\bYLD\b|\bKYP\b|\bGYPP\b'),
]
# trait codes of standard QTL names (Q<code>.<lab>-<chr> or Q<code>-<chr>)
CODE={'tkw':'Thousand grain weight','tgw':'Thousand grain weight','gw1000':'Thousand grain weight','skw':'Single grain weight',
 'kns':'Grain number per spike','kps':'Grain number per spike','gns':'Grain number per spike','gnps':'Grain number per spike','kpsp':'Grain number per spike','gpe':'Grain number per spike','kn':'Grain number per spike',
 'kws':'Grain weight per spike','gws':'Grain weight per spike','gl':'Grain length','kl':'Grain length','klen':'Grain length','kwid':'Grain width','gwid':'Grain width','klw':'Grain length-width ratio','lwr':'Grain length-width ratio','glw':'Grain length-width ratio',
 'ka':'Grain area and shape','ga':'Grain area and shape','kt':'Grain thickness','ktk':'Grain thickness',
 'hd':'Days to heading','hed':'Days to heading','dth':'Days to heading','dhe':'Days to heading','head':'Days to heading','eet':'Days to heading',
 'ft':'Days to anthesis (flowering)','fl':'Days to anthesis (flowering)','flt':'Days to anthesis (flowering)','dtf':'Days to anthesis (flowering)','dta':'Days to anthesis (flowering)','ant':'Days to anthesis (flowering)','at':'Days to anthesis (flowering)','fd':'Days to anthesis (flowering)',
 'md':'Days to maturity','dtm':'Days to maturity','dm':'Days to maturity','mat':'Days to maturity','dpm':'Days to maturity','pm':None,
 'gfp':'Grain filling period','gfd':'Grain filling period','gf':'Grain filling period',
 'sl':'Spike length','spl':'Spike length','el':'Spike length','sns':'Spikelet number per spike','sps':'Spikelet number per spike','tsn':'Spikelet number per spike','tss':'Spikelet number per spike','spn':'Spikelet number per spike','tspn':'Spikelet number per spike',
 'fsn':'Fertile spikelet number','fss':'Fertile spikelet number','ssn':'Sterile spikelet number','sss':'Sterile spikelet number','bssn':'Sterile spikelet number',
 'scn':'Spike compactness and density','sc':'Spike compactness and density','spd':'Spike compactness and density','cmp':'Spike compactness and density',
 'snpp':'Spike number per plant or area','sm':'Spike number per plant or area','spm':'Spike number per plant or area','spw':'Spike weight','sw':None,
 'gy':'Grain yield','yld':'Grain yield','yd':'Grain yield','gyp':'Grain yield','hi':'Harvest index','bm':'Biomass and straw yield','bio':'Biomass and straw yield'}
def tt(r):
    n=str(r.get('note') or ''); m=re.search(r'trait as reported:\s*([^)]*)\)',n) or re.search(r'\bTrait:\s*([^.;]*)',n)
    return (m.group(1) if m else '').strip()
def classify(r):
    t=(tt(r)+' | '+str(r.get('evidence') or '').split(';')[0]).strip(' |')
    if t:
        tt_=re.sub(r'Heterosis/dominance of ','',t)
        if len(re.findall(r',\s*[A-Za-z]',tt_))>=2 and not re.search(r'trait as reported',str(r.get('note',''))): return None,None
        for name,p in FULL:
            if re.search(p,tt_,re.I if not re.fullmatch(r'[\\b A-Z|()?!]+',p) else 0): return name,'trait text'
    m=re.match(r'^Q([A-Za-z]+?)(?:[.\-_]|\d)',str(r.get('name') or ''))
    if m:
        c=CODE.get(m.group(1).lower())
        if c: return c,'QTL name code'
    return None,None
moves=collections.Counter(); ex=collections.defaultdict(list); unk=collections.Counter()
for s in seeds:
    try: raw=open(s).read(); d=json.loads(raw)
    except: continue
    ch=False
    for r in d.get('reports',[]):
        old=r.get('disease')
        if old not in SRC: continue
        if str(r.get('id','')).startswith('PA_'):
            if old in RENAME and not DRY: r['disease']=RENAME[old]; ch=True
            continue
        new,how=classify(r)
        if new is None or new==old:
            if old in RENAME:
                new=RENAME[old]
            else: unk[old]+=1; continue
        if old=='Other agronomic traits' and how is None: continue
        moves[(old,new)]+=1
        if len(ex[(old,new)])<3: ex[(old,new)].append((r.get('name'),(tt(r) or str(r.get('evidence')))[:50]))
        if not DRY:
            r['disease']=new
            if not new.endswith('(trait not stated)'): r['note']=str(r.get('note','')).rstrip()+f" Trait class changed from {old} to {new} (from the {how}; Dec 2026)."
            ch=True
    if ch:
        c='\n' not in raw.strip(); json.dump(d,open(s,'w'),ensure_ascii=False,**({'separators':(',',':')} if c else {}))
tot=collections.Counter()
for (o,n),v in moves.items(): tot[n]+=v
for k,v in sorted(tot.items(),key=lambda x:-x[1]): print(f'{v:6d}  {k}')
if DRY:
    for k,v in sorted(moves.items(),key=lambda x:-x[1])[:60]: print(v,k,ex[k])
