"""Round 10 (30 Dec 2026): the records that were still in the umbrella class 'Grain quality' after round 9, read against their source papers.
Each decision is (atlas id, source, atlas class, trait as printed in the paper, how it was read, why an earlier class is corrected or '', extra note or '', classes the record may be in now).
A record that has several traits in the paper gets several decisions with the same atlas id (the first keeps the id, the others become <id>-t2, -t3).
Only what the paper prints is used. FL holds records that are only flagged (the paper was checked and prints no trait for them, or the record is not a locus); their class is not changed.
The source texts are listed in quote_check_r10.py, which checks that every definition used here is printed in the paper."""
import json

UMB = ('Grain quality', 'Grain area and shape', 'Spike and grain traits (trait not stated)', 'Yield components (trait not stated)', 'Grain number (unit not stated)', 'Other agronomic traits')
GQ = ('Grain quality',)

# classes that do not exist yet (name -> section)
NEWC = {
    'Particle size index': 'Quality',
    'Farinograph development time': 'Quality',
    'Farinograph stability time': 'Quality',
    'Alveograph tenacity': 'Quality',
    'Alveograph extensibility': 'Quality',
    'Alveograph configuration ratio': 'Quality',
    'Damaged starch content': 'Quality',
    'Maximum tiller number in spring': 'Agronomic',
    'Grain arsenic (As)': 'Micronutrient',
    'Grain width-to-length ratio': 'Grain',
}

D = []   # decisions
FL = []  # (atlas id, source, flag text): checked against the paper, class not changed
def add(rid, src, cls, label, how, why='', extra='', before=GQ):
    D.append((rid, src, cls, label, how, why, extra, tuple(before)))
def flag(rid, src, text):
    FL.append((rid, src, text))

# ---- Ahmed et al. 2021 (10.3390/agronomy11081646): supplementary Table S3 (water shortage) prints a trait code in each block of the GWAS table
# (FLA flag leaf area, SS stomata size, SF stomata frequency, LV leaf venation, NGS number of grain per spike, GYP grain yield per plant)
AHM = 'EX_10_3390_AGRONOMY11081646'
for rid in ('EXB071853', 'EXB071856', 'EXB071857', 'EXB071858', 'EXB071860', 'EXB071861', 'EXB071862', 'EXB071864', 'EXB071868'):
    add(rid, AHM, 'Flag leaf area', 'flag leaf area (FLA)', 'row of the FLA block of supplementary Table S3 (water shortage); marker, P and R% match the row')
add('EXB071895', AHM, 'Grain number per spike', 'number of grain per spike (NGS)', 'row of the NGS block of supplementary Table S3 (water shortage); marker, P and R% match the row')
add('EXB071896', AHM, 'Grain number per spike', 'number of grain per spike (NGS)', 'last row of the NGS block of supplementary Table S3 (marker, chromosome and R% 6.95 match)',
    extra='The stored p-value (6.55e-05) is that of the first row of the GYP block of Table S3; the paper prints P 8.65e-04 for this marker in the NGS block. The stored value was not changed.')

# ---- Zhao et al. 2009 (10.4141/CJPS08-20): QTL for RVA paste viscosity parameters; Tables 3 and 4 print the trait code beside each QTL name
ZHA = 'EX_10_4141_CJPS0820_TXT'
ZHAO = [["EXB080832", "QPv-1A", "Table 4"], ["EXB080841", "QFv-1A", "Table 4"], ["EXB080843", "QSb-1A.1", "Table 4"], ["EXB080844", "QSb-1A.2", "Table 4"], ["EXB080816", "QPv-1B", "Table 3"], ["EXB080831", "QPt-1B", "Table 3"], ["EXB080833", "QPv-1D", "Table 4"], ["EXB080834", "QPv-1D", "Table 4"], ["EXB080835", "QTv-1D", "Table 4"], ["EXB080817", "QPv-2A", "Table 3"], ["EXB080819", "QTv-2A", "Table 3"], ["EXB080824", "QFv-2A", "Table 3"], ["EXB080827", "QSb-2A", "Table 3"], ["EXB080837", "QBd-2A.1", "Table 4"], ["EXB080838", "QBd-2A.2", "Table 4"], ["EXB080846", "QPt-2A", "Table 4"], ["EXB080836", "QTv-2B", "Table 4"], ["EXB080842", "QFv-3A", "Table 4"], ["EXB080845", "QSb-3A", "Table 4"], ["EXB080847", "QPt-3A", "Table 4"], ["EXB080820", "QTv-4A", "Table 3"], ["EXB080822", "QBd-4A", "Table 3"], ["EXB080825", "QFv-4A", "Table 3"], ["EXB080828", "QSb-4A", "Table 3"], ["EXB080848", "QPt-5B", "Table 4"], ["EXB080839", "QBd-5D.1", "Table 4"], ["EXB080840", "QBd-5D.2", "Table 4"], ["EXB080818", "QPv-6A", "Table 3"], ["EXB080821", "QTv-6A", "Table 3"], ["EXB080826", "QFv-6A", "Table 3"], ["EXB080829", "QSb-6A", "Table 3"], ["EXB080823", "QBd-7A", "Table 3"], ["EXB080849", "QPt-7A", "Table 4"], ["EXB080830", "QSb-7D", "Table 3"]]
ZCODE = {'Pv': ('PV', 'Peak viscosity', 'peak viscosity (PV)'), 'Tv': ('TV', 'Trough viscosity', 'trough viscosity (TV)'), 'Fv': ('FV', 'Final viscosity', 'final viscosity (FV)'),
         'Sb': ('SB', 'Setback viscosity', 'setback (SB)'), 'Bd': ('BD', 'Breakdown viscosity', 'breakdown (BD)'), 'Pt': ('PT', 'Pasting temperature', 'pasting temperature (PT)')}
for rid, nm, tb in ZHAO:
    code, cls, lab = ZCODE[nm[1:3]]
    ex = ('The stored LOD value is the F-value printed in Table 3 for this QTL.' if tb == 'Table 3' else
          'Table 4 lists epistatic QTL pairs (effect AA and H2 (AA, %)) and has no LOD column; the stored LOD value is not a LOD score of the paper (it equals the AA effect or the partner QTL position in Table 4).')
    add(rid, ZHA, cls, lab, f'{tb} of the paper prints the trait code {code} beside {nm}; the abbreviation list gives {code} = {lab.split(" (")[0]}', extra=ex)

