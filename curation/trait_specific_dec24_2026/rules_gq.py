"""Per-source trait rules for the 'Grain quality' records (24 Dec 2026, online pass).
Each rule is checked against the paper's own text (abbreviation lists, table captions, abstract) before it is written here.
Format as in rules.py: 'default' = single-trait paper; 'name' = [(regex on the record name, class, label)]; 'codes' = QTL-name codes."""
RULES_GQ = {}
def R(sid, **kw): RULES_GQ[sid] = kw

# ---- single-trait papers ----
R('EX_10_1023_A_1014864230933', default=('Grain protein content', 'Grain protein content'))            # Detection of grain protein content QTLs across environments in tetraploid wheats
R('EX_285_A_BLANCO_2002_D_TXT', default=('Grain protein content', 'Grain protein content (QPro)'))
R('EX_1604_CONDITIONAL_QTL_MAPPING_OF_PROTEIN_CONTENT', default=('Grain protein content', 'Grain protein content (conditional QTL)'))
R('EX_0969_DETECTION_OF_LOCI_CONTROLLING_SEED_DORMA', default=('Seed dormancy', 'Seed dormancy'))
R('EX_KATO_ET_AL_2001_10_1007_S001220000494', default=('Seed dormancy', 'Seed dormancy'))
R('EX_10_1007_S10681_006_9231_3', name=[(r'(?i)^QPhs', 'Pre-harvest sprouting', 'Pre-harvest sprouting tolerance')])
R('EX_10_1111_PBR_12985', default=('Days to heading', 'Heading date'))
R('EX_10_3390_GENES15091150', default=('Days to heading', 'Heading date under phosphorus stress'))
R('EX_10_3389_FPLS_2017_01913', default=('Culm cellulose content', 'Culm cellulose content'))
R('EX_10_1186_S12870_024_05367_Z', default=('Grain superoxide dismutase activity', 'Grain superoxide dismutase (SOD) activity'))
R('EX_10_3389_FPLS_2019_00523', default=('Grain peroxidase activity', 'Grain peroxidase (POD) activity'))
R('EX_10_1007_S10535_016_0691_6', default=('Embryo lethality in wheat\u2013rye hybrids', 'Embryo lethality in wheat\u2013rye hybrids'))
# aluminium resistance / tolerance papers
R('EX_10_1007_S00122_008_0751_1', default=('Aluminium toxicity', 'Aluminium resistance'))
R('EX_10_1007_S10681_012_0807_9', default=('Aluminium toxicity', 'Aluminium tolerance'))
R('EX_10_1007_S11104_006_0008_1', default=('Aluminium toxicity', 'Aluminium resistance'))
R('EX_10_1007_S00122_005_0101_5', default=('Aluminium toxicity', 'Aluminium tolerance'))
# ---- trait code in the QTL name, code defined in the paper ----
R('EX_10_4238_2015_JULY_31_19', codes={'GPC': ('Grain protein content', 'Grain protein content (GPC, conditional QTL)'), 'LPC': ('Flag leaf protein content', 'Flag leaf protein content (LPC, conditional QTL)')})
R('EX_10_1007_S10681_014_1248_4', codes={
    'RNT': ('Axial root number', 'Number of axial roots (RN) under P deficiency, conditional QTL'),
    'SDWT': ('Seedling dry weight', 'Seedling dry weight (SDW) under P deficiency, conditional QTL'),
    'SLDWT': ('Stem and leaf dry weight', 'Stem-and-leaf dry weight (SLDW) under P deficiency, conditional QTL'),
    'SPCT': ('Shoot phosphorus content', 'Shoot phosphorus content (SPC) under P deficiency, conditional QTL'),
    'SLPCT': ('Stem and leaf phosphorus content', 'Stem-and-leaf phosphorus content (SLPC) under P deficiency, conditional QTL')})
R('EX_10_1007_S11738_011_0818_5', mode='name', name=[
    (r'(?i)^Q?TN-', 'Tiller number', 'Tiller number (TN)'),
    (r'(?i)^QS?SRN-', 'Secondary root number', 'Secondary root number (SRN)'),
    (r'(?i)^QSDW-', 'Shoot dry weight', 'Shoot dry weight (SDW)'),
    (r'(?i)^QRDW-', 'Root dry weight', 'Root dry weight (RDW)'),
    (r'(?i)^QMDA-', 'Leaf malondialdehyde content', 'Leaf malondialdehyde (MDA) content'),
    (r'(?i)^QRMDA-', 'Cd tolerance index of malondialdehyde content', 'Relative MDA (RMDA), Cd tolerance index'),
    (r'(?i)^QRSH-', 'Cd tolerance index of shoot height', 'Relative shoot height (RSH), Cd tolerance index'),
    (r'(?i)^QRSRN-', 'Cd tolerance index of secondary root number', 'Relative secondary root number (RSRN), Cd tolerance index'),
    (r'(?i)^QRCAT-', 'Cd tolerance index of catalase activity', 'Relative catalase (CAT) activity (RCAT), Cd tolerance index'),
    (r'(?i)^QRCA-', 'Root cadmium accumulation amount', 'Root Cd accumulation amount (RCA)'),
    (r'^qN$', 'Non-photochemical quenching coefficient (qN)', 'Non-photochemical quenching coefficient (qN)')])
