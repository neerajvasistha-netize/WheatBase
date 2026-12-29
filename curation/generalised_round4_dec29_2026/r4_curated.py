"""Round 4 (29 Dec 2026): per-paper trait codes read by hand from the paper text, for records still sitting in one of the five umbrella classes (Other agronomic traits, Yield components (trait not stated),
Grain quality, Spike and grain traits (trait not stated), Grain number (unit not stated)). Same format as ../generalised_round3_dec26_2026/r3_curated.py.
CODES[source][code] = (atlas class, paper wording); the lookup is case-insensitive. Codes are per paper, never global. QUOTES[source] lists strings that must occur in the paper text
(whitespace and case ignored): they are the definitions of the codes, checked again by verify_r4.py before anything is written. NEWC = new one-trait classes -> section."""
CODES = {}; QUOTES = {}; NEWC = {}; NAME_RULES = {}
def put(src, mapping, quotes=()):
    CODES.setdefault(src, {}).update(mapping); QUOTES.setdefault(src, []).extend(quotes)
def new(section, *names):
    for n in names: NEWC[n] = section

# --- Yang et al. 2007 (Genetics 176): stem water-soluble carbohydrates and grain filling under drought; abbreviation footnote of Table 1
new('Agronomic', 'Stem water-soluble carbohydrates at flowering stage', 'Stem water-soluble carbohydrates at grain-filling stage', 'Stem water-soluble carbohydrates at maturity stage',
    'Accumulation efficiency of stem water-soluble carbohydrates', 'Remobilization efficiency of stem water-soluble carbohydrates')
new('Grain', 'Thousand grain weight at grain-filling stage'); new('Phenology', 'Grain-filling efficiency at early stage', 'Grain-filling efficiency at late stage')
put('EX_10_1534_GENETICS_106_068361', {
  'SWSCF': ('Stem water-soluble carbohydrates at flowering stage', 'stem water-soluble carbohydrates at the flowering stage (SWSCF)'),
  'SWSCG': ('Stem water-soluble carbohydrates at grain-filling stage', 'stem water-soluble carbohydrates at the grain-filling stage (SWSCG)'),
  'SWSCM': ('Stem water-soluble carbohydrates at maturity stage', 'stem water-soluble carbohydrates at the maturity stage (SWSCM)'),
  'AESWC': ('Accumulation efficiency of stem water-soluble carbohydrates', 'accumulation efficiency of stem water-soluble carbohydrates (AESWC)'),
  'RESWC': ('Remobilization efficiency of stem water-soluble carbohydrates', 'remobilization efficiency of stem water-soluble carbohydrates (RESWC)'),
  'TGWG': ('Thousand grain weight at grain-filling stage', 'thousand-grain weight at the grain-filling stage, 14 DAF (TGWG)'),
  'TGWM': ('Thousand grain weight', 'thousand-grain weight at the maturity stage (TGWM)'),
  'GFEE': ('Grain-filling efficiency at early stage', 'grain-filling efficiency at the early stage, before 14 DAF (GFEE)'),
  'GFEL': ('Grain-filling efficiency at late stage', 'grain-filling efficiency at the late stage, from 14 DAF to grain maturity (GFEL)')},
  ['SWSCF, stem water-soluble carbohydrates at the flowering stage', 'SWSCG, stem water-soluble carbohydrates at the grain-filling stage', 'SWSCM, stem water-soluble carbohydrates at the maturity stage',
   'AESWC, accumulation efficiency of stem water-soluble carbohydrates', 'RESWC, remobilization efficiency of stem water-soluble carbohydrates', 'TGWG, thousand-grain weight at the grain-filling stage (14 DAF)',
   'TGWM, thousand-grain weight at the maturity stage', 'GFEE, grain-filling efficiency at the early stage (before 14 DAF)', 'GFEL, grain-filling efficiency at the late stage (from 14 DAF to grain maturity)'])

# --- Wang et al. 2011 (Plant Science): fatty acid content in grain; Table footnote "Pal, palmitic acid; Ste, stearic acid; Ole, oleic acid; Lin, linoleic acid; Linn, linolenic acid"
new('Quality', 'Palmitic acid content', 'Stearic acid content', 'Oleic acid content', 'Linoleic acid content', 'Linolenic acid content')
put('EX_10_1016_J_PLANTSCI_2011_03_020', {
  'Pal': ('Palmitic acid content', 'palmitic acid content of grain (Pal)'), 'Ste': ('Stearic acid content', 'stearic acid content of grain (Ste)'),
  'Ole': ('Oleic acid content', 'oleic acid content of grain (Ole)'), 'Lin': ('Linoleic acid content', 'linoleic acid content of grain (Lin)'),
  'Linn': ('Linolenic acid content', 'linolenic acid content of grain (Linn)')},
  ['Pal, palmitic acid; Ste, stearic acid; Ole, oleic acid; Lin, linoleic acid; Linn, linolenic acid', 'QTL mapping for fatty acid content in grain'])