# ---- Tadesse et al. 2015 (10.1371/journal.pone.0141339): Table 4, DArT markers associated with grain quality traits; the first column prints the trait of each block
# the atlas source EX_10_1371_JOURNAL joins several PLOS ONE papers (the DOI was cut at 'journal'); these 39 records are the rows of this Table 4
TAD = 'EX_10_1371_JOURNAL'
TCLS = {'TKW': ('Thousand grain weight', 'thousand kernel weight (TKW)'), 'TW': ('Test weight', 'test weight (TW)'), 'Protein': ('Grain protein content', 'grain protein content (Protein)'),
        'PSI': ('Particle size index', 'particle size index (PSI)'), 'FDT': ('Farinograph development time', 'farinograph development time (FDT)'),
        'FST': ('Farinograph stability time', 'farinograph stability time (FST)'), 'MTI': ('Mixing tolerance index', 'mixing tolerance index (MTI)'),
        'P': ('Alveograph tenacity', 'alveograph tenacity (P)'), 'P/L': ('Alveograph configuration ratio', 'alveograph configuration ratio (P/L)'),
        'L': ('Alveograph extensibility', 'alveograph extensibility (L)'), 'W': ('Alveograph strength', 'alveograph strength (W)')}
TADROWS = [["EXB009576", "TKW", 0.11, 52.6], ["EXB009577", "TKW", 0.13, 59.8], ["EXB009578", "TKW", 0.11, 77.1], ["EXB009579", "TW", 0.14, 73.7], ["EXB009580", "TW", 0.16, 73.5], ["EXB009581", "TW", 0.2, 68.6], ["EXB009582", "Protein", 0.15, 75.3], ["EXB009583", "Protein", 0.16, 67.4], ["EXB009584", "PSI", 0.13, 72.4], ["EXB009585", "PSI", 0.18, 87.9], ["EXB009586", "FDT", 0.13, 75.9], ["EXB009587", "FDT", 0.14, 82.1], ["EXB009588", "FST", 0.14, 54.8], ["EXB009589", "FST", 0.14, 69.5], ["EXB009590", "FST", 0.14, 88.1], ["EXB009591", "FST", 0.13, 68.4], ["EXB009592", "FST", 0.14, 58.1], ["EXB009593", "FST", 0.13, 81.2], ["EXB009594", "FST", 0.15, 80.5], ["EXB009595", "FST", 0.13, 88.5], ["EXB009596", "FST", 0.15, 78.0], ["EXB009597", "FST", 0.13, 77.6], ["EXB009598", "FST", 0.15, 83.9], ["EXB009599", "FST", 0.13, 79.3], ["EXB009600", "FST", 0.14, 82.2], ["EXB009601", "FST", 0.14, 83.9], ["EXB009602", "FST", 0.12, 81.7], ["EXB009603", "MTI", 0.18, 54.8], ["EXB009604", "P", 0.14, 85.5], ["EXB009605", "P/L", 0.13, 68.5], ["EXB009606", "P/L", 0.15, 85.5], ["EXB009607", "P/L", 0.14, 89.7], ["EXB009608", "L", 0.13, 87.9], ["EXB009609", "L", 0.14, 50.9], ["EXB009610", "L", 0.12, 54.8], ["EXB009611", "L", 0.13, 68.5], ["EXB009612", "W", 0.14, 82.0], ["EXB009613", "W", 0.14, 54.8], ["EXB009614", "W", 0.14, 68.7]]
for rid, code, r2, maf in TADROWS:
    cls, lab = TCLS[code]
    add(rid, TAD, cls, lab, f'Table 4 of Tadesse et al. (2015): the block headed {code}; marker, chromosome and P match the row',
        extra=f'The stored PVE ({maf}) is the major allele frequency (MAF) column of Table 4; the paper prints R2 {r2} (about {round(r2*100)}%) for this association. The stored value was not changed.')

# ---- Abebe et al. 2026 (10.1186/s12870-026-08475-0): the 14 records are the rows of Table S3 (linkage disequilibrium: number of SNP pairs and average distance per chromosome), not loci
ABE = 'EX_10_1186_S12870_026_08475_0'
for i, ch in zip(range(58974, 58988), ('1A', '1B', '2A', '2B', '3A', '3B', '4A', '4B', '5A', '5B', '6A', '6B', '7A', '7B')):
    flag(f'EXB0{i}', ABE, f'Checked against the supplementary file of the paper (30 Dec 2026): this record is the row for chromosome {ch} of Table S3, the summary of linkage disequilibrium (total number of SNP pairs and average distance in bp per chromosome). '
         f'It is not a trait locus and the paper prints no trait for it; the record is kept only until the owner decides whether to remove it.')

# ---- Wang et al. 2026 (J. Integr. Agric. 25(5):1813-1821, 10.1016/j.jia.2026.05.048): Table 2, QTL for grain quality traits in Dezhou (DZ) and Tai'an (TA); the Trait column prints GPC, SC or WGC
# (the atlas source id EX_10_1016_S1002_0160_21 carries a wrong DOI stub; the stored note names this paper's Table 2)
WNG = 'EX_10_1016_S1002_0160_21'
for rid in ('EXB084541', 'EXB084542', 'EXB084543'):
    add(rid, WNG, 'Grain protein content', 'grain protein content (GPC)', 'Table 2 prints GPC for this QTL (qGPC); footnote: GPC, grain protein content')
for rid in ('EXB084544', 'EXB084545', 'EXB084546', 'EXB084547'):
    add(rid, WNG, 'Starch content', 'starch content (SC)', 'Table 2 prints SC for this QTL (qSC); footnote: SC, starch content')
for rid in ('EXB084548', 'EXB084549', 'EXB084550', 'EXB084551'):
    add(rid, WNG, 'Wet gluten content', 'wet gluten content (WGC)', 'Table 2 prints WGC for this QTL (qWGC); footnote: WGC, wet gluten content')

# ---- Kato et al. 2001 (Theor. Appl. Genet. 102:980-985): QTL for seed dormancy on group 4 chromosomes (DH lines AC Domain x Haruyutaka); Table 1 lists the trial, arm, LOD, r2 and weight
KAT = 'EX_0969_DETECTION_OF_LOCI_CONTROLLING_SEED_DORMANCY'
for rid, tr in (('EXB076612', 'field'), ('EXB076614', 'glasshouse'), ('EXB076615', 'glasshouse'), ('EXB076617', 'growth chamber'), ('EXB076618', 'growth chamber')):
    add(rid, KAT, 'Seed dormancy', 'seed dormancy (arc sine of germination rate)', f'Table 1 lists only QTL for seed dormancy; the row of the {tr} trial with this arm and LOD matches',
        extra='The stored PVE is the Weight column of Table 1 (additive effect of the AC Domain allele); the r2 column of the paper is a different number. The stored value was not changed.')

# ---- Perretant et al. 2000 (Theor. Appl. Genet. 100:1167-1175): Table 2 lists the QTL for kernel hardness, kernel protein content and W of alveograph; each chromosome here has one row for one trait
PER = 'EX_0975_QTL_ANALYSIS_OF_BREAD_MAKING_QUALITY_IN_WHE'
add('EXB083540', PER, 'Alveograph strength', 'W of alveograph', 'Table 2: the only QTL on chromosome 3B (closest locus XksuE3) is the one for W of the alveograph')
add('EXB083541', PER, 'Grain protein content', 'kernel protein content', 'Table 2: the only QTL on chromosome 6A (closest locus XE38M60200) is the one for kernel protein content')

