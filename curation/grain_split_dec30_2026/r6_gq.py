"""Round 6 (30 Dec 2026): the 'Grain quality' umbrella class split into one-trait classes. Explicit per-record decisions read by hand from the source papers.
DEC rows: (atlas id, source, atlas class, trait as printed in the paper, how read). A locus listed for several traits gets one row per trait (the first row keeps the id, the others become <id>-t2, ...).
NEWC = new one-trait classes -> section. LEFT = records that stay in 'Grain quality' with the reason (written to left_unchanged_r6.csv)."""
DEC = []; NEWC = {}; LEFT = {}
def dec(src, how, rows):
    for rid, cl, lab in rows: DEC.append((rid, src, cl, lab, how))
def left(src, why, ids=None):
    LEFT[src] = (why, ids)
def new(section, *names):
    for n in names: NEWC[n] = section

# --- Colasuonno et al. 2017 (BMC Genomics 18:122), carotenoid genes and yellow pigments in durum wheat
# Table 4 gives, for each SNP in a carotenoid gene, the regression on Yellow Index and on Yellow Pigment Content ('ns' = not significant). 66 other records are the SNPs of Table 2 (chromosome localisation of the genes) and carry no trait.
_c = 'DX_WB_B22_1047'; _h = 'Table 4, regression of the SNP on the trait'
YI = ('Yellow index', 'Yellow Index (YI)'); YPC = ('Yellow pigment content', 'Yellow Pigment Content (YPC)')
dec(_c, _h, [('DX-08924',) + YI, ('DX-08924',) + YPC, ('DX-08926',) + YI, ('DX-08927',) + YI, ('DX-08865',) + YI, ('DX-08866',) + YI,
             ('DX-08928',) + YI, ('DX-08928',) + YPC, ('DX-08929',) + YPC, ('DX-08931',) + YI, ('DX-08931',) + YPC,
             ('DX-08932',) + YI, ('DX-08932',) + YPC, ('DX-08933',) + YI, ('DX-08933',) + YPC, ('DX-08935',) + YI])
left(_c, 'SNP listed in Table 2 (chromosome localisation of the carotenoid genes) with no trait; the two Table 4 SNPs IWB2660 and IWB72540 are not significant for either trait')

# --- Jin et al. 2016 (Front Plant Sci 7:1032), Gaocheng 8901 x Zhoumai 16 RIL: the QTL name carries the trait code (Q + code), defined in the abbreviation list and Table 4 headings
_j = 'EX_10_3389_FPLS_2016_01032'; new('Quality', 'Mixolab starch gelatinization peak torque (C3)')
dec(_j, 'trait code in the QTL name, defined in the paper (Table 4 heading)', [
    ('EXB076461', 'Pasting peak time', 'RVA peak time (PTI)'), ('EXB076462', 'Pasting peak time', 'RVA peak time (PTI)'),
    ('EXB076463', 'Mixolab starch gelatinization peak torque (C3)', 'C3, Mixolab starch gelatinization peak torque'), ('EXB076464', 'Final viscosity', 'RVA final viscosity (FV)')])
left(_j, 'marker or gene of the starch-synthesis gene list (Table S5, SNP markers retrieved from functional genes); the paper attaches no trait to it')

# --- Tibetan semi-wild wheat (PLoS ONE 2014, figshare DOI 10.6084/m9.figshare): Table 3 lists the QTL under the trial type 'Brittle Rachis'; Qbr = brittle rachis ('br' and 'sau' stand for brittle rachis and Sichuan Agricultural University)
_q = 'EX_10_6084_M9_FIGSHARE'
dec(_q, 'Table 3, QTL listed under the trait Brittle Rachis; Qbr = brittle rachis', [(r, 'Rachis fragility', 'Brittle rachis') for r in ('EXB077493', 'EXB077502', 'EXB077503', 'EXB077494', 'EXB077504', 'EXB077495', 'EXB077505')])