# --- Schoppach et al. (J Exp Bot): abbreviation list "NTIL, number of tillers; SDAB, abaxial stomata density; SDAD, adaxial stomata density; SLP, slope of the linear regression linking daytime TR and VPD;
#     TRN, night-time TR; WPLA, whole-plant leaf area; WPSLA, whole-plant specific leaf area"
new('Physiology', 'Slope of transpiration rate response to vapour pressure deficit', 'Night-time transpiration rate', 'Abaxial stomatal density', 'Adaxial stomatal density')
new('Agronomic', 'Whole-plant leaf area', 'Whole-plant specific leaf area')
put('EX_10_1093_JXB_ERW125', {
  'SLP': ('Slope of transpiration rate response to vapour pressure deficit', 'slope of the linear regression linking daytime TR and VPD (SLP)'),
  'TRN': ('Night-time transpiration rate', 'night-time transpiration rate (TRN)'),
  'SDAB': ('Abaxial stomatal density', 'abaxial stomata density (SDAB)'), 'SDAD': ('Adaxial stomatal density', 'adaxial stomata density (SDAD)'),
  'NTIL': ('Tiller number', 'number of tillers (NTIL)'), 'WPLA': ('Whole-plant leaf area', 'whole-plant leaf area (WPLA)'), 'WPSLA': ('Whole-plant specific leaf area', 'whole-plant specific leaf area (WPSLA)')},
  ['NTIL, number of tillers', 'SDAB, abaxial stomata density', 'SDAD, adaxial stomata density', 'SLP, slope of the linear regression linking daytime TR and VPD', 'TRN, night-time TR', 'WPLA, whole-plant leaf area', 'WPSLA, whole-plant specific leaf area'])

# --- Zhao et al. 2014 (Euphytica 198): potassium-deficiency tolerance at the seedling stage; abbreviation list of the paper
new('Root', 'Total root length', 'Total root surface area', 'Root activity')
new('Macronutrient', 'Root potassium (K+) concentration', 'Shoot potassium (K+) concentration', 'Root sodium (Na+) concentration', 'Shoot sodium (Na+) concentration', 'Root calcium (Ca2+) concentration',
    'Shoot calcium (Ca2+) concentration', 'Root magnesium (Mg2+) concentration', 'Shoot magnesium (Mg2+) concentration')
new('Physiology', 'Peroxidase activity', 'Superoxide dismutase activity', 'Malondialdehyde content')
put('EX_10_1007_S10681_014_1091_7', {
  'SDW': ('Shoot dry weight', 'shoot dry weight (SDW)'), 'RDW': ('Root dry weight', 'root dry weight (RDW)'), 'TRV': ('Root volume', 'total root volume (TRV)'),
  'TRL': ('Total root length', 'total root length (TRL)'), 'TRS': ('Total root surface area', 'total root surface area (TRS)'), 'RAD': ('Average root diameter', 'root average diameter (RAD)'),
  'KCR': ('Root potassium (K+) concentration', 'root K+ concentration (KCR)'), 'KCS': ('Shoot potassium (K+) concentration', 'shoot K+ concentration (KCS)'),
  'NCR': ('Root sodium (Na+) concentration', 'root Na+ concentration (NCR)'), 'NCS': ('Shoot sodium (Na+) concentration', 'shoot Na+ concentration (NCS)'),
  'CCR': ('Root calcium (Ca2+) concentration', 'root Ca2+ concentration (CCR)'), 'CCS': ('Shoot calcium (Ca2+) concentration', 'shoot Ca2+ concentration (CCS)'),
  'MCR': ('Root magnesium (Mg2+) concentration', 'root Mg2+ concentration (MCR)'), 'MCS': ('Shoot magnesium (Mg2+) concentration', 'shoot Mg2+ concentration (MCS)'),
  'RA': ('Root activity', 'root activity (RA)'), 'POD': ('Peroxidase activity', 'peroxidase (POD)'), 'SOD': ('Superoxide dismutase activity', 'superoxide dismutase (SOD)'),
  'MDA': ('Malondialdehyde content', 'malondialdehyde (MDA)')},
  ['SDW Shoot dry weight', 'RDW Root dry weight', 'TRV Total root volume', 'TRL Total root length', 'TRS Total root surface area', 'RAD Root average diameter', 'KCR Root K', 'KCS Shoot K', 'NCR Root Na',
   'NCS Shoot Na', 'CCR Root Ca', 'CCS Shoot Ca', 'MCR Root Mg', 'MCS Shoot Mg', 'RA Root activity', 'POD Peroxidase', 'SOD Superoxide dismutase', 'MDA Malondialdehyde'])