# ---- Watanabe et al. 2006 (J. Appl. Genet. 47:201-205): QTL for polyphenol oxidase (PPO) activity in seeds of durum RILs; Xgwm312 on 2A
add('EXB084952', 'EX_0548_GENETIC_MAPPING_OF_THE_GENE_AFFECTING_POLYP', 'Polyphenol oxidase activity', 'polyphenol oxidase (PPO) activity', 'the only trait of the paper; PPO activity of seeds is associated with Xgwm312 on 2A')

# ---- records whose stored rows do not match any trait row of their paper: flagged, class not changed
flag('EXB072926', 'EX_0567', None)  # placeholder, replaced below
FL.pop()
FARIS = 'EX_0567_SATURATION_MAPPING_OF_A_GENE_RICH_RECOMBINA'
for rid in ('EXB072926', 'EXB072927', 'EXB072928', 'EXB072931', 'EXB072933', 'EXB072929', 'EXB072932', 'EXB072930'):
    flag(rid, FARIS, 'Checked against the paper (Faris et al. 2000, Genetics 154:823-835, 30 Dec 2026): Tables 1 and 2 list the RFLP probes used to map group 5 chromosomes (probe, source, hybridisation to 5A, 5B and 5D), and the paper reports no trait for them. '
         'This record is a probe-table row (the name and values come from text of that table), not a trait locus; it is kept only until the owner decides whether to remove it.')
ROU = 'EX_0476_USE_OF_RECOMBINANT_SUBSTITUTION_LINES_FOR_G'
for rid in ('EXB072841', 'EXB072842', 'EXB072843'):
    flag(rid, ROU, 'Checked against the paper (Rousset et al. 2001, Euphytica 119:81-87, 30 Dec 2026): the QTL for flour and grain protein, SDS sedimentation, mixing time and loaf volume on chromosomes 1A, 1B and 1D are shown only in Figure 2, with no value table; '
         'Table 2 of the paper is the glutenin subunit composition of the parents. The stored values (PVE and LOD) match no printed value, and the record names no marker or trait, so no trait can be assigned to it.')
for rid in ('EXB064625', 'EXB064626', 'EXB064627', 'EXB064628'):
    flag(rid, 'EX_0299_MARKER_TRAIT_ASSOCIATION_ANALYSIS_FOR_HEADI', 'Checked against the paper (Trkulja et al. 2011, Ratar. Povrt. 48:113-120, 30 Dec 2026): Tables 3 and 4 give single marker regression for heading time and for flowering time per year. '
         'The stored values (PVE and LOD) match no row of either table, and Xgwm194 and Xpsp3071 are not significant in any year; only Xgwm261 on 2D is. The trait cannot be taken from the stored row, so it is not assigned.')
for rid in ('EXB080514', 'EXB080515', 'EXB080516', 'EXB080517'):
    flag(rid, 'EX_TRKULJA_ET_AL_2011_10_5937_RATPOV1101113T', 'Checked against the paper (Trkulja et al. 2011, Ratar. Povrt. 48:113-120, 30 Dec 2026): Tables 3 and 4 give single marker regression for heading time and for flowering time per year. '
         'The stored values (PVE and LOD) match no row of either table, and Xgwm194 and Xpsp3071 are not significant in any year; only Xgwm261 on 2D is. The trait cannot be taken from the stored row, so it is not assigned. '
         'This record has the same values as the one of source EX_0299 (a duplicate of the same paper).')

# ---- Mir Drikvand et al. 2018 (J. Appl. Biotechnol. Rep. 5:92-99): Table 4 lists, for grain protein, gluten, falling number and SDS sedimentation volume, the SSR markers associated with each trait
DRI = 'EX_10_29252_JABR_05_03_02'
add('EXB084852', DRI, 'Falling number', 'falling number', 'Table 4: Xbarc80 (1B) is printed in the falling number block')
add('EXB084851', DRI, 'Grain gluten content', 'gluten', 'Table 4: Xbarc200 (2B) is printed in the gluten block (the paper names the trait gluten)')
add('EXB084850', DRI, 'Grain protein content', 'grain protein', 'Table 4: Xgwm577 (7B) and Xcfd13 are both printed in the grain protein block')
add('EXB084850', DRI, 'Grain gluten content', 'gluten', 'Table 4: Xgwm577 (7B) is also printed in the gluten block', extra='Second record of the same marker, one per trait printed in Table 4.')
add('EXB084853', DRI, 'Sedimentation value', 'SDS sedimentation volume', 'Table 4: Xwmc453 and Xbarc86 are printed together only in the SDS sedimentation volume block',
    extra='The stored interval Xwmc453 - Xbarc86 is not printed as an interval in the paper; both markers are listed separately in the SDS sedimentation volume block of Table 4 (Xbarc86 is also listed under grain protein).')

# ---- Sourdille et al. 2003 (Theor. Appl. Genet. 106:530-538): Table 2 lists the QTL per trait on the updated Courtot x Chinese Spring map; the stored LOD value is the QTL position (cM) and the stored PVE does not always equal the r2 column
SOU = 'EX_10_1007_S00122_002_1044_8'
SOUX = 'The stored LOD value is the QTL position in cM of Table 2 (the paper reports no LOD); the stored PVE is not the r2 printed in Table 2 ({r2}). The stored values were not changed.'
add('EXB077539', SOU, 'Plant height', 'plant height (H)', 'Table 2, block H: XksuD2 7BL, position 98.0 cM, r2 12.5, additive value 7.37; the stored values are the r2 and the additive value of this row',
    why='', extra='The stored PVE (7.37) is the additive value and the stored LOD (12.5) is the r2 of this row of Table 2; the paper reports no LOD. The stored values were not changed. XksuD2 7BL is also printed in block HT (heading time) with other values.')
add('EXB077555', SOU, 'Photoperiod response', 'photoperiod response as the difference between long- and short-day conditions (DLS)', 'Table 2, block DLS: Xglk556 4BS, position 37.5 cM (matches the stored value)',
    extra=SOUX.format(r2='6.3') + ' Xglk556 4BS is also printed in block H (plant height) with other values.')
add('EXB077572', SOU, 'Spike compactness', 'ear compactness (Cp)', 'Table 2, block Cp: Xgwm261* 2DS, position 12.9 cM, r2 9.9 (matches the stored values)',
    extra='The stored LOD value (12.9) is the QTL position in cM of Table 2; the paper reports no LOD. The stored value was not changed. Xgwm261 2DS is also printed in block Sl (spike length) with other values.')

# ---- sources whose rows are not trait loci of the paper, or whose stored rows match no trait row of the paper: flagged, class not changed
for rid in ('EXB072883', 'EXB072884', 'EXB072885', 'EXB072886', 'EXB072887', 'EXB072888', 'EXB072889'):
    flag(rid, 'EX_10_1186_GB_2013_14_6_R64', 'Checked against the paper (Philippe et al. 2013, Genome Biol. 14:R64, 30 Dec 2026): Table 1 lists the nine deletion bins of the wheat 1BL physical map (contigs, size, recombination rate, markers). '
         'The paper reports no trait for them; this record is a deletion bin row, not a trait locus, and is kept only until the owner decides whether to remove it.')