# --- Emebiri et al. 2024 (JSFA Reports): Table 2 lists the marker, trait code and method; TGW = thousand-grain weight, HLM = hectolitre mass (= test weight), SCR = percentage of shrivelled grains
_e = 'EX_10_1002_JSF2_192'
dec(_e, 'Table 2, trait code printed above the row and defined in the paper', [
    ('EXB084636', 'Thousand grain weight', 'Thousand-grain weight (TGW)'), ('EXB084637', 'Thousand grain weight', 'Thousand-grain weight (TGW)'),
    ('EXB084646', 'Test weight', 'HLM, hectolitre mass (= test weight)'), ('EXB084650', 'Grain screenings', 'SCR, percentage of shrivelled grains'), ('EXB084653', 'Grain screenings', 'SCR, percentage of shrivelled grains')])
left(_e, 'EXB084654 is a text fragment of the extraction, not a locus of Table 2', ['EXB084654'])

# --- Crepieux et al. 2005 (TAG 110): the six records are the rows of the map-construction table (alleles per chromosome), not QTL
left('EX_10_1007_S00122_005_0073_5', 'row of the map-construction table (number of alleles per chromosome); the paper prints no trait for it')

# --- Arbelbide and Bernardo 2006 (TAG 112): Table 2, marker-trait associations under the heading Kernel hardness or Dough strength
_a = 'EX_10_1007_S00122_005_0190_1'
dec(_a, 'Table 2, block heading', [('EXB036786', 'Grain hardness', 'Kernel hardness'), ('EXB036787', 'Grain hardness', 'Kernel hardness'),
    ('EXB036788', 'Dough strength', 'Dough strength'), ('EXB036789', 'Dough strength', 'Dough strength'), ('EXB036790', 'Dough strength', 'Dough strength'), ('EXB036791', 'Dough strength', 'Dough strength')])

# --- Reif et al. 2010 (TAG 122): Table 2 groups the markers under the trait heading; these six sit under 1,000-kernel weight
dec('EX_10_1007_S00122_010_1502_7', 'Table 2, block heading 1,000-kernel weight', [(r, 'Thousand grain weight', '1,000-kernel weight') for r in ('EXB060395', 'EXB060396', 'EXB060397', 'EXB060398', 'EXB060399', 'EXB060400')])

# --- Sun et al. 2009 (TAG 120): Table 1 groups the consensus regions under the trait; each record was matched to its row by chromosome arm and explained variance
_s = 'EX_10_1007_S00122_009_1232_X'
dec(_s, 'Table 1, block heading; row matched by chromosome arm and R2', [
    ('EXB076537', 'Test weight', 'Test weight'), ('EXB076539', 'Test weight', 'Test weight'), ('EXB076544', 'Single grain weight', 'Kernel weight'),
    ('EXB076548', 'Single grain weight', 'Kernel weight'), ('EXB076550', 'Kernel diameter', 'Kernel diameter'), ('EXB076552', 'Kernel diameter', 'Kernel diameter')])

# --- Lv et al. 2021 (JXB 72): Table 1 lists the 29 Lpx genes of wheat; the 14 with a GWAS SNP nearby (verification method GWAS) are tied to lipoxygenase (Lox) activity, the paper's GWAS trait
_l = 'DX_WB_B25_1185'
new('Quality', 'Lipoxygenase activity')
dec(_l, 'Table 1, verification method GWAS (SNP nearby, PVE printed); the GWAS trait is Lox activity', [(r, 'Lipoxygenase activity', 'Lox activity') for r in ['DX-07708', 'DX-07709', 'DX-07710', 'DX-07711', 'DX-07713', 'DX-07720', 'DX-07721', 'DX-07722', 'DX-07723', 'DX-07724', 'DX-07727', 'DX-07729', 'DX-07730', 'DX-07731']])
left(_l, 'the remaining 15 Lpx genes of Table 1 are family members found by annotation only (verification method Annotation), with no SNP or trait', ['DX-07703', 'DX-07704', 'DX-07705', 'DX-07706', 'DX-07707', 'DX-07712', 'DX-07714', 'DX-07715', 'DX-07716', 'DX-07717', 'DX-07718', 'DX-07719', 'DX-07725', 'DX-07726', 'DX-07728'])