# --- Hu et al. 2021 (Agronomy 11): seed coat colour parameters L (brightness), a (redness), b (yellowness) in the CIE system; QTL names qCIE-a-.., qCIE-b-.., qCIE-L-..
new('Pigmentation', 'Grain redness (a*)', 'Grain yellowness (b*)')
NAME_RULES['EX_10_3390_AGRONOMY11020227'] = [(r'^qCIE-a-', 'Grain redness (a*)', 'seed coat colour redness (CIE-a)'), (r'^qCIE-b-', 'Grain yellowness (b*)', 'seed coat colour yellowness (CIE-b)'),
                                              (r'^qCIE-L-', 'Grain lightness (L*)', 'seed coat colour brightness (CIE-L)')]
QUOTES['EX_10_3390_AGRONOMY11020227'] = ['Brightness (L), redness (a)', 'qCIE-a-3B-1']

# --- single-paper abbreviations that the paper spells out in its own text
put('EX_10_1007_S10681_019_2426_1', {'PHT': ('Plant height', 'plant height (PHT)')}, ['plant height (PHT'])
new('Macronutrient', 'Nitrogen uptake', 'Phosphorus uptake')
put('EX_10_3390_AGRICULTURE13010210', {'RDW': ('Root dry weight', 'root dry weight (RDW)'), 'SDW': ('Shoot dry weight', 'shoot dry weight (SDW)'), 'NUP': ('Nitrogen uptake', 'nitrogen uptake (NUP)'),
  'PUP': ('Phosphorus uptake', 'phosphorus uptake (PUP)')}, ['nitrogen uptake (NUP)', 'phosphorus uptake (PUP)', 'shoot dry weight (SDW)'])
new('Grain', 'Grain number per fertile spikelet', 'Grain number per spikelet', 'Grain number per plant', 'Grain surface area')
put('DX_WB_B35_1681', {'Gnfs': ('Grain number per fertile spikelet', 'grain number per fertile spikelet (Gnfs)'), 'Gnts': ('Grain number per spikelet', 'grain number per spikelet (Gnts)'),
  'Sne': ('Spikelet number per spike', 'spikelet number per ear (Sne)'), 'Fse': ('Fertile spikelet number', 'number of fertile spikelets per ear (Fse)'),
  'Gnp': ('Grain number per plant', 'grain number per plant (Gnp)'), 'Snp': ('Spike number per plant', 'spike number per plant (Snp)'), 'PdL': ('Peduncle length', 'peduncle length (PdL)'),
  'Gwp': ('Grain weight per plant', 'grain weight per plant (Gwp)')},
  ['Gnfs Grain number per fertile spikelet', 'Sne Spikelet number per ear', 'Gnp Grain number per plant', 'Snp Spike number per plant', 'PdL Peduncle length', 'Gwp Grain weight per plant'])
put('DX_WB_B12_0596', {'Peri': ('Grain perimeter', 'perimeter of grain (Peri)'), 'Sur': ('Grain surface area', 'surface area of grains (Sur)')}, ['perimeter of grain (Peri)', 'surface area of grains (Sur)'])
put('DX_WB_B30_1438', {'Glwr': ('Grain length-width ratio', 'grain length-width ratio (GLWR)'), 'Gas': ('Grain area', 'grain area size (GAS)'), 'Gpl': ('Grain perimeter', 'grain perimeter length (GPL)')},
    ['grain length-width ratio (GLWR)', 'grain area size (GAS)'])
put('EX_10_1007_S11105_014_0726_0', {'Gnu': ('Grain number per spike', 'grain number per spike (Gnu)')}, ['grain number per spike (Gnu)'])
put('DX_WB_B16_0781', {'Ssm': ('Spike number per unit area', 'spike number per square meter (SSM)')}, ['Spike number per square meter (SSM)'])
put('EX_10_2135_CROPSCI2010_06_0359', {'Spsm': ('Spike number per unit area', 'spikes per square meter (SPSM)'), 'Tkwt': ('Thousand grain weight', '1000-kernel weight (TKWT)'),
  'Gvwt': ('Test weight', 'grain volume weight (GVWT)')}, ['SPSM, spikes per square meter', 'TKWT, 1000-kernel weight', 'GVWT, grain volume weight'])
put('DX_WB_B6_0287', {'Ssv': ('Sedimentation value', 'sedimentation volume (SSV)')}, ['volume (SSV)'])
new('Spike', 'Spike formation rate'); new('Agronomic', 'Tiller number at early stage per unit area', 'Tiller number during pre-winter per unit area')
put('DX_WB_B15_0727', {'SR': ('Spike formation rate', 'spike formation rate per unit area (SR)'), 'TNE': ('Tiller number at early stage per unit area', 'tiller number at early stage per unit area (TNE)'),
  'TNW': ('Tiller number during pre-winter per unit area', 'tiller number during pre-winter per unit area (TNW)')},
  ['SR, spike formation rate per unit area', 'TNE, tiller number at early stage per unit area', 'TNW, tiller number during pre-winter per unit area'])