for rid in ('EXB080001', 'EXB080002', 'EXB080003', 'EXB080004', 'EXB080005', 'EXB080006'):
    flag(rid, 'EX_10_1007_S00122_005_0073_5', 'Checked against the paper (Crepieux et al. 2005, Theor. Appl. Genet. 111:1409-1419, 30 Dec 2026): Table 1 gives, for each chromosome of groups 1 and 5, the genetic length, the number of markers and the average number of informative markers (the stored PVE is that average). '
         'It is not a table of QTL and the paper prints no trait for the row, so the record is not a trait locus; it is kept only until the owner decides whether to remove it.')
for rid in ('EXB080874', 'EXB080875', 'EXB080876', 'EXB080877', 'EXB080878', 'EXB080879'):
    flag(rid, 'EX_10_2135_CROPSCI2003_6440', 'Checked against the paper (Malik et al. 2003, Crop Sci. 43:644-650, 30 Dec 2026): the paper maps the wheat curl mite resistance genes Cmc3 and Cmc4 and reports no grain quality trait. '
         'Its Table 1 only lists markers screened on chromosome 6D and KS96WGRC40 is a resistant line, not a marker; the class Grain quality is not supported by the paper and the stored values match no printed value. The record is kept only until the owner decides whether to remove it.')
for rid in ('EXB077525', 'EXB077526', 'EXB077527', 'EXB077528', 'EXB077529'):
    flag(rid, 'EX_10_1186_1471_2164_11_727', 'Checked against the paper (Chao et al. 2010, BMC Genomics 11:727, 30 Dec 2026): Table 5 lists seven map intervals with elevated FST between spring and winter wheat that overlap flowering time QTL of other studies (mean FST, known genes). '
         'They are not QTL detected in this paper and the stored values match no printed value, so no trait is assigned; the record is kept only until the owner decides whether to remove it.')
for rid in ('EXB084974', 'EXB084975', 'EXB084976', 'EXB084977'):
    flag(rid, 'EX_10_1007_S11032_011_9600_Z', 'Checked against the paper (Blanco et al. 2012, Mol. Breed. 30:79-92, 30 Dec 2026): the interval Xwmc630b-Xwmc453 is on 2AS and carries QTL for grain protein content, thousand kernel weight, kernel number per spike and grain yield per spike together, and the interval TC82001-Xgwm372c on 2AS carries one for grain protein content. '
         'The stored chromosome does not agree with the paper for this record, the QTL list is in a supplementary table that is not in the paper, and the text gives no single trait for the stored row, so no trait is assigned.')

# ---- Marcotuli et al. 2025 (Curr. Plant Biol. 42:100483), Table 2: GWAS QTL for grain protein content (GPC) and yellow index (YI) in tetraploid wheat
CPB = 'EX_10_1016_J_CPB_2025_100483'
add('EXB081463', CPB, 'Grain protein content', 'grain protein content (GPC), QGpc.bc.1B', 'Table 2, block GPC: AX-158606326 (printed AX\u2212 158606326), 1B, 653,263,986 bp; the stored values 3.53 and 3.26 are the mean LOD and the Chile2021 LOD of this row',
    extra='The stored PVE (3.53) is the LOD of the Mean column and the stored LOD (3.26) is the LOD of the Chile2021 column of this row of Table 2; the R2 printed is 0.10 (Chile2021) and 0.11 (Mean). The stored values were not changed.')
add('EXB081467', CPB, 'Yellow index', 'yellow index (YI), QYI.bc.1B', 'Table 2, block YI: AX-94522424 (printed AX\u2212 94522424), 1B, 679,342,319 bp; the stored values 3.17 and 3.02 are the mean LOD and the Bari2019 LOD of this row',
    extra='The stored PVE (3.17) is the LOD of the Mean column and the stored LOD (3.02) is the LOD of the Bari2019 column of this row of Table 2; the R2 printed is 0.08 (Bari2019) and 0.10 (Mean). The stored values were not changed.')
for rid in ('EXB081472', 'EXB081474', 'EXB081476', 'EXB081477'):
    flag(rid, CPB, 'Checked against the paper (Marcotuli et al. 2025, Curr. Plant Biol. 42:100483, 30 Dec 2026): the stored marker name ("QTL),", "A,", "A", "on") and values are fragments of running text and of the Table 2 caption, '
         'not a marker, and no row of Table 2 (GPC and yellow index QTL) carries them. The record is not a trait locus of the paper and is kept only until the owner decides whether to remove it.')

# ---- Bogard et al. 2012 (Mol. Breed. 31:587-599), Table 4: meta-QTL clusters for grain protein concentration (GPC) and grain yield (GY); the stored PVE and LOD hold the number of QTL and the confidence interval
BOG = 'EX_10_1007_S11032_012_9817_5'
BOGX = 'The stored PVE and LOD are not a PVE and a LOD: they hold counts and the confidence interval of the meta-QTL of Table 4 ({d}); the paper reports no PVE for a meta-QTL. The stored values were not changed.'
add('EXB036666', BOG, 'Grain yield', 'grain yield (GY), meta-QTL MQTL2D_1', 'Table 4: MQTL2D_1 (2D, CI 8.8 cM, flanking markers FdGogat_2D; Ppd-D1) holds one QTL for GY and none for GPC',
    why='Table 4 lists no QTL for grain protein concentration in this meta-QTL (0 GPC, 1 GY, 0 both), so the class Grain quality is not supported', extra=BOGX.format(d='CI 8.8 cM'))
add('EXB036667', BOG, 'Grain yield', 'grain yield (GY), meta-QTL MQTL3A_1', 'Table 4: MQTL3A_1 (3A, CI 19.34 cM, flanking markers wPt-5125; gpw5016) holds one QTL for GY and none for GPC',
    why='Table 4 lists no QTL for grain protein concentration in this meta-QTL (0 GPC, 1 GY, 0 both), so the class Grain quality is not supported', extra=BOGX.format(d='CI 19.34 cM'))
add('EXB036668', BOG, 'Grain protein content', 'grain protein concentration (GPC), meta-QTL MQTL7B_1', 'Table 4: MQTL7B_1 (7B, CI 8.06 cM, flanking markers wPt-7934; wPt-1826) holds 5 GPC QTL, 2 GY QTL, 1 QTL for both',
    extra=BOGX.format(d='CI 8.06 cM'))
add('EXB036668', BOG, 'Grain yield', 'grain yield (GY), meta-QTL MQTL7B_1', 'Table 4: MQTL7B_1 holds 2 GY QTL besides the 5 GPC QTL', extra=BOGX.format(d='CI 8.06 cM'))
add('EXB036669', BOG, 'Grain protein content', 'grain protein concentration (GPC), meta-QTL MQTL7D', 'Table 4: MQTL7D (7D, CI 1.06 cM, flanking markers Vrn-D3; wPt-3727) holds 8 GPC QTL, 6 GY QTL, 6 QTL for both',
    extra=BOGX.format(d='6 QTL for both traits, 8 for GPC, CI 1.06 cM'))
