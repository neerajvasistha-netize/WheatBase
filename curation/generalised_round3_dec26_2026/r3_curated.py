"""Reviewed per-paper abbreviations for the 26 Dec 2026 generalised-trait round 3. Each entry is a code that the paper itself defines (abbreviation list, or the first mention in the text),
mapped to ONE atlas class; the wording in the paper is kept as the record's trait label. Codes are per paper (source id), never global, because the same abbreviation means different traits in
different papers (SDW, KW, AC, ...). NEWC: new one-trait classes -> section, only where no atlas class fits.
CODES[source][code] = (atlas class, paper wording). Checked against the paper text on 26 Dec 2026 (definition quoted in the comment)."""
CODES = {}
def put(src, mapping): CODES.setdefault(src, {}).update(mapping)

# DX_WB_B28_1352: "Flour yield (FlYd) was calculated as the percentage of total flour weight"; figure legend "FlYd: flour yield"
put('DX_WB_B28_1352', {'FlYd': ('Flour yield', 'flour yield')})
# SX_028: "presence/absence of awns (Awns)"; "Flowering time (FT), grain yield (GY)"; FT/GY wordings carry the site and year (FRA, GER, GBR, DEU; 2010, 2011) or "across sites"
sx028 = {'Awns': ('Awning', 'presence/absence of awns')}
for site in ('FRA', 'GER', 'GBR', 'DEU', 'across sites'):
    for yr in ('', ' 2010', ' 2011', ' 2012'):
        if site == 'across sites' and yr: continue
        sx028['FT ' + site + yr] = ('Days to flowering', 'flowering time (' + site + yr + ')')
        sx028['GY ' + site + yr] = ('Grain yield', 'grain yield (' + site + yr + ')')
put('SX_028', sx028)
# EX_10_1038_S41598_021_87182_2: "grain weight per plant (GWP)", "P concentration in whole plant (PCON)"; TBM (total biomass) is left out on purpose (no atlas class states total biomass)
put('EX_10_1038_S41598_021_87182_2', {'GWP': ('Grain weight per plant', 'grain weight per plant'),
                                        'PCON': ('Whole-plant phosphorus concentration', 'P concentration in whole plant')})
# DX_WB_B1_0007: "grain weight per ear (GWE), and grain number per ear (GNE)"; GNE2017 etc. are the trait in that year
put('DX_WB_B1_0007', {'GNE2017': ('Grain number per spike', 'grain number per ear (2017)'), 'GNE2018': ('Grain number per spike', 'grain number per ear (2018)'),
                      'GWE2017': ('Grain weight per spike', 'grain weight per ear (2017)'), 'GWE2018': ('Grain weight per spike', 'grain weight per ear (2018)')})
# EX_10_1038_S41598_026_54504_1: "spikelets per spike (SPKLT)"; "sodium (Na+) and potassium (K+) concentrations were measured" on flag leaves ("Three flag leaves from each individual"); Na+/K+ is their ratio
put('EX_10_1038_S41598_026_54504_1', {'SPKLT': ('Spikelet number per spike', 'spikelets per spike'),
                                      'Na+': ('Flag leaf sodium (Na+) concentration', 'flag leaf sodium (Na+) concentration'),
                                      'K+': ('Flag leaf potassium (K+) concentration', 'flag leaf potassium (K+) concentration'),
                                      'Na+/K+': ('Sodium to potassium ratio', 'Na+/K+ ratio')})
# EX_10_1002_TPG2_20252: abbreviation list "FLR, flag leaf length/width ratio; FLW, flag leaf width"
put('EX_10_1002_TPG2_20252', {'FLR': ('Flag leaf length-width ratio', 'flag leaf length/width ratio'), 'FLW': ('Flag leaf width', 'flag leaf width')})
# EX_10_3389_FPLS_2019_00919: "plant waxiness (WX)", FLW as above (flag leaf width)
put('EX_10_3389_FPLS_2019_00919', {'WX': ('Glaucousness and cuticular wax', 'plant waxiness'), 'FLW': ('Flag leaf width', 'flag leaf width')})
# EX_10_3390_PLANTS11243520: "leaf length (LLE)" 12 DAT; "convex hull area (CHA)"; "Root to Shoot Ratio R:S = RDW:SDW"
put('EX_10_3390_PLANTS11243520', {'LLE': ('Seedling leaf length', 'leaf length'), 'CHA': ('Root convex hull area', 'convex hull area'),
                                  'R:S': ('Root to shoot dry weight ratio', 'root to shoot ratio (RDW:SDW)')})
# EX_10_1007_S00122_026_05423_2: Septoria tritici blotch in synthetic hexaploid wheat; "necrosis (AUDPC_N)"
put('EX_10_1007_S00122_026_05423_2', {'AUDPC_N': ('Septoria tritici blotch', 'necrosis (AUDPC_N)')})
# SX_019: abbreviation list "PV, peak viscosity; TV, trough viscosity; BD, breakdown; FV, final viscosity; SB, setback; PT, peak time; T, pasting temperature"
put('SX_019', {'PV': ('Peak viscosity', 'peak viscosity'), 'TV': ('Trough viscosity', 'trough viscosity'), 'BD': ('Breakdown viscosity', 'breakdown'),
               'FV': ('Final viscosity', 'final viscosity'), 'SB': ('Setback viscosity', 'setback'), 'PT': ('Pasting peak time', 'peak time'),
               'T': ('Pasting temperature', 'pasting temperature')})
