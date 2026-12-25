"""Reviewed trait wordings for the Other agronomic traits round (25 Dec 2026).
SYN : lower-case wording as the record/paper words it -> atlas class (an existing class, or a new class listed in NEWC)
NEWC: new class -> section. Every new class names ONE trait. Wordings not listed here never create a class
      (place names, treatments, seasons, cultivars, statistics, methods, sentence fragments and similar artefacts are refused)."""
import re
NEWC = {
 # Agronomic
 'Aerial dry matter': 'Agronomic', 'Bending moment at breaking': 'Agronomic', 'Bending strength': 'Agronomic', 'Crop ground cover': 'Agronomic',
 'Culm wall area': 'Agronomic', 'Culm wall thickness': 'Agronomic', 'Final canopy height': 'Agronomic', 'Flag leaf angle': 'Agronomic',
 'Flag leaf area': 'Agronomic', 'Flag leaf length': 'Agronomic', 'Flag leaf width-length ratio': 'Agronomic', 'Fresh weight': 'Agronomic',
 'Growth gain of fresh weight': 'Agronomic', 'Growth gain of leaf area': 'Agronomic', 'Growth gain of number of leaf': 'Agronomic', 'Growth gain of seedling height': 'Agronomic',
 'Growth rate of fresh weight': 'Agronomic', 'Growth rate of leaf area': 'Agronomic', 'Growth rate of number of leaf': 'Agronomic', 'Growth rate of seedling height': 'Agronomic',
 'Height of center of gravity': 'Agronomic', 'Internode 2 stem strength': 'Agronomic', 'Leaf area': 'Agronomic', 'Leaf area index': 'Agronomic', 'Leaf number': 'Agronomic',
 'Leaf pubescence': 'Agronomic', 'Length from flag leaf pulvinus to spike base': 'Agronomic', 'Lowest tiller height': 'Agronomic', 'Maximum tiller number per unit area': 'Agronomic',
 'Productive tiller number per unit area': 'Agronomic', 'Auricle pubescence': 'Agronomic', 'Relative root dry weight under low nitrogen': 'Agronomic',
 'Relative shoot dry weight under low nitrogen': 'Agronomic', 'Seedling fresh weight': 'Agronomic', 'Seedling height': 'Agronomic', 'Seedling habit': 'Agronomic',
 'Shoot fresh weight': 'Agronomic', 'Shoot height': 'Agronomic', 'Small vascular bundle number': 'Agronomic', 'Total vascular bundle number': 'Agronomic',
 'Stem weight at anthesis': 'Agronomic', 'Stem weight at maturity': 'Agronomic', 'Stemlet wet weight': 'Agronomic',
 'Stemlet wet weight to rootlet wet weight ratio': 'Agronomic', 'Aboveground weight per plant': 'Agronomic', 'Total leaf area': 'Agronomic',
 'Uppermost internode diameter': 'Agronomic', 'Yellow leaf number': 'Agronomic',
 # Spike / grain
 'Anther length': 'Spike', 'Length of spike neck': 'Spike', 'Number of earheads': 'Spike', 'Panicle filling rate': 'Spike', 'Seed set': 'Spike', 'Spike number': 'Spike',
 'Sterile florets per spike': 'Spike', 'Sterile florets per spikelet': 'Spike', 'Stigma length': 'Spike', 'Total stigma length': 'Spike',
 'Grain number per main spike': 'Grain', 'Grain number per metre': 'Grain', 'Kernel diameter ratio': 'Grain',
 # Phenology
 'Emergence rate': 'Phenology', 'Number of germinated seeds': 'Phenology', 'Seed maturation date': 'Phenology', 'Seed maturation time': 'Phenology',
 'Seedling vigour index': 'Phenology', 'Thermal time from heading to maturity': 'Phenology', 'Thermal time from sowing to heading': 'Phenology',
 'Stem elongation base temperature (Tmin)': 'Phenology', 'Stem elongation temperature response steepness (lrc)': 'Phenology',
 'Stem elongation rate at optimum temperature (rmax)': 'Phenology',
 # Root
 'Average root diameter': 'Root', 'Lateral root tip number': 'Root', 'Maximum root length': 'Root', 'Network width to depth ratio': 'Root', 'Root tip number': 'Root',
 'Root system depth': 'Root', 'Root system width': 'Root', 'Root angle': 'Root', 'Root diameter': 'Root', 'Root fresh weight': 'Root', 'Root length density': 'Root',
 'Root number': 'Root', 'Seminal root length': 'Root', 'Total root area': 'Root',
 # Physiology
 'Canopy temperature depression at reproductive stage': 'Physiology', 'Chlorophyll content index': 'Physiology', 'Linear electron flow': 'Physiology',
 'Normalized chlorophyll pigment ratio index': 'Physiology', 'Normalized water index': 'Physiology', 'Photosynthetically active radiation': 'Physiology',
 'Proline content': 'Physiology', 'Reduction in chlorophyll content': 'Physiology', 'Shoot water content': 'Physiology', 'Stomatal length': 'Physiology',
 'Stomatal pore proportion': 'Physiology', 'Leaf senescence rate': 'Physiology',
 # Abiotic / nutrients / efficiency
 'Drought tolerance': 'Abiotic', 'Hail damage': 'Abiotic', 'P stress susceptibility index': 'Abiotic', 'Salinity tolerance': 'Abiotic', 'Sodium content': 'Abiotic',
 'Stress tolerance index': 'Abiotic', 'Snow mold recovery': 'Abiotic',
 'Nitrogen nutrition index': 'Macronutrient', 'Relative shoot nitrogen accumulation under low nitrogen': 'Macronutrient', 'Grain phosphorus uptake': 'Macronutrient',
 'Root potassium content per plant': 'Macronutrient', 'Shoot potassium content per plant': 'Macronutrient', 'Shoot phosphorus uptake': 'Macronutrient',
 'Total phosphorus uptake': 'Macronutrient',
 'Phosphorus acquisition efficiency': 'Use efficiency', 'Phosphorus harvest index': 'Use efficiency',
 # Quality / yield
 'Acid detergent lignin': 'Quality', 'Anthocyanin accumulation': 'Pigmentation', 'Dormancy index': 'Quality', 'Dry gluten content': 'Quality',
 'Farinograph quality number': 'Quality', 'Flour particle diameter': 'Quality', 'Flour particle specific surface': 'Quality', 'Gluten protein content': 'Quality',
 'Metabolizable energy': 'Quality', 'Neutral detergent fiber': 'Quality', 'In vitro organic matter digestibility': 'Quality', 'Water binding capacity': 'Quality',
 'Water-soluble carbohydrate concentration at anthesis': 'Yield', 'Water-soluble carbohydrate concentration at maturity': 'Yield',
 'Water-soluble carbohydrate content per stem at anthesis': 'Yield', 'Water-soluble carbohydrate content per stem at maturity': 'Yield',
 'Apparent remobilization of stem water-soluble carbohydrates': 'Yield',
 'Sodium to potassium ratio': 'Abiotic', 'Thousand grain weight stress tolerance index under drought': 'Abiotic', 'Aboveground biomass': 'Agronomic', 'Biological yield': 'Yield', 'Straw yield': 'Yield', 'Dry biomass': 'Agronomic', 'Total biomass': 'Agronomic', 'Flag leaf stay-green duration': 'Agronomic',
 'Germination percentage after controlled deterioration': 'Phenology', 'Relative germination after accelerated ageing': 'Phenology',
 'Relative germination after controlled deterioration': 'Phenology', 'Seed germination at 10 °C': 'Phenology', 'Seed germination at 20 °C': 'Phenology',
}
_S = {  # wording -> class (existing or NEWC)
 'accelerated ageing': None,
 'average root diameter mm': 'Average root diameter',
 'brown rust resistance': 'Leaf rust', 'crown rot': 'Fusarium crown rot', 'fusarium damaged kernel': 'Fusarium head blight', 'fusarium damaged kernels': 'Fusarium head blight',
 'septoria tritici blotch resistance': 'Septoria tritici blotch', 'yellow rust infection': 'Stripe rust',
 'canopy temperature depression at reproductive stage': 'Canopy temperature depression at reproductive stage',
 'days to physiological maturity': 'Days to maturity', 'factor form density': 'Grain form-density factor', 'fertile spikelet numbers per spike': 'Fertile spikelet number',
 'fertile tillers number': 'Fertile tiller number', 'ferulic acid concentration': 'Ferulic acid content', 'first internode length counted from the top': 'First internode length',
 'flag leaf length lfl': 'Flag leaf length', 'flag leaf width lfw': 'Flag leaf width', 'fresh wight': 'Fresh weight', 'germination ratio': 'Germination percentage',
 'grain p percentage': 'Grain phosphorus (P)', 'grain p uptake': 'Grain phosphorus uptake', 'grain color kc': 'Grain colour', 'grain filled duration': 'Grain filling period',
 'grain number per ear': 'Grain number per spike', 'grain projection area': 'Grain area', 'grain weight per ear': 'Grain weight per spike', 'grains protein contents': 'Grain protein content',
 'growth gain for number of leaf': 'Growth gain of number of leaf', 'growth rate for number of leaf': 'Growth rate of number of leaf',
 'kernel moisture content': 'Moisture content', 'kernel per spike': 'Grain number per spike', 'kernel yield': 'Grain yield', 'leaf rolling index': 'Leaf rolling', 'leaves rolling': 'Leaf rolling',
 'rolled leaf': 'Leaf rolling', 'leaf senescence score': 'Leaf senescence', 'length of the second basal internode': 'Basal internode 2 length',
 'lowest tillers height': 'Lowest tiller height', 'mean of awning along the spike': 'Awning', 'normalized difference vegetative index': 'Normalized difference vegetation index',
 'number of basal sterile spikelet': 'Basal sterile spikelet number', 'number of effective tillers per plant': 'Productive tiller number', 'number of valid tillers': 'Productive tiller number',
 'productive tillering': 'Productive tiller number', 'number of kernels': 'Grain number (unit not stated)', 'number of kernels per meter': 'Grain number per metre',
 'number of leaf': 'Leaf number', 'number of root tips': 'Root tip number', 'total root tip number': 'Root tip number', 'number of total vascular bundles': 'Total vascular bundle number',
 'small vascular bundles': 'Small vascular bundle number', 'p acquisition efficiency': 'Phosphorus acquisition efficiency', 'p harvest index': 'Phosphorus harvest index',
 'p use efficiency': 'Phosphorus use efficiency', 'panicle compactness': 'Spike compactness', 'photosynthetic active radiation': 'Photosynthetically active radiation',
 'plant heihgt': 'Plant height', 'red grain color': 'Red grain colour', 'root k content per plant': 'Root potassium content per plant', 'shoot k content per plant': 'Shoot potassium content per plant',
 'shoot p percentage': 'Shoot phosphorus content', 'shoot p uptake': 'Shoot phosphorus uptake', 'total p uptake': 'Total phosphorus uptake', 'total phosphorus uptake': 'Total phosphorus uptake',
 'root system depth': 'Root system depth', 'seeds per head': 'Grain number per spike', 'seedling vigor index': 'Seedling vigour index', 'seed set': 'Seed set',
 'shoot dry weight per plant': 'Shoot dry weight', 'single head grain weight': 'Grain weight per spike', 'single spike weight': 'Spike weight', 'spike lengths': 'Spike length',
 'spike number per square meter': 'Spike number per unit area', 'spikes per unit area': 'Spike number per unit area', 'thousand kernels weight': 'Thousand grain weight',
 'tiller per plant': 'Tiller number', 'total aboveground weight per plant': 'Aboveground weight per plant', 'total dry weight per plant': 'Total dry weight', 'total dry weights': 'Total dry weight',
 'total spikelet number including sterile spikelet': 'Spikelet number per spike', 'visual anther extrusion': 'Anther extrusion', 'vitro organic matter digestibility': 'In vitro organic matter digestibility',
 'water soluble carbohydrates': 'Water-soluble carbohydrates', 'yellow-green leaf colour mutant': 'Leaf colour', 'ferulic acid content': 'Ferulic acid content',
 'seed germination rate / seed longevity': 'Seed longevity', 'seed longevity / germination rate': 'Seed longevity',
 'temperature response of stem elongation: t[min]': 'Stem elongation base temperature (Tmin)', 'temperature response of stem elongation: lrc': 'Stem elongation temperature response steepness (lrc)',
 'temperature response of stem elongation: r[max]': 'Stem elongation rate at optimum temperature (rmax)',
 't[min]': 'Stem elongation base temperature (Tmin)', 'lrc': 'Stem elongation temperature response steepness (lrc)', 'r[max]': 'Stem elongation rate at optimum temperature (rmax)',
}
SYN = {k: v for k, v in _S.items() if v}
for n in NEWC: SYN.setdefault(n.lower(), n)
def key(w):
    w = re.sub(r'\s+', ' ', (w or '').replace('\xa0', ' ').replace('–', '-').replace('—', '-')).strip(' .,;:').lower()
    return w