add('EXB036669', BOG, 'Grain yield', 'grain yield (GY), meta-QTL MQTL7D', 'Table 4: MQTL7D holds 6 GY QTL besides the 8 GPC QTL', extra=BOGX.format(d='6 QTL for both traits, 8 for GPC, CI 1.06 cM'))

# ---- Lee et al. 2014 (Plant Biotechnol. Rep. 8:443-454): the two rows are QTL of earlier studies cited in the discussion
for rid, what in (('EXB084917', 'Xubc873-Xwmc179 and Xgwm265 on 2A, which the discussion cites as two QTL for SN of Huang et al. 2003 and Li et al. 2007'),
                  ('EXB084918', 'Xwmc505-Xwmc264 on 3A, which the discussion cites among QTL of Wang et al. 2009 and Zhang et al. 2012 near the yield QTL on 2A, without naming the trait')):
    flag(rid, 'EX_10_1007_S11816_014_0337_0', 'Checked against the paper (Lee et al. 2014, Plant Biotechnol. Rep. 8:443-454, 30 Dec 2026): the record is taken from the discussion, which compares the QTL of this study with earlier work: ' + what +
         '. It is a QTL of another study, not a locus found in this paper, and the text does not give one trait for the stored row, so no trait is assigned.')

# ---- Zhang et al. 2024 (Gene 910:148277): fine mapping of the leaf colour gene dv4 (delayed virescence 4) on 7DS
ZG = 'EX_10_1016_J_GENE_2024_148277'
add('EXB074240', ZG, 'Leaf colour', 'leaf colour (delayed virescence, gene dv4)', 'the paper maps dv4, which it calls a novel leaf colour gene, to a 1.46 Mb region of 7DS (13.95 to 16.78 Mb)',
    extra='The stored PVE (16.78) and LOD (13.95) are the physical limits of the dv4 interval in Mb, not a PVE and a LOD. The stored values were not changed.')
add('EXB074242', ZG, 'Leaf colour', 'leaf colour (delayed virescence, gene dv4)', 'Table 3 of the paper gives the segregation of the dv4 phenotype; dv4 is described as a leaf colour gene',
    extra='The stored PVE and LOD (26.0 each) are not a PVE and a LOD of a QTL: dv4 is mapped as a single recessive gene and the paper reports neither. The stored values were not changed.')

# ---- Nigro et al. 2017 (J. Cereal Sci. 75:25-34): Table 2 maps the genes of the hydroxycinnamic acid pathway, not trait loci
for rid in ('DX-08726', 'DX-08727', 'DX-08728', 'DX-08729', 'DX-08730', 'DX-08731', 'DX-08732', 'DX-08733', 'DX-08734', 'DX-08735', 'DX-08736', 'DX-08737', 'DX-08738', 'DX-08739'):
    flag(rid, 'DX_WB_B16_0756', 'Checked against the paper (Nigro et al. 2017, J. Cereal Sci. 75:25-34, 30 Dec 2026): Table 2 gives the chromosome location and map position of the SNPs inside the genes of the hydroxycinnamic acid pathway '
         '(PAL1, PAL2, C4H, C3H, COMT1, COMT2). It is a gene map, not an association table: the QTL for p-coumaric, ferulic and sinapic acid and total soluble phenolic compounds are in Table 4, and this SNP is not one of them. '
         'No trait is printed for the row, so none is assigned; the record is kept only until the owner decides whether to remove it.')

# ---- Lv et al. 2021 (J. Exp. Bot. 72:6247): Table 1 lists the 29 lipoxygenase genes; only those with a GWAS SNP nearby are tied to Lox activity
for rid in ('DX-07703', 'DX-07704', 'DX-07705', 'DX-07706', 'DX-07707', 'DX-07712', 'DX-07714', 'DX-07715', 'DX-07716', 'DX-07717', 'DX-07718', 'DX-07719', 'DX-07725', 'DX-07726', 'DX-07728'):
    flag(rid, 'DX_WB_B25_1185', 'Checked against the paper (Lv et al. 2021, J. Exp. Bot. 72:6247-6260, 30 Dec 2026): Table 1 lists the 29 Lpx genes found in common wheat; the verification method of this gene is "Annotation" only, '
         'with no GWAS SNP nearby, so the paper ties it to no trait. It is a member of the gene family, not a trait locus, and is kept only until the owner decides whether to remove it. '
         'The 14 genes with a GWAS SNP are in the class Lipoxygenase activity.')

# ---- Ji et al. 2021 (Sci. Rep. 11:8790): GWAS of flour whiteness (Table 3), flour L* (Table 4), a* (Table 5) and b* (Table 6) and dough sheet colour (Table 7)
JI = 'DX_WB_B28_1368'
add('DX-07769', JI, 'Flour whiteness', 'flour whiteness', 'Excalibur_c4709_576 is printed in Table 3 (flour whiteness, 2B, 99 cM, three environments) and in no other table of the paper',
    extra='The stored chromosome (1A) disagrees with the paper, which prints Excalibur_c4709_576 on 2B (99 cM). The stored chromosome was not changed.')
add('DX-07773', JI, 'Flour whiteness', 'flour whiteness', 'candidate gene (TraesCS2B01G243700) of Excalibur_c4709_576 on 2B; this marker is printed in Table 3 (flour whiteness) and in no other table of the paper')
add('DX-07770', JI, 'Flour whiteness', 'flour whiteness', 'BS00000020_51 (5D, 103 cM) is printed in Table 3 (flour whiteness, R2 up to 15.95%), Table 4 (flour L*) and Table 6 (flour b*); the paper states it is associated with all three')
add('DX-07770', JI, 'Flour lightness (L*)', 'flour brightness index (L* value)', 'BS00000020_51 (5D, 103 cM) is printed in Table 4 (R2 up to 12.28%)')
add('DX-07770', JI, 'Flour yellowness (b*)', 'flour yellowness index (b* value)', 'BS00000020_51 (5D) is printed in Table 6, and the text says it is associated with flour whiteness and the L* and b* values')
add('DX-07772', JI, 'Flour whiteness', 'flour whiteness', 'candidate gene TraesCS5D01G004300 (Pin-b) of BS00000020_51, the marker with the highest R2 in Table 3 (flour whiteness); the paper also ties the marker to flour L* and b*')
add('DX-07772', JI, 'Flour lightness (L*)', 'flour brightness index (L* value)', 'candidate gene of BS00000020_51, which is printed in Table 4 (flour L*)')
add('DX-07772', JI, 'Flour yellowness (b*)', 'flour yellowness index (b* value)', 'candidate gene of BS00000020_51, which is printed in Table 6 (flour b*)')
add('DX-07776', JI, 'Flour yellowness (b*)', 'flour yellowness index (b* value)', 'candidate gene TraesCS6A01G241200 of the marker TA005690-1190 (6A, 79 cM), which is printed in Table 6 (flour b*) and in no other table')
flag('DX-07771', JI, 'Checked against the paper (Ji et al. 2021, Sci. Rep. 11:8790, 30 Dec 2026): BS00000020_51 is printed only on 5D (103 cM), in Tables 3, 4 and 6; the paper does not place it on 6A, so the stored chromosome (6A) does not agree with the paper. '
     'The record repeats the 5D marker (DX-07770); no trait is assigned until the owner decides whether to remove it.')