# SX_030: "total length of seminal roots (SRL)"
put('SX_030', {'SRL': ('Seminal root length', 'total length of seminal roots')})
# DX_WB_B2_0067: "the winter survival rate (WSR)"
put('DX_WB_B2_0067', {'Winter survival rate': ('Winter survival rate', 'winter survival rate'), 'Winter survival': ('Winter survival rate', 'winter survival rate')})
# DX_WB_B4_0199: "fertile spikelet number per spike (fSNS)"
put('DX_WB_B4_0199', {'fSNS': ('Fertile spikelet number', 'fertile spikelet number per spike')})
# DX_WB_B4_0187: "kernel length / kernel width (KL/W)"
put('DX_WB_B4_0187', {'KL/W': ('Grain length-width ratio', 'kernel length/width ratio')})
# EX_10_1186_S12870_025_06171_Z: the wording is the trait itself
put('EX_10_1186_S12870_025_06171_Z', {'Gluten index': ('Gluten index', 'gluten index')})
# DX_WB_B20_0959: Table S4 trait column "Lithium" (grain Li concentration MTAs; abbreviation list "Li Lithium")
put('DX_WB_B20_0959', {'Lithium': ('Grain lithium (Li)', 'lithium')})
# EX_10_3389_FPLS_2022_1082513: abstract "GFeC, GZnC, and 1000-grain weight"; FE_* / ZN_* columns are grain Fe / Zn concentration under LS (late sown), IR (irrigated), RI (rainfed) in 2020, 2021 or as BLUP/CBLUP
fe = {}
for t in ('LS_20', 'LS_21', 'LS_BLUP', 'IR_20', 'IR_21', 'IR_BLUP', 'RI_20', 'RI_21', 'RI_BLUP', 'CBLUP'):
    fe['FE_' + t] = ('Grain iron (Fe)', 'grain iron concentration (' + t + ')'); fe['ZN_' + t] = ('Grain zinc (Zn)', 'grain zinc concentration (' + t + ')')
put('EX_10_3389_FPLS_2022_1082513', fe)
# DX_WB_B19_0910: "yield per square meter (YM2, g)"
put('DX_WB_B19_0910', {'yield per square meter': ('Grain yield', 'yield per square meter')})
# SX_027: "glume pubescence (Glu_Pub)"
put('SX_027', {'Glu_Pub': ('Glume hairiness', 'glume pubescence')})

NAME_RULES = {
 # EX_10_3390_AGRONOMY15040790: QTL names q.<RVA parameter>.<chr>; "peak viscosity (PV), trough viscosity (TV), breakdown (BD), final viscosity (FV), setback (SB), peak time (PeT), and pasting temperature (PT)"
 'EX_10_3390_AGRONOMY15040790': [(r'^q\.PV\.', 'Peak viscosity', 'peak viscosity (PV)'), (r'^q\.TV\.', 'Trough viscosity', 'trough viscosity (TV)'), (r'^q\.BD\.', 'Breakdown viscosity', 'breakdown (BD)'),
                                  (r'^q\.FV\.', 'Final viscosity', 'final viscosity (FV)'), (r'^q\.SB\.', 'Setback viscosity', 'setback (SB)'), (r'^q\.PeT\.', 'Pasting peak time', 'peak time (PeT)'),
                                  (r'^q\.PT\.', 'Pasting temperature', 'pasting temperature (PT)')],
 # EX_10_3390_GENES14101902: names <SNP group>_<trait code>; legend "CL: coleoptile length; SL: seedling length; SDW: seedling dry weight; SVI.II: seedling vigour index-II; RV: root volume"
 'EX_10_3390_GENES14101902': [(r'_SDW$', 'Seedling dry weight', 'seedling dry weight (SDW)'), (r'_CL$', 'Coleoptile length', 'coleoptile length (CL)'), (r'_SL$', 'Seedling length', 'seedling length (SL)'),
                              (r'_RV$', 'Root volume', 'root volume (RV)'), (r'_SVI-II$', 'Seedling vigour index II', 'seedling vigour index-II (SVI.II)')],
 # SX_046: only WAB is defined in the paper ("water absorption (WAB)"); the other mixograph codes (MLV, MTI, ...) are not spelled out, so they are left alone
 'SX_046': [(r'^Qwab\.', 'Dough water absorption', 'water absorption (WAB)')],
}
NEWC = {'Seedling length': 'Agronomic', 'Seedling vigour index II': 'Agronomic', 'Whole-plant phosphorus concentration': 'Macronutrient', 'Flag leaf length-width ratio': 'Agronomic', 'Seedling leaf length': 'Agronomic',
        'Root convex hull area': 'Root', 'Winter survival rate': 'Abiotic'}

# Papers whose supplementary workbook has one sheet per trait ("List of significant MTAs associated with <trait>"); the sheet titles below were read in the original workbook on the owner's Mac
# (the earlier text extraction had cut every sheet title at 60 characters). A record whose marker is a cell of such a sheet takes that sheet's trait; a marker in several sheets gets one record per trait.
SHEET_TRAITS = {
 'EX_10_1007_S10142_026_01925_W': {   # Rathore et al. 2026, Funct Integr Genomics, Tables S6-S17
   'Table S6': ('Cold and frost stress', 'cold stress tolerance'), 'Table S7': ('Electrolyte leakage', 'electrolyte leakage'),
   'Table S8': ('Days to flowering', 'days to flowering'), 'Table S9': ('Days to maturity', 'days to maturity'), 'Table S10': ('Flag leaf area', 'flag leaf area'),
   'Table S11': ('Plant height', 'plant height'), 'Table S12': ('Peduncle length', 'peduncle length'), 'Table S13': ('Spike length', 'spike length'),
   'Table S14': ('Spikelet number per spike', 'number of spikelets per spike'), 'Table S15': ('Grain number per spike', 'grain per spike'),
   'Table S16': ('Thousand grain weight', 'thousand grain weight'), 'Table S17': ('Grain yield', 'yield per plant')},
}
NEWC['Electrolyte leakage'] = 'Abiotic'