def lookup(w):
    return SYN.get(key(w)) or ratio_class(w or '')
# paper-defined codes, source by source (read in the paper's own abbreviation table)
CODES = {
 'EX_10_1016_J_STRESS_2026_101312': {'RSDW': ('Relative shoot dry weight under low nitrogen', 'relative shoot dry weight (low N index)'),
                                      'RRDW': ('Relative root dry weight under low nitrogen', 'relative root dry weight (low N index)'),
                                      'RSNC': ('Relative shoot nitrogen accumulation under low nitrogen', 'relative shoot N accumulation (low N index)'),
                                      'RSNA': ('Relative shoot nitrogen accumulation under low nitrogen', 'relative shoot N accumulation (low N index)')},
 'EX_10_3390_PLANTS10030539': {'WSCa': ('Water-soluble carbohydrate concentration at anthesis', 'water-soluble carbohydrates at anthesis'),
                               'WSCm': ('Water-soluble carbohydrate concentration at maturity', 'water-soluble carbohydrates at maturity'),
                               'WSCCa': ('Water-soluble carbohydrate content per stem at anthesis', 'total WSC content at anthesis'),
                               'WSCCm': ('Water-soluble carbohydrate content per stem at maturity', 'total WSC content at maturity'),
                               'RemWSC': ('Apparent remobilization of stem water-soluble carbohydrates', 'apparent remobilization of stem WSCs'),
                               'ARWSC': ('Apparent remobilization of stem water-soluble carbohydrates', 'apparent remobilization of stem WSCs')},
 'EX_10_3390_PLANTS10020211': {'SPWg': ('Spike weight', 'spike weight')},
 'EX_10_7717_PEERJ_16984': {'GW': ('Grain width', 'grain width')},
 'EX_10_1007_S00122_026_05437_W': {'GW': ('Grain width', 'grain width')},
 'EX_10_3389_FPLS_2019_00919': {'GW': ('Grain width', 'grain width (mm)')},
 'EX_10_1007_S00122_019_03511_0': {'GW': ('Grain width', 'grain width')},
}