flag('DX-07775', JI, 'Checked against the paper (Ji et al. 2021, Sci. Rep. 11:8790, 30 Dec 2026): TraesCS5A01G003800 is the candidate gene of BS00099534_51 (5A, 17 cM), which Table 7 prints in the L*, a* and b* blocks of dough sheet colour (fresh and dry dough sheets). '
     'The atlas has no class for dough sheet colour and the paper names no single trait for the gene, so no trait is assigned.')

# ---- Li et al. 2026 (Theor. Appl. Genet.), Table 2 (stable or major QTL) and Table 3 (QTL clusters for two traits): GPC, WGC, GH, TW, ZSV in the Taichung29/MM902 RIL population
LI = 'DX_WB_B31_1483'
LIX = 'The extraction keeps the first characters of the marker names only ({m}); the left and right markers of the QTL interval printed in the paper are {m2}.'
add('DX-08158', LI, 'Grain hardness', 'grain hardness (GH), QGHtm.swust-1BS', 'Table 2: 1BS, AX-109913678 to AX-110041309 (LOD 3.69 and 2.90, PVE 3.95 and 3.70)', extra=LIX.format(m='AX-109 - AX-110', m2='AX-109913678 and AX-110041309'))
add('DX-08162', LI, 'Grain hardness', 'grain hardness (GH), QGHtm.swust-2BL', 'Table 2: 2BL, AX-111502586 to AX-110928542', extra=LIX.format(m='AX-111 - AX-110', m2='AX-111502586 and AX-110928542'))
add('DX-08164', LI, 'Grain hardness', 'grain hardness (GH), QGHtm.swust-5DL', 'Table 2: 5DL, AX-109459390 to AX-111481379', extra=LIX.format(m='AX-109 - AX-111', m2='AX-109459390 and AX-111481379'))
add('DX-08167', LI, 'Grain hardness', 'grain hardness (GH), QGHtm.swust-6DL', 'Table 2: 6DL, AX-109035604 to AX-109077353', extra=LIX.format(m='AX-109 - AX-109', m2='AX-109035604 and AX-109077353'))
add('DX-08169', LI, 'Wet gluten content', 'wet gluten content (WGC), QWGCtm.swust-2DL', 'Table 2: 2DL, AX-110072786 to AX-111956072 (LOD 8.91, PVE 23.13); the same interval carries QGHtm.swust-2DL', extra=LIX.format(m='AX-110 - AX-111', m2='AX-110072786 and AX-111956072'))
add('DX-08169', LI, 'Grain hardness', 'grain hardness (GH), QGHtm.swust-2DL', 'Table 2: 2DL, AX-110072786 to AX-111956072 (LOD 13.65, PVE 29.70)', extra=LIX.format(m='AX-110 - AX-111', m2='AX-110072786 and AX-111956072'))
add('DX-08181', LI, 'Test weight', 'test weight (TW), QTWtm.swust-4AS', 'Table 2: 4AS, AX-111272311 to AX-110541026', extra=LIX.format(m='AX-111 - AX-110', m2='AX-111272311 and AX-110541026'))
add('DX-08195', LI, 'Sedimentation value', 'Zeleny sedimentation value (ZSV), QZStm.swust-2DL', 'Table 2: 2DL, AX-111956072 to AX-111707760 (LOD 10.91, PVE 30.28)', extra=LIX.format(m='AX-111 - AX-111', m2='AX-111956072 and AX-111707760'))
add('DX-08201', LI, 'Wet gluten content', 'wet gluten content (WGC), QWGCtm.swust-2DL', 'Table 3, cluster 1 (2D, AX-110072786-AX-111956072, 34,428,838-37,041,235 bp): QWGCtm.swust-2DL and QGHtm.swust-2DL')
add('DX-08201', LI, 'Grain hardness', 'grain hardness (GH), QGHtm.swust-2DL', 'Table 3, cluster 1 (2D): QWGCtm.swust-2DL and QGHtm.swust-2DL')
add('DX-08202', LI, 'Grain hardness', 'grain hardness (GH), QGHtm.swust-5DL', 'Table 3, cluster 3 (5D, AX-109459390-AX-111481379, 459,210,485-495,064,805 bp): QGHtm.swust-5DL and QTWtm.swust-5DL.1')
add('DX-08202', LI, 'Test weight', 'test weight (TW), QTWtm.swust-5DL.1', 'Table 3, cluster 3 (5D): QGHtm.swust-5DL and QTWtm.swust-5DL.1')

# ---- Zhang et al. 2026 (BMC Genomics 27:606): QTN for dough rheological properties; AX-108882010 on 7D is printed in Table 2 for DWA and in Table 3 for DST
ZH = 'DX_WB_B5_0222'
add('DX-07100', ZH, 'Dough water absorption', 'dough water absorption (DWA)', 'Table 2: AX-108882010, 7D, 63,482,016 bp, LOD 4.54-8.28, R2 7.05-12.37% (environments E4, E3); the paper calls it a major QTN',
    extra='The extraction keeps only the first characters of the marker name (AX-108); the marker printed in Table 2 is AX-108882010.')
add('DX-07100', ZH, 'Dough stability time', 'dough stability time (DST)', 'Table 3 (pleiotropic loci): AX-108882010, 7D, 63,482,016 bp is associated with DST_BLUP, DWA_E4 and DWA_E3')

# ---- Rahim et al. 2022 (Plant Sci. 325:111452): Table 6, flanking genes of the SNP S7B_251566533, trait ALcGTp and ALcGTc
RH = 'DX_WB_B15_0724'
add('DX-08671', RH, 'Amylose\u2013lipid complex gelatinization peak temperature', 'amylose-lipid complex gelatinization peak temperature (ALcGTp)', 'Table 6: gene TraesCS7B02G170900 flanks SNP S7B_251566533 (251,566,533 bp, 2018-2019), trait ALcGTp, ALcGTc')
add('DX-08671', RH, 'Amylose\u2013lipid complex gelatinization conclusion temperature', 'amylose-lipid complex gelatinization conclusive temperature (ALcGTc)', 'Table 6: the same row of S7B_251566533 prints ALcGTc besides ALcGTp')