# ===================== batch 2 (29 Dec 2026) =====================
# Liu et al. 2019: "grain number (GN) per unit area of land", estimated as GY / TGW
put('SX_LIU2019SB', {'GN': ('Grain number per unit area', 'grain number (GN) per unit area')}, ['grain number (GN) per unit area of land'])
# DX_WB_B23_1116: "days to heading (Hdg)"; table of traits "Grain filling time Gft ... Period of time between date of heading and ..."
put('DX_WB_B23_1116', {'Hdg': ('Days to heading', 'days to heading (Hdg)'), 'Gft': ('Grain filling period', 'grain filling time (Gft)')}, ['days to heading (Hdg)', 'Grain filling time Gft'])
# DX_WB_B6_0271: derived indices of grain yield and grain protein
new('Yield', 'Grain yield deviation'); new('Quality', 'Grain protein yield', 'Equal-weight index of grain yield and grain protein content', 'Bran weight', 'Shorts weight')
put('DX_WB_B6_0271', {'Gpd': ('Grain protein deviation', 'grain protein deviation (GPD)'), 'Gyd': ('Grain yield deviation', 'grain yield deviation (GYD)'),
  'Gpy': ('Grain protein yield', 'grain protein yield (GPY)'), 'Ewpy': ('Equal-weight index of grain yield and grain protein content', 'equal-weight protein yield index of GY and GPC (EWPY)')},
  ['grain protein deviation (GPD)', 'grain yield deviation (GYD)', 'grain protein yield (GPY)', 'equal weights for GY and GPC (EWPY)'])
# DX_WB_B26_1240: "Ground cover at late spring (GC-S)", ground cover pre-winter (GC-W), canopy temperature depression (CTD-..)
new('Physiology', 'Canopy temperature depression')
put('DX_WB_B26_1240', {'GC': ('Crop ground cover', 'ground cover (GC)'), 'CTD': ('Canopy temperature depression', 'canopy temperature depression (CTD)')}, ['Ground cover at late spring (GC-S)', 'canopy temperature depression'])
# EX_10_1007_S10681_011_0463_5 (salinity, ITMI): "tillers per plant (Tn)", "ear weight (Ew)", "spikelet number (Snu)", "number of grains per ear (Gnu)", "plant height (Ht)"
put('EX_10_1007_S10681_011_0463_5', {'Tn': ('Tiller number', 'tillers per plant (Tn)'), 'Ew': ('Spike weight', 'ear weight (Ew)'), 'Ht': ('Plant height', 'plant height (Ht)'),
  'Gnu': ('Grain number per spike', 'number of grains per ear (Gnu)'), 'Snu': ('Spikelet number per spike', 'spikelet number (Snu)')},
  ['plant height (Ht)', 'weight (Ew), spikelet number (Snu)', 'per ear (Gnu)', 'tillers per plant (Tn)'])
# DX_WB_B36_1727: "Plant structure type (PT)", "spike neck length (SNL)", "kernel width (KW)"
new('Agronomic', 'Plant structure type')
put('DX_WB_B36_1727', {'Pt': ('Plant structure type', 'plant structure type (PT)'), 'Snl': ('Length of spike neck', 'spike neck length (SNL)'), 'Kw': ('Grain width', 'kernel width (KW)')},
  ['Plant structure type (PT)', 'spike neck length (SNL)', 'Kernel width (KW/mm)'])
# DX_WB_B22_1075 (milling): "flour yield (Fyld); flour ash content (Fash); and flour protein content (Fpc)"; "the weight of the flour, shorts, and bran were recorded"
put('DX_WB_B22_1075', {'Fyld': ('Flour yield', 'flour yield (Fyld)'), 'Fash': ('Flour ash content', 'flour ash content (Fash)'), 'Fpc': ('Flour protein content', 'flour protein content (Fpc)'),
  'Bran': ('Bran weight', 'weight of bran'), 'Shorts': ('Shorts weight', 'weight of shorts')},
  ['flour yield (Fyld)', 'flour ash content (Fash)', 'flour protein content (Fpc)', 'weight of the flour, shorts, and bran were recorded'])
# DX_WB_B27_1283: trait table "SH Shoot height per plant cm", "RNC Root N content per plant mg plant-1", ...
new('Agronomic', 'Shoot height'); new('Root', 'Axial root number')
new('Macronutrient', 'Root nitrogen content per plant', 'Shoot nitrogen content per plant', 'Total nitrogen content per plant', 'Root phosphorus content per plant', 'Shoot phosphorus content per plant',
    'Total phosphorus content per plant', 'Total potassium content per plant')