R('EX_10_3390_GENES10080607', codes={
    'SDW': ('Shoot dry weight', 'Shoot dry weight (SDW)'), 'TCaCE': ('Total calcium concentration', 'Concentration of total Ca (TCaCE)'),
    'SMgUE': ('Shoot magnesium use efficiency', 'Shoot Mg-use efficiency (SMgUE)'), 'SKUE': ('Shoot potassium use efficiency', 'Shoot K-use efficiency (SKUE)')})
R('EX_10_1186_S12864_021_07425_4', codes={'RV': ('Root volume', 'Root volume (RV)'), 'RRS': ('Root to shoot dry weight ratio', 'Ratio of root to shoot dry weight (RRS)')})
R('EX_10_1007_S11032_014_0147_7', codes={'Gzncpk': ('Grain zinc (Zn)', 'Grain zinc concentration (GZnC)'), 'Tkwpk': ('Thousand grain weight', 'Thousand kernel weight (TKW)')})
R('EX_10_3389_FPLS_2017_01800', codes={'GZn': ('Grain zinc (Zn)', 'Grain Zn concentration (GZn)'), 'GFe': ('Grain iron (Fe)', 'Grain Fe concentration (GFe)')})
R('EX_10_3389_FNUT_2023_1105207', codes={'GZn': ('Grain zinc (Zn)', 'Grain zinc concentration (GZn)'), 'GZnC': ('Grain zinc (Zn)', 'Grain zinc concentration (GZnC)'), 'GFeC': ('Grain iron (Fe)', 'Grain iron concentration (GFeC)')})
R('EX_10_1016_J_JIA_2026_0_TXT', codes={'GCu': ('Grain copper (Cu)', 'Grain copper concentration (GCu)'), 'GrCuConc': ('Grain copper (Cu)', 'Grain copper concentration')})
R('EX_10_3389_FPLS_2026_1892742', codes={'Se': ('Shoot selenium content', 'Selenium (Se) content in seedling shoots'), 'Zn': ('Shoot zinc content', 'Zinc (Zn) content in seedling shoots')})
R('EX_10_3389_FPLS_2022_1072904', name=[(r'^qTGW', 'Thousand grain weight', 'Thousand-grain weight (TGW)')])
R('EX_10_3389_FPLS_2026_1755182', name=[(r'^QWAR', 'Water absorption rate', 'Water absorption rate (WAR)')])
R('EX_10_1007_S00122_025_04852_9', name=[(r'^qDt', 'Dough tractility', 'Dough tractility (DT)')])
R('EX_10_1270_JSBBS_63_423', name=[(r'^AS$', 'Grain area', 'Grain area size (AS)'), (r'^PL$', 'Grain perimeter', 'Perimeter length (PL)'),
    (r'^GL$', 'Grain length', 'Grain length (GL)'), (r'^HGW$', 'Hundred grain weight', 'Hundred grain weight (HGW)')])
R('EX_10_3389_FPLS_2019_00523', default=('Grain peroxidase activity', 'Grain peroxidase (POD) activity'))

# ---- batch 2: table-section papers and further code papers (24 Dec 2026) ----
R('EX_10_1007_S10681_013_0885_3', idrange=[
    ('EXB084381', 'EXB084389', 'Flour yield', 'Flour yield (FY)'),
    ('EXB084390', 'EXB084396', 'Dough water absorption', 'Water absorption (WA)')])
R('EX_10_3389_FPLS_2019_00054', markermap={
    **{m: ('Grain iron (Fe)', 'Grain iron (Fe) concentration') for m in ('AT68157', 'AT76904', 'AT45556', 'AT2276', 'AT88633')},
    **{m: ('Grain zinc (Zn)', 'Grain zinc (Zn) concentration') for m in ('AT2707', 'AT65894', 'AT77346', 'AT92754')},
    **{m: ('Grain copper (Cu)', 'Grain copper (Cu) concentration') for m in ('AT75576', 'AT62347', 'AT37896')},
    **{m: ('Grain manganese (Mn)', 'Grain manganese (Mn) concentration') for m in ('AT105092', 'AT102954', 'AT33443', 'AT359', 'AT78733', 'AT4038', 'AT102015')}})