# --- Wu et al. 2024 (Agronomy 14): record matched to its Table 6, 7, 8 or 9 row by chromosome and the upper limit of the R2 range; trait codes defined under each table
_w = 'EX_10_3390_AGRONOMY14030410'
new('Phenology', 'Seed electrical conductivity')
dec(_w, 'Table 7, row for ASVI (chromosome and R2 range)', [('EXB061822', 'Simplified vitality index after accelerated aging', 'ASVI, simplified vitality index after accelerated aging'), ('EXB061823', 'Simplified vitality index after accelerated aging', 'ASVI, simplified vitality index after accelerated aging'), ('EXB061824', 'Simplified vitality index after accelerated aging', 'ASVI, simplified vitality index after accelerated aging'), ('EXB061825', 'Simplified vitality index after accelerated aging', 'ASVI, simplified vitality index after accelerated aging'), ('EXB061826', 'Simplified vitality index after accelerated aging', 'ASVI, simplified vitality index after accelerated aging'), ('EXB061826', 'Vitality index after accelerated aging', 'AVI, vitality index after accelerated aging')])
dec(_w, 'Table 7, row for AVI (chromosome and R2 range)', [('EXB061819', 'Vitality index after accelerated aging', 'AVI, vitality index after accelerated aging'), ('EXB061820', 'Vitality index after accelerated aging', 'AVI, vitality index after accelerated aging'), ('EXB061821', 'Vitality index after accelerated aging', 'AVI, vitality index after accelerated aging')])
dec(_w, 'Table 8, row for electrical conductivity (EC)', [(r, 'Seed electrical conductivity', 'EC, electrical conductivity') for r in ('EXB061828', 'EXB061829', 'EXB061830', 'EXB061831', 'EXB061832', 'EXB061833')])
dec(_w, 'Table 9, stable SNPs (chromosome and R2 range)', [('EXB061837', 'Germination percentage', 'GP, germination percentage'), ('EXB061838', 'Germination percentage', 'GP, germination percentage'), ('EXB061839', 'Germination percentage', 'GP, germination percentage'), ('EXB061835', 'Germination energy', 'GE, germination energy'), ('EXB061841', 'Simplified vitality index', 'SVI, simplified vitality index')])

# --- Genc et al. 2008 (Plant Soil 306): Tables 3, 5 and 6 group the QTL by trait; row matched by chromosome, marker interval and P-value
_g = 'EX_10_1007_S11104_008_9704_3'
new('Micronutrient', 'Zinc deficiency score', 'Seedling zinc concentration', 'Seedling iron concentration')
dec(_g, 'Table 3, block Zn deficiency score', [('EXB030765', 'Zinc deficiency score', 'Zn deficiency score')])
dec(_g, 'Table 5, block Zn concentration (seedlings)', [('EXB030766', 'Seedling zinc concentration', 'Zn concentration of seedlings'), ('EXB030767', 'Seedling zinc concentration', 'Zn concentration of seedlings')])
dec(_g, 'Table 5, block Fe concentration (seedlings)', [('EXB030768', 'Seedling iron concentration', 'Fe concentration of seedlings'), ('EXB030769', 'Seedling iron concentration', 'Fe concentration of seedlings')])
dec(_g, 'Table 6, block Kernel weight (field-grown plants)', [(r, 'Single grain weight', 'Kernel weight') for r in ('EXB030770', 'EXB030771', 'EXB030772', 'EXB030773')])

left('DX_WB_B31_1483', 'record names are truncated marker prefixes (AX-109, AX-110, AX-111) with no PVE or table row to match, and the chromosomes do not agree with the QTL listed in the paper')