# ---- the last single-record papers (30 Dec 2026): each paper was read; a trait is assigned only where the paper prints it for that locus, else the record is flagged
# Tian et al. 2024 (Plant Genome 10.1002/tpg2.20514): Table 3 prints 7D_625368658 (p 5.08E-05) in the damaged starch (DS) block; the Discussion calls it a new locus of DS
add('EXB081511', 'EX_10_1002_TPG2_20514', 'Damaged starch content', 'damaged starch (DS)', 'Table 3: marker 7D_625368658 is listed for DS (p 5.08E-05, the stored value); the Discussion says it "may be a new locus of DS"')
# Chen et al. 2017 (J. Genet. 96:177): Table 4, MTS = maximum tillering in spring (mean of five plants per plot)
add('EXB085508', 'EX_10_1007_S12041_016_0731_1', 'Maximum tiller number in spring', 'maximum tillering in spring (MTS)', 'Table 4: Kukri_c47259_416, 2B, 114 cM, trait MTS (p 4.65E-07 in E2 and 8.33E-06 in E3, R2 8.24 and 5.82%)',
    why='Table 4 prints this marker for MTS, not for a grain quality trait')
# Chen et al. 2020 (Plant Biotechnol. J. 18:1722): the text prints flour yellowness (Fb) for the SNP Excalibur_rep_c92684_578 (3.39 Mb on 7D)
add('EXB085505', 'EX_10_1111_PBI_13335', 'Flour yellowness (b*)', 'flour yellowness (Fb)', 'text of the Results: flour yellowness (Fb) is associated with the SNP Excalibur_rep_c92684_578 at 3.39 Mb on 7D',
    extra='The paper writes the trait as flour yellowness (Fb) and does not spell Fb out as the b* value; it is placed in the class Flour yellowness (b*).')
# Alsaleh 2023 (Turk. J. Agric. Food Sci. Technol. 11:1148): Table 5 lists markers associated with arsenic content (MLM Q+K)
add('EXB061899', 'EX_10_24925_TURJAF_V11I6_1148_1160_6088', 'Grain arsenic (As)', 'arsenic (As) content of the grain', 'Table 5: wmc262-bp236, 4A, P 1.11E-05, marker R2 0.17; the text says the markers were associated with accumulated grain As content',
    extra='The stored record has no PVE; Table 5 prints marker R2 0.17. The second marker of Table 5, wmc517-bp224 (7B, P 4.11E-04, R2 0.11), is not in the atlas.')
# Ain et al. 2015 (Front. Plant Sci. 6:743): Table 3 row 5, IAAV1930 on 1AL, trait SN_2013 (SN = spike number per m2)
add('EXB083189', 'EX_10_3389_FPLS_2015_00743', 'Spike number per unit area', 'spike number (SN, spikes per m2)', 'Table 3, row 5: IAAV1930, 1AL, 104.35 cM, trait SN_2013, 4.17 (the stored value)',
    why='the stored trait text ("Family protein") is the annotation of the row above; Table 3 prints SN_2013 for IAAV1930',
    extra='The table footnote spells SN out as "Spike density" while the Methods and Table 1 define SN as spike number per m2; the Methods definition is used.')
# Valladares Garcia et al. 2023 (Front. Plant Sci. 14:1253385): Appendix A, QTL of earlier studies on kernel traits; WL = width-to-length ratio
add('EXB079549', 'EX_10_3389_FPLS_2023_1253385', 'Grain width-to-length ratio', 'width-to-length ratio (WLR)', 'Appendix A row: Sun et al. 2020, worldwide collection, trait WLR, 6B, BE404912_6_B_Y_488 (352.3 Mbp, footnote d); the paper defines WL as width-to-length ratio')
# Sandhu et al. 2021 (Front. Plant Sci. 12:738710): Table 3 prints the treatment and the traits of each MTA (FRW fresh root weight, DRW dry root weight, DSW dry shoot weight)
add('EXB028697', 'EX_10_3389_FPLS_2021_738710', 'Root fresh weight', 'fresh root weight (FRW), N60', 'Table 3: AX-94474729, 2D, 584,545,802 bp, N60 (FRW, DRW), p 1.82E-06, R2 0.13, FDR 0.001',
    why='the stored trait text belongs to the gene annotation columns; Table 3 prints FRW and DRW for this SNP')
add('EXB028697', 'EX_10_3389_FPLS_2021_738710', 'Root dry weight', 'dry root weight (DRW), N60', 'Table 3: the same row of AX-94474729 prints DRW besides FRW (N60)')
add('EXB028699', 'EX_10_3389_FPLS_2021_738710', 'Shoot dry weight', 'dry shoot weight (DSW), N0', 'Table 3: AX-94829391, 2D, 601,212,171 bp, N0 (DSW); N60 (DRW), p 1.84E-06, R2 0.128, FDR 0.001',
    why='the stored trait text ("Superfamily protein") belongs to the gene annotation columns; Table 3 prints DSW (N0) and DRW (N60) for this SNP')
add('EXB028699', 'EX_10_3389_FPLS_2021_738710', 'Root dry weight', 'dry root weight (DRW), N60', 'Table 3: the same row of AX-94829391 prints DRW under N60 besides DSW under N0')
# Penning et al. 2024 (Agriculture 14:2317): Table 5, QTN in common with other studies; the stored PVE (10, 12) is the reference number of the last column
PEN = 'EX_10_3390_AGRICULTURE14122317'
PENX = 'The stored value ({v}) is the reference number printed in the last-but-one column of Table 5, not a PVE; the paper gives no PVE for this QTN. The stored value was not changed.'
add('EXB081515', PEN, 'Sodium carbonate solvent retention capacity', 'sodium carbonate SRC', 'Table 5: 1B, 653 MBP, 118 cM, Z score p 4.57E-06 (stored value), raw p 1.23E-08, reference 10', extra=PENX.format(v='10'))
add('EXB081526', PEN, 'Sodium carbonate solvent retention capacity', 'sodium carbonate SRC', 'Table 5: 6B, 576 MBP, 71.8 cM, BLUP p 8.15E-06 (stored value), Z score 2.07E-08, raw 6.93E-07, reference 12', extra=PENX.format(v='12'))