put('DX_WB_B27_1283', {'Sh': ('Shoot height', 'shoot height per plant (SH)'), 'Arn': ('Axial root number', 'numbers of axial roots (ARN)'), 'Sdw': ('Shoot dry weight', 'shoot dry weight (SDW)'),
  'Rdw': ('Root dry weight', 'root dry weight (RDW)'), 'Tdw': ('Total dry weight', 'total dry weight per plant (TDW)'),
  'Rnc': ('Root nitrogen content per plant', 'root N content per plant (RNC)'), 'Snc': ('Shoot nitrogen content per plant', 'shoot N content per plant (SNC)'), 'Tnc': ('Total nitrogen content per plant', 'total N content per plant (TNC)'),
  'Rpc': ('Root phosphorus content per plant', 'root P content per plant (RPC)'), 'Spc': ('Shoot phosphorus content per plant', 'shoot P content per plant (SPC)'), 'Tpc': ('Total phosphorus content per plant', 'total P content per plant (TPC)'),
  'Rkc': ('Root potassium content per plant', 'root K content per plant (RKC)'), 'Skc': ('Shoot potassium content per plant', 'shoot K content per plant (SKC)'), 'Tkc': ('Total potassium content per plant', 'total K content per plant (TKC)')},
  ['SH Shoot height per plant', 'ARN', 'root dry weight (RDW)', 'TDW Total dry weight per plant', 'RNC Root N content per plant', 'SNC Shoot N content per plant', 'TNC Total N content per plant',
   'RPC Root P content per plant', 'SPC Shoot P content per plant', 'TPC Total P content per plant', 'RKC Root K content per plant', 'SKC Shoot K content per plant', 'TKC Total K content per plant'])
put('DX_WB_B31_1523', {'Fspn': ('Fertile spikelet number', 'fertile spikelet number (FSPN)'), 'Sspn': ('Sterile spikelet number', 'sterile spikelet number (SSPN)')}, ['ber (FSPN), sterile spikelet number (SSPN)'])
put('DX_WB_B33_1592', {'Ker': ('Grain number per spike', 'kernels per spike (KER)')}, ['kernels per spike (KER)'])
put('DX_WB_B28_1338', {'Gwe': ('Grain weight per spike', 'grain weight per ear (GWE)')}, ['weight per ear (GWE)'])
put('DX_WB_B36_1751', {'Gsp': ('Grain number per spikelet', 'grains per spikelet (GSP)')}, ['GSP, grains per spikelet'])
put('EX_10_3389_FPLS_2017_01705', {'Gp': ('Grain perimeter', 'grain perimeter (GP)')}, ['GP, Grain perimeter'])
put('EX_10_3390_BIOTECH11030032', {'Pdl': ('Peduncle length', 'peduncle length (PDL)')}, ['peduncle length (PDL)'])
new('Grain', 'Embryo area', 'Embryo width')
put('DX_WB_B37_1802', {'EA': ('Embryo area', 'embryo area (EA)'), 'EW': ('Embryo width', 'embryo width (EW)')}, ['embryo width (EW), embryo area (EA)'])
put('EX_10_1007_S12041_013_0253_Z', {'Rsdwr': ('Root to shoot dry weight ratio', 'root to shoot dry weight ratio (RSDWR)')}, ['root to shoot dry weight ratio (RSDWR)'])
put('DX_WB_B37_1812', {'Pod': ('Grain peroxidase activity', 'peroxidase (POD) activity in grain')}, ['Peroxidase (POD) activity in grain'])
put('EX_10_1534_GENETICS_107_084939', {'Phs': ('Pre-harvest sprouting', 'pre-harvest sprouting (PHS)')}, ['PHS was assessed by way of three measures'])
put('EX_10_1007_S10681_012_0647_7', {'Rl': ('Maximum root length', 'maximum root length (RL)')}, ['Maximum root length (RL)'])
put('EX_10_1038_S41598_020_75703_4', {'lr': ('Leaf rolling', 'leaf rolling (LR)')}, ['Leaf Rolling (LR)'])
put('EX_10_1007_S10681_014_1283_1', {'Fv': ('Maximum photochemical efficiency of PSII (Fv/Fm)', 'ratio of variable (Fv) to maximum fluorescence (Fm), Fv/Fm')}, ['variable fluorescence (Fv) to maximum fluorescence (Fm)'])
new('Spike', 'Spike-layer uniformity')
put('DX_WB_B4_0160', {'Slu': ('Spike-layer uniformity', 'spike-layer uniformity (SLU)')}, ['Spike-layer uniformity (SLU)'])
put('EX_10_3389_FPLS_2016_00273', {'spad': ('Chlorophyll content (SPAD)', 'SPAD value (greenness)')}, ['SPAD readings'])
put('DX_WB_B30_1434', {'By': ('Biological yield', 'Biological yield')}, ['Biological yield'])