# locus names that carry the trait code (regex on the record name -> class, label)
NAME_RULES = {
 'EX_10_1007_S00122_020_03631_Y': [
    (r'^VRI_', 'Fusarium head blight', 'FHB visual rating index'), (r'^INC_', 'Fusarium head blight', 'FHB incidence'),
    (r'^SEV_', 'Fusarium head blight', 'FHB severity'), (r'^DON_', 'Fusarium head blight', 'DON content')],
}
# stress-to-control ratio columns of one paper: the trait is the measured trait, as a ratio to the control
RATIO = re.compile(r'^(Salinity|Waterlogging|Drought|Heat)_(?:Mean_)?(Yield|TKW|GFD|GFR|NaK)_to_Control$')
RATIO_TRAIT = {'Yield': 'Grain yield', 'TKW': 'Thousand grain weight', 'GFD': 'Grain filling period', 'GFR': 'Grain filling rate', 'NaK': 'Sodium to potassium ratio'}
def ratio_class(cell):
    m = RATIO.match(cell.strip())
    return RATIO_TRAIT[m.group(2)] if m else None

_c = lambda cl, lab: (cl, lab)
CODES['EX_10_1007_S42976_021_00240_3'] = {
 'GNA': _c('Germination percentage', 'standard germination'), 'IG': _c('Germination percentage', 'standard germination'),
 'AA': _c('Germination percentage after accelerated aging', 'germination after accelerated ageing'),
 'CD': _c('Germination percentage after controlled deterioration', 'germination after controlled deterioration'),
 'RAA': _c('Relative germination after accelerated ageing', 'relative germination after accelerated ageing'),
 'RCD': _c('Relative germination after controlled deterioration', 'relative germination after controlled deterioration'),
 'D10': _c('Seed germination at 10 °C', 'seed germination at 10 °C'), 'D20': _c('Seed germination at 20 °C', 'seed germination at 20 °C')}