# flags: the paper was read and prints no trait for the record, or the record is not a locus of the paper
flag('EXB084826', 'EX_10_1002_AGG2_70299', 'Checked against the paper (Berta et al. 2026, doi 10.1002/agg2.70299, 30 Dec 2026): S7B_693925926 (7B, 693,925,926 bp, gene TraesCS7B03G0270800) appears only in Table 5, the list of stable QTNs with candidate genes, which prints no trait; Table 4, which gives the trait of each QTN, does not list it. The paper studies yield related traits, not grain or flour quality. Class not changed.')
flag('EXB084654', 'EX_10_1002_JSF2_192', 'Checked against the paper (Emebiri and Hildebrand 2024, doi 10.1002/jsf2.192, 30 Dec 2026): this record has no marker and its trait text is a fragment of the Discussion. The only QTL on 6B in Table 2 is the hectolitre mass (test weight) QTL at wsnp_Ex_rep_c68915_67808523, which the atlas already holds as EXB084644, so this record duplicates it. Class not changed.')
flag('EXB087035', 'EX_10_1002_TPG2_20492', 'Checked against the paper (Yang et al. 2024, Plant Genome 10.1002/tpg2.20492, 30 Dec 2026): TaSL1 (159.4-167.2 Mb on 7A, a spike length regulatory QTL that also affects kernel length) is cited in the Discussion from Wei et al. (2022); it is not a locus found in this paper. Class not changed.')
flag('EXB063714', 'EX_10_1007_S10709_009_9351_5', 'Checked against the paper (Yao et al. 2009, Genetica 137:67-75, 30 Dec 2026): the marker "tromeric" is the end of the word centromeric (LD block in the centromeric region of 5A); Table 2 has no such marker and the paper reports no grain quality trait. The traits of Table 2 (spike length, spikelets per spike, grains per spike, plant height, thousand kernel weight) are held in the other records of this paper. Class not changed.')
flag('EXB038867', 'EX_10_1007_S11033_022_08036_2', 'Checked against the paper (Naeem et al. 2022 preprint, review of GWAS in wheat and rice, 30 Dec 2026): Table 2 lists published GWAS studies (population, sample size, markers, traits, reference); it holds no locus, and "quality" is a word from that table. Class not changed.')
flag('EXB081642', 'EX_10_1038_S41598_022_22607_0', 'Checked against the paper (Rabieyan et al. 2022, doi 10.1038/s41598-022-22607-0, 30 Dec 2026): the table row of rs52301 gives chromosome 7A (not the stored 4A) and the grain shape traits Perim.2, MinR, Area.2, ArBBox.2 and others, with gene TraesCS7A02G015000; "Protein binding" is the gene function column of the row below. The stored PVE (9.0) does not match a printed value. Class not changed.')
flag('EXB061805', 'EX_10_1038_S41598_024_66903_3', 'Checked against the paper (Mazumder et al. 2024, Sci. Rep. 14:16351, 30 Dec 2026): the name is cut to QCTTS.iari- and the record has no marker or value. The paper lists three QTN on 5B under CTTS (QCTTS.iari-5BL_RC, -5BL_TC and -5BL_GB, for RC, TC and GB), so the trait cannot be told apart. Class not changed.')
flag('EXB080796', 'EX_10_1139_G2012_028', 'Checked against the paper (Gadaleta et al. 2012, doi 10.1139/g2012-028, 30 Dec 2026): the paper builds the deletion map and the genetic map of chromosomes 5A and 5B and reports no QTL or trait; "mosome" is the end of the word chromosome. Class not changed.')
flag('EXB076878', 'EX_10_1186_S12870_024_05005_8', 'Checked against the paper (Wang et al. 2024, doi 10.1186/s12870-024-05005-8, 30 Dec 2026): the trait text is a fragment of the sentence on the total length of the genetic maps (15185.63 cM) and "mosomes" is the end of the word chromosomes; it is not a locus. Class not changed.')
flag('EXB081539', 'EX_10_1371_JOURNAL_PONE_0166577', 'Checked against the paper (Giraldo et al. 2016, PLoS One 11:e0166577, 30 Dec 2026): the marker "on" is a word fragment; the only 6B entry of Table 4 is wPt-1830 (6BS, seed colour, chi-square 9.83 in dicoccon), which does not match the stored value 7.0. Class not changed.')
flag('EXB030788', 'EX_10_2135_CROPSCI2001_4141275X', 'Checked against the paper (Campbell et al. 2001, Crop Sci. 41:1275, 30 Dec 2026): the trait text is a sentence of the Discussion ("Higher protein than NY18 in all environments") and no row of Table 1 has LOD 5.0 and R2 6; the three flour protein QTL on 2B are already held as EXB030780 to EXB030782. Class not changed.')
flag('EXB081531', 'EX_10_3389_FPLS_2018_01136', 'Checked against the paper (Zhai et al. 2018, Front. Plant Sci. 9:1136, 30 Dec 2026): "D1a" is the allele Pinb-D1a and 7.67 is the mean b* value of the lines carrying it (7.67 +/- 1.70); it is a text fragment, not a locus. Class not changed.')
flag('EXB075930', 'EX_10_3389_FPLS_2020_611605', 'Checked against the paper (Zhou et al. 2021, Front. Plant Sci. 11:611605, 30 Dec 2026): 1DS is a QTL cluster (cluster 1DS.1, Whaas14778-Whaas14846, 5.2-8.3 Mb) that Table 2 ties to six GlutoPeak parameters at once (PMT, AM, A1, A2, A3, A4); the record stores no single trait and is kept as a multi-trait cluster. Class not changed.')
flag('EXB078657', 'EX_10_3389_FPLS_2022_1019012', 'Checked against the paper (Yang et al. 2022, Front. Plant Sci. 13:1019012, 30 Dec 2026): QSg.sau-6A.2 is a stay-green QTL reported by Ren et al. (2022) and cited in the Introduction; it is not a locus found in this paper. Class not changed.')
flag('EXB074280', 'EX_10_3389_FPLS_2023_1173861', 'Checked against the paper (Tang et al. 2023, Front. Plant Sci. 14:1173861, 30 Dec 2026): QDek.Caas-4AL is a QTL for the defective kernel (Dek) grain phenotype reported by Fu et al. (2019) and cited in the Introduction; it is not a locus found in this paper. Class not changed.')
flag('EXB012843', 'EX_10_3389_FPLS_2023_1189887', 'Checked against the paper (Guo et al. 2023, Front. Plant Sci. 14:1189887, 30 Dec 2026): the record is made from the Discussion sentence on 69 candidate genes (39 related to GMP content and GPC, involving 11 chromosomes, 22 genes on 3A and 3B); the stored PVE 22 and LOD 11 are those numbers. It is not a locus. Class not changed.')
flag('EXB012828', 'EX_10_3389_FPLS_2023_1189887', 'Checked against the paper (Guo et al. 2023, Front. Plant Sci. 14:1189887, 30 Dec 2026): the record is made from a sentence on a locus on 6A found from 14 DAA to 28 DAA in E2; the stored PVE 28 and LOD 14 are those day numbers. It is not a locus. Class not changed.')
for rid, hs, tr in (('SX-03429', 'qhotspot4 on 1B', 'CWT, DOE, FIRM, GPC, GS, MIXO and SV'), ('SX-03446', 'qhotspot21 on 2B', 'GPC, PPO and TW'), ('SX-03513', 'qhotspot88 on 7B', 'b*, CWT, FIRM, GPC, GW and SV')):
    flag(rid, 'SX_021', f'Checked against the paper (Marcotuli et al. 2022, Front. Genet. 13:982418, 30 Dec 2026): {hs} is a meta-QTL hotspot that groups the QTL of several traits ({tr}); it is one record for a multi-trait hotspot, not a locus for one trait, so it is kept in Grain quality and not split. Class not changed.')