R('EX_10_3390_IJMS272310696', codes={'Cd_Nsk': ('Grain cadmium (Cd)', 'Grain cadmium (Cd) concentration, Novosibirsk'),
                                      'Cd_Bez': ('Grain cadmium (Cd)', 'Grain cadmium (Cd) concentration, Bezenchuk')})
R('EX_10_3390_IJMS22094348', codes={'Zadoks’ Score (maturity)': ('Maturity score (Zadoks)', 'Zadoks’ score (maturity)'),
                                    "Zadoks' Score (maturity)": ('Maturity score (Zadoks)', 'Zadoks’ score (maturity)')})
R('EX_10_1017_S1479262120000192', markermap={
    'SM': ('Shoot biomass', 'Shoot biomass (SM)'), 'RM': ('Root biomass', 'Total root biomass (RM)'),
    'SRW': ('Shallow root weight', 'Shallow root weight (SRW)'), 'DTA': ('Days to anthesis', 'Days to anthesis (DTA)'),
    'GY': ('Grain yield', 'Grain yield (GY)'), 'RL': ('Root length', 'Root length (RL)'),
    'FLW': ('Flag leaf width', 'Flag leaf width (FLW)'), 'FT': ('Fertile tiller number', 'Fertile tillers (FT)')})

# ---- batch 3 ----
R('AB_Pu2026', default=('Grain anthocyanin content', 'Anthocyanin content (ANs)'))
R('GM_Gaurav2026', notemulti=[(r'Trait: Grain zinc concentration, Grain protein content', [('Grain zinc (Zn)', 'Grain zinc concentration (GZnC)'), ('Grain protein content', 'Grain protein content (GPC)')]),
    (r'Trait: Grain iron concentration, Grain protein content', [('Grain iron (Fe)', 'Grain iron concentration (GFeC)'), ('Grain protein content', 'Grain protein content (GPC)')])])
R('EX_10_1007_S00122_015_2467_3', default=('Restorer of fertility', 'Fertility restoration of male-sterile cytoplasm (Rfv1, Rfm1, Rfn1)'))
R('EX_10_1007_S00122_019_03419_9', default=('Wheat blossom midge', 'Orange wheat blossom midge resistance'))
R('EX_10_1007_S00438_025_02306_X', default=('Harvest index', 'Harvest index (HI)'))
R('EX_10_2135_CROPSCI2014_02_0162', note=[(r'::Table 2\.', 'Powdery mildew', 'Adult-plant resistance to powdery mildew'),
                                           (r'::Table 1\.', 'Leaf rust', 'Adult-plant resistance to leaf rust')])
_tgw = ('Thousand grain weight', 'Thousand grain weight (TGW)'); _hlm = ('Test weight', 'Hectolitre mass (HLM)'); _scr = ('Grain screenings', 'Percentage of shrivelled grains (screenings, SCR)')
R('EX_10_1002_JSF2_192', markermap={**{m: _tgw for m in ('wsnp_Ku_c18227_27490539', 'wsnp_Ex_rep_c101757_87064771', 'wsnp_JD_rep_c51547_35074931', 'wsnp_BM137835D_Ta_2_1',
        'wsnp_Ku_c30494_40319867', 'wsnp_CAP12_c15_9559', 'wsnp_Ku_c24414_34372822', 'wsnp_Ex_c24474_33721784', 'wsnp_Ra_c13_24911')},
    **{m: _hlm for m in ('wsnp_Ku_c29429_39332178', 'wsnp_Ex_c18433_27269748', 'wsnp_Ex_rep_c107564_91144523', 'wsnp_Ex_rep_c68915_67808523')},
    **{m: _scr for m in ('wsnp_Ex_rep_c108004_91402649', 'wsnp_Ex_c9594_15882022', 'wsnp_CAP7_c1723_854530', 'wsnp_Ku_rep_c104451_90920763',
        'wsnp_RFL_Contig2659_2346243', 'wsnp_Ex_c2820_5214711', 'wsnp_RFL_Contig4151_4728831')}})