# --- Wang et al. 2014 (Mol Breed 34): Table 2 'Chromosome regions and significant marker alleles associated with kernel hardness (KHA), test weight (TWT) and plant height (PHT)'
_k = 'EX_10_1007_S11032_014_0028_0'
dec(_k, 'Table 2, trait code in the first column (KHA = kernel hardness, TWT = test weight)', [('EXB028984', 'Grain hardness', 'KHA, kernel hardness'), ('EXB028985', 'Grain hardness', 'KHA, kernel hardness'), ('EXB028986', 'Test weight', 'TWT, test weight')])

# --- Smith et al. 2011 (Crop Sci 51): Table 4 lists the trait of each QTL; the record value (0.69, 6.4, 0.76) is the additive effect or LOD of that row
_s2 = 'EX_10_2135_CROPSCI2010_04_0193'
dec(_s2, 'Table 4, row Sodium carbonate SRC 2B-1 (wmc25)', [('EXB083486', 'Sodium carbonate solvent retention capacity', 'Sodium carbonate SRC')])
dec(_s2, 'Table 4, row Water SRC 3B (gwm566)', [('EXB083496', 'Water solvent retention capacity', 'Water SRC')])
dec(_s2, 'Table 4, row Sucrose SRC 3B (gwm566)', [('EXB083497', 'Sucrose solvent retention capacity', 'Sucrose SRC')])

# --- Barakat et al. 2020 (Mol Biol Rep 47): Table of QTL with the farinograph and mixograph traits detected in each interval; M x h, M x t and M x h8 defined in the Methods
_b = 'EX_10_1007_S11033_020_05638_6'
new('Quality', 'Mixograph curve height at 8 minutes')
dec(_b, 'QTL table, interval 2D Kukri_c30117_214-BS00010477_51: M x t', [('EXB083374', 'Mixograph peak time', 'M x t, mixograph peak time')])
dec(_b, 'QTL table, interval 3B RAC875_c60010_259: M x h', [('EXB083375', 'Mixograph peak height', 'M x h, mixograph peak height')])
dec(_b, 'QTL table, interval 6B Kukri_c35968_545-Kukri_c38460_366: M x h8', [('EXB083376', 'Mixograph curve height at 8 minutes', 'M x h8, mixograph height curve at 8 min')])

left('DX_WB_B28_1368', 'the flour whiteness and colour SNPs are shared by several traits (whiteness, L*, a*, b*, dough sheet colour) and the record carries no trait')
left('EX_10_3390_AGRONOMY11081646', 'Table S3 pools the SNPs of six traits (flag leaf area, stomata size, stomata frequency, leaf venation, grains per spike, grain yield per plant) without a trait column')
left('EX_10_2135_CROPSCI2003_6440', 'the six records are chromosome rows of a table of tested and resistant lines for wheat curl mite resistance, not trait loci, and there is no wheat curl mite class')
left('EX_10_1371_JOURNAL', 'the text on file for this truncated DOI is the brittle rachis paper, which does not contain these markers; the true source paper could not be identified')
left('EX_10_3389_FPLS_2020_611605', 'the 51 genes are candidate genes of a QTL cluster on 1DS from Supplementary Table 10; the table gives no single GlutoPeak trait for a gene')
left('EX_10_2135_CROPSCI2013_09_0601', 'regions with significant allele-frequency change 1808-1950 vs 1999 (Table S1); a selection signal, not a trait locus')
left('EX_10_1007_S00122_015_2580_3', 'regions of skewed allele frequency (segregation distortion, MOESM3); not a trait locus')
left('EX_10_1186_S12870_026_08475_0', 'rows are SNP counts and lengths per chromosome, not trait loci')
left('EX_10_1016_S1002_0160_21', 'truncated DOI points at an unrelated paper; the qSC, qWGC and qGPC loci could not be tied to a source text')
left('DX_WB_B16_0756', 'Table 2 SNPs in phenylpropanoid genes with no trait per record')
left('EX_10_1186_GB_2013_14_6_R64', 'rows of the 1BL physical map (BAC contigs), not a trait')
left('EX_10_1186_1471_2164_11_727', 'regions of elevated FST overlapping flowering time QTL (Table 5); not a grain quality trait')