CODES['EX_10_1111_PCE_70510'] = {
 'Anthesis': _c('Days to anthesis', 'days to anthesis'), 'CCM200': _c('Chlorophyll content index', 'CCM200 chlorophyll content'),
 'GWperPlant': _c('Grain weight per plant', 'grain weight per plant'), 'MSSdwt': _c('Grain weight per spike', 'main spike grain weight'),
 'MeanTSdwt': _c('Grain weight per spike', 'mean sub-tiller grain weight'), 'Leafarea': _c('Flag leaf area', 'flag leaf area'),
 'Leafwidth': _c('Flag leaf width', 'flag leaf width'), 'Leaflength': _c('Flag leaf length', 'flag leaf length'), 'LEF': _c('Linear electron flow', 'linear electron flow'),
 'PH': _c('Plant height', 'plant height'), 'TotalSdSetting': _c('Seed set', 'seed-setting rate per plant'), 'MSSdSetting': _c('Seed set', 'main spike seed-setting rate'),
 'MeanTSdSetting': _c('Seed set', 'mean sub-tiller seed-setting rate'), 'MeanSdNo': _c('Grain number per spike', 'mean grain number per spike'),
 'MSSdNo': _c('Grain number per spike', 'main spike grain number'), 'TGW': _c('Thousand grain weight', 'thousand grain weight'), 'TTGW': _c('Thousand grain weight', 'thousand grain weight'),
 'MSTGW': _c('Thousand grain weight', 'thousand grain weight'), 'TotalTGW': _c('Thousand grain weight', 'thousand grain weight')}
CODES['EX_10_1371_JOURNAL_PONE_0208217'] = {
 'FLSG': _c('Flag leaf stay-green duration', 'flag leaf stay green duration'), 'GSQM': _c('Grain number per unit area', 'grains per square meter'),
 'HD': _c('Days to heading', 'heading date'), 'HT': _c('Plant height', 'plant height'), 'MAT': _c('Days to maturity', 'physiological maturity date'),
 'NDVI': _c('Normalized difference vegetation index', 'NDVI'), 'PROT': _c('Grain protein content', 'whole-grain protein content'),
 'SPH': _c('Grain number per spike', 'seeds per head'), 'SSQM': _c('Spike number per unit area', 'spikes per square meter'),
 'STARCH': _c('Starch content', 'whole-grain starch content'), 'TKW': _c('Thousand grain weight', 'thousand kernel weight'), 'TWT': _c('Test weight', 'test weight'),
 'YLD': _c('Grain yield', 'grain yield'), 'GW': _c('Single grain weight', 'grain weight')}