_la = ('Lactic acid solvent retention capacity', 'Lactic acid SRC'); _wa = ('Water solvent retention capacity', 'Water SRC')
_sc = ('Sodium carbonate solvent retention capacity', 'Sodium carbonate SRC'); _su = ('Sucrose solvent retention capacity', 'Sucrose SRC')
_fy = ('Flour yield', 'Flour yield'); _fp = ('Flour protein content', 'Flour protein'); _se = ('Softness equivalence', 'Softness equivalent')
R('EX_10_2135_CROPSCI2010_04_0193', byid={
    'EXB083476': _la, 'EXB083477': _wa, 'EXB083478': _sc, 'EXB083479': _fy,
    'EXB083480': _la, 'EXB083481': _wa, 'EXB083482': _sc, 'EXB083483': _fy,
    'EXB083484': _fp, 'EXB083485': _fy,
    'EXB083487': _se, 'EXB083488': _fp, 'EXB083489': _la, 'EXB083490': _wa, 'EXB083491': _sc, 'EXB083492': _su,
    'EXB083493': _fy, 'EXB083494': _wa, 'EXB083495': _fy, 'EXB083498': _se, 'EXB083499': _se})
_ge = ('Germination energy', 'Germination energy (GE)'); _gp = ('Germination percentage', 'Germination percentage (GP)')
R('EX_10_3390_AGRONOMY14030410', markermap={
    'GE': _ge, 'GP': _gp, 'GI': ('Germination index', 'Germination index (GI)'), 'SVI': ('Simplified vitality index', 'Simplified vitality index (SVI)'),
    'AGE': ('Germination energy after accelerated aging', 'Germination energy after accelerated aging (AGE)'),
    'AGP': ('Germination percentage after accelerated aging', 'Germination percentage after accelerated aging (AGP)'),
    'AVI': ('Vitality index after accelerated aging', 'Vitality index after accelerated aging (AVI)'),
    'AVI,': [('Vitality index after accelerated aging', 'Vitality index after accelerated aging (AVI)'),
             ('Simplified vitality index after accelerated aging', 'Simplified vitality index after accelerated aging (ASVI)')]})

# ---- batch 4 ----
R('DX_WB_B16_0755', default=('Percentage volume of A- or B-granules', 'Percentage volume of A- or B-granules'))
R('DX_WB_B6_0259', default=('Grain protein content', 'Grain protein content (GPC)'))
R('DX_WB_B8_0351', name=[(r'^TraesCS', 'Total anthocyanin content', 'Total anthocyanin content (TAC)'), (r'^QGc\.', 'Grain colour', 'Grain colour')])

R('EX_10_1007_S00122_002_1044_8', markermap={
    'H': ('Plant height', 'Plant height (H)'), 'K': ('Crossability', 'Crossability (K)'), 'W': ('Dough strength', 'Strength of the dough (W)'),
    'LD': ('Days to heading', 'Heading time under long-day conditions (LD)'), 'HT': ('Days to heading', 'Heading time (HT)'),
    'DLS': ('Photoperiod response', 'Difference between long- and short-day heading time (DLS)')})
R('EX_10_1007_S10681_014_1346_3', default=('Grain oil concentration', 'Oil concentration'))

R('EX_10_1186_1471_2164_15_873', default=('Days to heading', 'Heading date'))   # Maccaferri 2014, MOESM7 Table S2: GWAS results for heading date in the elite durum panel

R('MG_Giroux1998', default=('Grain hardness', 'Grain hardness (puroindoline a and b, Ha locus)'))
for _s in ('EX_0958_QTL_ANALYSES_FOR_THREE_GRAIN_QUALITY_TRAITS', 'EX_10_1007_S00122_010_1396_4', 'EX_10_1007_S00122_018_3107_5', 'EX_10_1007_S00122_025_04943_7'):
    R(_s, name=[(r'(?i)^QPhs', 'Pre-harvest sprouting', 'Pre-harvest sprouting (Phs)')])
R('EX_10_1007_S11105_018_1093_Z', default=('Early vigour', 'Early vigour (ev)'))
R('EX_10_1007_S00122_023_04488_7', default=('Spikelet number per spike', 'Total spikelet number per spike (QTsn)'))
R('EX_10_1007_S10142_021_00825_5', default=('Plant height', 'Dwarfing gene Rht18 (Rht14 locus), plant height'))
R('EX_10_3389_FPLS_2022_1034406', default=('Grain protein content', 'Grain protein concentration at elevated CO2'))
R('EX_10_3389_FPLS_2022_994973', default=('Root dry weight', 'Dry root weight (DRW)'))
R('EX_10_3390_AGRONOMY13030689', name=[(r'(?i)^Qdiam', 'Kernel diameter', 'Kernel diameter (diam)')])

# ---- per-record rules generated from table sections (gen_sechead.py) ----
from rules_gq_gen import GEN
for _s, _d in GEN.items():
    RULES_GQ.setdefault(_s, {})['byid'] = _d