# --- Boerner et al. 2018 (J Appl Genet 59): Table 1, QTL for falling number in the History x Rubens RIL population
dec('EX_10_1007_S13353_017_0422_5', 'Table 1, title: QTL for falling number', [(r, 'Falling number', 'Falling number') for r in ('EXB031135', 'EXB031136', 'EXB031137', 'EXB031138')])

# --- Shi et al. 2008 (Plant Soil 306): Table 2, QTL for Zn and P density in grains; rows matched by chromosome, interval and VE or additive effect
_sh = 'EX_10_1007_S11104_007_9483_2'
dec(_sh, 'Table 2, block Zn concentration (mg/kg)', [('EXB083512', 'Grain zinc (Zn)', 'Zn concentration (mg/kg) in grain'), ('EXB083513', 'Grain zinc (Zn)', 'Zn concentration (mg/kg) in grain')])
dec(_sh, 'Table 2, block Zn content (ug/seed)', [('EXB083515', 'Grain zinc amount per grain', 'Zn content (ug/seed) in grain'), ('EXB083516', 'Grain zinc amount per grain', 'Zn content (ug/seed) in grain'), ('EXB083517', 'Grain zinc amount per grain', 'Zn content (ug/seed) in grain')])

# --- Zhao et al. 2018 (Cereal Res Commun): QTL for diurnal flag leaf starch content (FLSC); qFLS = flag leaf starch
new('Physiology', 'Flag leaf starch content')
dec('EX_10_1556_0806_45_2017_068', 'title and QTL name: qFLS = QTL for flag leaf starch content', [('EXB076385', 'Flag leaf starch content', 'Flag leaf starch content (FLSC)'), ('EXB076384', 'Flag leaf starch content', 'Flag leaf starch content (FLSC)')])

# --- Alsaleh et al. 2023 (IJAWS): Table 3, markers associated with aluminium content
dec('EX_10_24180_IJAWS_1284491', 'Table 3, markers associated with aluminium content', [('EXB059365', 'Aluminium concentration', 'Aluminium content'), ('EXB059366', 'Aluminium concentration', 'Aluminium content')])

left('EX_10_1007_S11032_012_9817_5', 'meta-QTL clusters of two traits (grain protein concentration and grain yield) in Table 4; a locus is not one trait')
left('EX_10_1007_S11032_011_9600_Z', 'record chromosomes do not match the marker intervals in the paper (Xwmc630b-Xwmc453 is on 2A); no trait per record')
left('EX_10_1007_S00122_003_1411_0', 'amphiphilic protein spots mapped to chromosomes (amp45, Q9ZS41); protein loci, not a quality trait')
left('EX_10_1017_S1479262120000192', 'root and day-length QTL paper; the record has a chromosome and a PVE only, so no trait could be matched')
left('EX_10_1016_J_CPB_2025_100483', 'record names are broken table fragments (AX-, QTL), so rows could not be matched to protein or colour traits')
left('EX_10_1007_S00122_002_1044_8', 'the QTL are named by marker only and the table lists many traits; no single trait per record could be matched')
left('EX_10_3390_AGRICULTURE14122317', 'record named SRC only; the paper pools several SRC traits and the row cannot be matched')
left('EX_10_3389_FPLS_2023_1189887', 'protein and starch QTL are grouped in one table; the record does not carry the trait')
left('EX_10_3389_FPLS_2021_738710', 'plant growth, yield and heavy metal markers in one GWAS table; the record does not carry the trait')
left('EX_10_1017_S1479262116000265', 'iron and zinc associations are merged under the same markers; the element per record could not be matched')
left('EX_10_29252_JABR_05_03_02', 'markers only (Xbarc80, Xbarc200, Xgwm577); the trait per marker could not be matched')