# ===================== Batch 3 (29 Dec 2026) =====================
# --- SX_046 (Yu et al. 2021, Agronomy 11:2519): mixograph midline traits; abbreviation list of the paper and the Methods sentence that fixes left/right of the peak and time_X
new('Quality', 'Mixograph midline mixing tolerance', 'Mixograph midline tail integral', 'Mixograph midline integral at eight minutes', 'Mixograph midline tail slope')
put('SX_046', {
  'mlv': ('Mixograph midline left-of-peak value', 'midline left value (MLV): mixograph value one minute before the peak (left of the peak)'),
  'mlw': ('Mixograph midline left-of-peak width', 'midline left width (MLW): mixograph width one minute before the peak (left of the peak)'),
  'mmst': ('Mixograph midline mixing tolerance', 'midline mixing stability or tolerance (MMST)'),
  'mri': ('Mixograph midline right integral', 'midline right integral (MRI)'),
  'mrw': ('Mixograph midline right-of-peak width', 'midline right width (MRW): mixograph width two minutes after the peak (right of the peak)'),
  'mti': ('Mixograph midline tail integral', 'midline tail integral (MTI)'),
  'mts': ('Mixograph midline tail slope', 'midline tail slope (MTS)'),
  'mtv': ('Mixograph midline curve tail value', 'midline tail value (MTV): mixograph value at the tail (end of mixing)'),
  'mtxi': ('Mixograph midline integral at eight minutes', 'midline time_X integral (MTX, MTXI): mixograph integral at time_X (the eight minutes of mixing)'),
  'mtxv': ('Mixograph midline value at eight minutes', 'midline time_X value (MTXV): mixograph value at time_X (the eight minutes of mixing)')},
  ['MLV midline left value', 'MLW midline left width', 'MMST midline mixing stability or tolerance', 'MRI midline right integral', 'MRW midline right width', 'MTI midline tail integral',
   'MTS midline tail slope', 'MTV midline tail value', 'MTX midline time_X integral', 'MTXV midline time _X value',
   'one minute before the peak (left of the peak)', 'two minutes after the peak (right of the peak)', 'tail (at the end of mixing)', 'time_X (at the eight minutes of mixing)',
   'MLS, MPV, MTI, MTXI, and MMST'])

# --- SX_025 (Daba et al. 2018, Front Plant Sci 9:1045): "kernel weight (KW) and kernel length (KL)"; KW = "weight of two replicates of 100 kernels ... expressed in milligram"; loci QKWpur-, QKLpur- (pur = Purdue)
put('SX_025', {'KWpur': ('Hundred grain weight', 'kernel weight (KW), weight of 100 kernels'), 'KLpur': ('Grain length', 'kernel length (KL)')},
  ['kernel weight (KW)', 'kernel length (KL)', 'weight of two replicates of 100 kernels', 'expressed in milligram'])
# --- DX_WB_B4_0166 (Li et al. 2022, PeerJ 13262): stomata on wheat glumes; Table footnote "SL, stomatal length; SW, stomatal width; PCI, Potential conductance index; SA, Stomatal area; SRA, Stomatal relative area; t, top of glume; m, middle of glume; b, base of glume"
new('Physiology', 'Glume stomatal density', 'Glume stomatal length', 'Glume stomatal width', 'Glume stomatal potential conductance index', 'Glume stomatal area', 'Glume stomatal relative area')
put('DX_WB_B4_0166', {
  'SDt': ('Glume stomatal density', 'stomatal density on the top of the glume (SDt)'), 'SDm': ('Glume stomatal density', 'stomatal density on the middle of the glume (SDm)'), 'SDb': ('Glume stomatal density', 'stomatal density on the base of the glume (SDb)'),
  'SLt': ('Glume stomatal length', 'stomatal length on the top of the glume (SLt)'), 'SLm': ('Glume stomatal length', 'stomatal length on the middle of the glume (SLm)'), 'SLb': ('Glume stomatal length', 'stomatal length on the base of the glume (SLb)'),
  'SWt': ('Glume stomatal width', 'stomatal width on the top of the glume (SWt)'), 'SWm': ('Glume stomatal width', 'stomatal width on the middle of the glume (SWm)'), 'SWb': ('Glume stomatal width', 'stomatal width on the base of the glume (SWb)'),
  'PCIt': ('Glume stomatal potential conductance index', 'potential conductance index of stomata, top of the glume (PCIt)'), 'PCIm': ('Glume stomatal potential conductance index', 'potential conductance index of stomata, middle of the glume (PCIm)'),
  'PCIb': ('Glume stomatal potential conductance index', 'potential conductance index of stomata, base of the glume (PCIb)'),
  'SAt': ('Glume stomatal area', 'stomatal area, top of the glume (SAt)'), 'SAm': ('Glume stomatal area', 'stomatal area, middle of the glume (SAm)'), 'SAb': ('Glume stomatal area', 'stomatal area, base of the glume (SAb)'),
  'SRAt': ('Glume stomatal relative area', 'stomatal relative area, top of the glume (SRAt)'), 'SRAm': ('Glume stomatal relative area', 'stomatal relative area, middle of the glume (SRAm)'),
  'SRAb': ('Glume stomatal relative area', 'stomatal relative area, base of the glume (SRAb)')},
  ['Stomatal density (SD), stomatal length (SL), and stomatal width (SW) on the top, middle, and base of wheat glumes', 'PCI, Potential conductance index; SA, Stomatal area; SRA, Stomatal relative area; t, top of glume; m, middle of glume; b, base of glume',
   'Potential conductance index (PCI) = SL2', 'Stomatal relative area (SRA) = SD'])