# --- single-record or small sources: the trait is stated by the paper title, the QTL name or a table block
dec('EX_10_1007_S10722_024_01973_W', 'Table 4, trait column GFeC = grain iron content', [('EXB083466', 'Grain iron (Fe)', 'GFeC, grain iron content'), ('EXB083465', 'Grain iron (Fe)', 'GFeC, grain iron content')])
new('Quality', 'A-type starch granule content', 'Water-soluble oligosaccharide content')
dec('EX_10_1016_J_CJ_2013_07_003', 'Table 3, QTL for content of A-type starch granules', [('EXB080921', 'A-type starch granule content', 'Content of A-type starch granules')])
dec('SX_029', 'supplement, trait column FY = flour yield', [(r, 'Flour yield', 'FY, flour yield') for r in ('SX-11459', 'SX-11467', 'SX-11478')])
dec('EX_10_1007_S10681_025_03559_8', 'title: major QTL for cadmium tolerance (QCd)', [('EXB074336', 'Cadmium Toxicity', 'Cadmium tolerance')])
dec('EX_10_5376_MPB_2011_02_0010', 'title: QTL for water-soluble oligosaccharide content of grain', [('EXB080960', 'Water-soluble oligosaccharide content', 'Water-soluble oligosaccharide content of grain')])
dec('EX_10_1111_AAB_12276', 'QTL name QZn = grain zinc concentration', [('EXB076465', 'Grain zinc (Zn)', 'Grain zinc concentration (QZn)')])
dec('EX_10_1007_S10681_017_1894_4', 'title: yellow leaf color gene Y1718', [('EXB084939', 'Leaf colour', 'Yellow leaf color')])
dec('EX_10_1007_S00122_015_2534_9', 'title and abstract: fine mapping of the Wax 1 (W1) locus, which controls glaucousness', [('EXB084949', 'Glaucousness', 'Glaucousness (Wax 1, W1 locus)')])
dec('EX_10_1007_S00122_016_2720_4', 'title: orange wheat blossom midge resistance gene Sm1', [('EXB084941', 'Wheat blossom midge', 'Orange wheat blossom midge resistance gene Sm1')])
new('Agronomic', 'Tiller inhibition', 'Brittle culm')
dec('EX_10_1007_S00122_006_0431_Y', 'title: tiller inhibition gene tin3', [('EXB084962', 'Tiller inhibition', 'Tiller inhibition gene tin3')])
dec('EX_10_1007_S10681_011_0532_9', 'title: EMS-induced brittle culm mutants', [('EXB084895', 'Brittle culm', 'Brittle culm')])
dec('EX_10_1007_S10681_020_02669_9', 'title: novel genetic loci for aluminium tolerance (Qcec-4BL)', [('EXB084856', 'Aluminium toxicity', 'Aluminium tolerance (Qcec-4BL)')])
dec('EX_10_1007_S00122_024_04769_9', 'QTL name QLGPC = grain protein content', [('EXB072839', 'Grain protein content', 'Grain protein content (QLGPC.cau-1B)')])
dec('EX_10_1007_S00344_025_11917_Y', 'Table of MTAs, trait Harvest_index_Y1 (OP, LP = P regimes)', [('EXB071099', 'Harvest index', 'Harvest_index_Y1_OP'), ('EXB071106', 'Harvest index', 'Harvest_index_Y1_LP')])

left('EX_10_4141_CJPS0820_TXT', 'no source text on file and the QTL codes (QPv, QFv, QSb) could not be verified; a web search did not find the paper')
GENERIC_LEFT = 'the source states no single trait for this record (marker or chromosome only, a pooled or multi-trait table, or no source text on file)'