# --- DX_WB_B39_1886 (Crop Pasture Sci 70:509): textural property traits of northern-style Chinese steamed bread (CSB); abstract names each QTL for its trait
new('Quality', 'Steamed bread springiness', 'Steamed bread cohesiveness', 'Steamed bread resilience', 'Steamed bread gumminess', 'Steamed bread chewiness')
put('DX_WB_B39_1886', {
  'Sp': ('Steamed bread springiness', 'springiness of northern-style Chinese steamed bread'), 'Co': ('Steamed bread cohesiveness', 'cohesiveness of northern-style Chinese steamed bread'),
  'Re': ('Steamed bread resilience', 'resilience of northern-style Chinese steamed bread'), 'Gu': ('Steamed bread gumminess', 'gumminess of northern-style Chinese steamed bread'),
  'Ch': ('Steamed bread chewiness', 'chewiness of northern-style Chinese steamed bread')},
  ['textural property traits of northern-style Chinese steamed bread', 'three QTLs for springiness (QSp-3B, QSp-4B, and QSp-5B)', 'seven QTLs for cohesiveness (QCo-6A, QCo-7B.1, QCo-7B.2, QCo-3A, QCo-1D, QCo-2B.1, and QCo-2B.2)',
   'four QTLs for resilience (QRe-2D, QRe-2A, QRe-7D, and QRe-1B)', 'two QTLs for gumminess (QGu-6B, and QGu-3B)', 'one QTL for chewiness (QCh-7D)'])
# --- EX_10_3390_AGRONOMY8050060 (Agronomy 8:60): canopy temperature at the mid (CTg1) and late (CTg2) grain-filling stage; the atlas already has these under Canopy temperature (CTa)
put('EX_10_3390_AGRONOMY8050060', {'CTg1': ('Canopy temperature', 'canopy temperature at the mid grain-filling stage (CTg1)'), 'CTg2': ('Canopy temperature', 'canopy temperature at the late grain-filling stage (CTg2)')},
  ['the mid grain-filling stage (CTg1 and CCIg1, respectively), and the late grain-filling stage (CTg2 and CCIg2, respectively)', 'canopy temperature and chlorophyll content index during anthesis (CTa and CCIa, respectively)'])
# --- EX_10_1007_S00122_020_03631_Y (Theor Appl Genet 133:2775): Table 6 groups the QFhb loci under "FHB resistance"
put('EX_10_1007_S00122_020_03631_Y', {'Fhb': ('Fusarium head blight', 'FHB resistance')}, ['FHB resistance QFhb.mcb-1B', 'FHB resistance QFhb.mbr-1B'])

# --- DX_WB_B18_0882 (Yang et al. 2014, Acta Agronomica Sinica): arabinoxylan in wheat grain; table footnote "TOT-AX: total arabinoxylans; WE-AX: water-extractable arabinoxylans" (names QTOT-AX..., QWE-AX..., QWEAX...)
put('DX_WB_B18_0882', {'TOT': ('Total grain arabinoxylan content', 'total arabinoxylans (TOT-AX) in grain'), 'WE': ('Water-extractable grain arabinoxylan content', 'water-extractable arabinoxylans (WE-AX) in grain'),
  'WEAX': ('Water-extractable grain arabinoxylan content', 'water-extractable arabinoxylans (WE-AX) in grain')},
  ['TOT-AX: total arabinoxylans; WE-AX: water-extractable arabinoxylans', 'Arabinoxylans (AX) are the hydrophilic nonstarch polysaccharides in wheat grain'])
# --- EX_10_1007_S10681_015_1576_Z (Yang et al. 2015, Euphytica): "QTL mapping of grain arabinoxylan contents"; abbreviation list TOT-AX / WU-AX / WE-AX (names QgTOT-AX..., QgWU-AX...)
new('Quality', 'Water-unextractable grain arabinoxylan content')
put('EX_10_1007_S10681_015_1576_Z', {'gTOT': ('Total grain arabinoxylan content', 'total arabinoxylans (TOT-AX) in grain'),
  'gWU': ('Water-unextractable grain arabinoxylan content', 'water-unextractable arabinoxylans (WU-AX) in grain')},
  ['TOT-AX Total arabinoxylans', 'WU-AX Water-unextractable arabinoxylans', 'WE-AX Water-extractable arabinoxylans', 'QTL mapping of grain arabinoxylan contents in common wheat'])
# --- EX_10_1007_S00122_014_2433_5 (Vazquez et al. 2014, TAG): Table of QTL "associated with disease response to Cephalosporium stripe" (QCsns.orz, QCsen.orz, QCstb.orz)
put('EX_10_1007_S00122_014_2433_5', {'Csns': ('Cephalosporium stripe', 'disease response to Cephalosporium stripe'), 'Csen': ('Cephalosporium stripe', 'disease response to Cephalosporium stripe'),
  'Cstb': ('Cephalosporium stripe', 'disease response to Cephalosporium stripe')},
  ['associated with disease response to Cephalosporium stripe', 'was visually scored as percent of prematurely ripening'])
# --- DX_WB_B32_1540 (McCartney et al. 2005, Genome 48:870): trait table "Lodging Ld ... Lodging severity, expressed on a scale of 1 (erect) to 9 (flat)"; "1000-grain weight Gwt ... Mass of a 1000-kernel sample (g)"
put('DX_WB_B32_1540', {'Gwt': ('Thousand grain weight', '1000-grain weight (Gwt)'), 'Ld': ('Lodging resistance', 'lodging severity (Ld), scale 1 erect to 9 flat')},
  ['Lodging Ld B98, G98, M98, G99, M99, B00, G00, M00 Lodging severity, expressed on a scale of 1 (erect) to 9 (flat)', '1000-grain weight Gwt G99, M99, G00, M00 Mass of a 1000-kernel sample (g)'])
# --- DX_WB_B1_0003 (Ali et al. 2026, Curr Issues Mol Biol 48:973): "germination counts (G), growth stages at forage harvest (GS), plant height at forage harvest in cm (FHt), fresh/dry forage weight in kg/ha (FWt), and (DWt)"
new('Agronomic', 'Plant height at forage harvest', 'Fresh forage weight', 'Dry forage weight'); new('Phenology', 'Zadoks growth stage at forage harvest', 'Germination count')
put('DX_WB_B1_0003', {'Fht': ('Plant height at forage harvest', 'plant height at forage harvest (FHt)'), 'Fwt': ('Fresh forage weight', 'fresh forage weight (FWt)'), 'Dwt': ('Dry forage weight', 'dry forage weight (DWt)'),
  'Gs': ('Zadoks growth stage at forage harvest', 'Zadoks growth stage at forage harvest (GS)'), 'G': ('Germination count', 'germination counts (G)')},
  ['germination counts (G)', 'growth stages at forage harvest (GS)', 'plant height at forage harvest in cm (FHt)', 'forage weight in kg/ha (FWt), and (DWt)', 'fresh forage weight (FWt), and dry forage weight (DWt)'])
# --- DX_WB_B23_1112 (Cui et al. 2014, BMC Genet 15:57): "yield per plant (YD)"; "yield difference between the value (YDDV) under HN and the value under LN"
new('Agronomic', 'Yield per plant difference between high and low nitrogen')
put('DX_WB_B23_1112', {'Yddv': ('Yield per plant difference between high and low nitrogen', 'yield difference between the value under high N and under low N (YDDV)')},
  ['yield difference between the value (YDDV) under HN and the value under LN', 'to measure the yield per plant (YD)'])
# --- DX_WB_B19_0922 (Arif et al. 2011, Euphytica 186:1): seed longevity; "one major QTL (QLng.ipk-2A) was identified" after the accelerated-ageing (AA) test of the seeds
put('DX_WB_B19_0922', {'Lng': ('Seed longevity', 'seed longevity (QLng)')},
  ['Genetic studies of seed longevity in hexaploid wheat', 'one major QTL (QLng.ipk-2A) was identified', 'three minor longevity QTL'])
# --- EX_10_1071_CP14236 (Li et al. 2015, Crop Pasture Sci): "number of spikes per m2 (NS)"
put('EX_10_1071_CP14236', {'NS': ('Spike number per unit area', 'number of spikes per m2 (NS)')}, ['number of spikes per m2 (NS)'])
# --- EX_10_3390_IJMS21072372 (Arif et al. 2020, IJMS 21:2372): Table 1 legend "Gr = germination %, ... Hd = heading time, Ph = plant height, Sl = spike length, Sw = spike weight, Sps = seeds per spike, ... Tkw = thousand kernel weight, ... D = drought, R = relative"
new('Agronomic', 'Plant height under drought'); new('Phenology', 'Relative heading time (drought to control)'); new('Spike', 'Relative spike weight (drought to control)')
new('Grain', 'Relative thousand grain weight (drought to control)', 'Grain number per spike under drought', 'Thousand grain weight under drought')
put('EX_10_3390_IJMS21072372', {
  'Gr': ('Germination percentage', 'germination % (Gr), control'), 'GrD': ('Germination percentage under drought', 'germination % under drought (GrD)'),
  'PhD': ('Plant height under drought', 'plant height under drought (PhD)'), 'RHd': ('Relative heading time (drought to control)', 'relative heading time (RHd)'),
  'RSw': ('Relative spike weight (drought to control)', 'relative spike weight (RSw)'), 'RTkw': ('Relative thousand grain weight (drought to control)', 'relative thousand kernel weight (RTkw)'),
  'SpsD': ('Grain number per spike under drought', 'seeds per spike under drought (SpsD)'), 'TkwD': ('Thousand grain weight under drought', 'thousand kernel weight under drought (TkwD)')},
  ['Gr = germination %', 'Hd = heading time, Ph = plant height, Sl = spike length, Sw = spike weight, Sps = seeds per spike', 'Tkw = thousand kernel weight', 'D = drought, R = relative',
   'spike length was dropped to 7.13 ± 1.11 (SlD_S1) from 8.25 ± 0.96 (Sl_S1)'])
