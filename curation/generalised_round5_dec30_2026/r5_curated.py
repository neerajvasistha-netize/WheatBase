"""Round 5 (30 Dec 2026): per-paper trait codes read by hand from the papers downloaded on 30 Dec 2026, for records still sitting in one of the five umbrella classes
(Other agronomic traits, Yield components (trait not stated), Grain quality, Spike and grain traits (trait not stated), Grain number (unit not stated)). Same format as ../generalised_round4_dec29_2026/r4_curated.py.
CODES[source][code] = (atlas class, paper wording); the lookup is case-insensitive. Codes are per paper, never global. QUOTES[source] lists strings that must occur in the paper text
(whitespace and case ignored): they are the definitions of the codes, checked again by verify_r5.py before anything is written. NEWC = new one-trait classes -> section.
SHEET_TRAITS[source][sheet name] = (atlas class, trait) for supplementary sheets whose title names exactly one trait (same use as in r3_curated.py)."""
CODES = {}; QUOTES = {}; NEWC = {}; NAME_RULES = {}; SHEET_TRAITS = {}; BLOCKS = {}
def put(src, mapping, quotes=()):
    CODES.setdefault(src, {}).update(mapping); QUOTES.setdefault(src, []).extend(quotes)
def new(section, *names):
    for n in names: NEWC[n] = section

def block(src, start, labels, mode='carry', end=None, maxlines=300, how='trait named in the table block', redo=(), quotes=(), colsplit=None, chrcheck=True, pairs=False, pvecheck=False, byvalue=None, skip=()):
    """BLOCKS[src]: a table of the paper whose rows are grouped under trait labels. start = regex of the caption line; labels = [(regex of the trait label as printed, atlas class, trait wording)];
    mode 'carry': the label stands at the head of the block and holds for the rows below it; mode 'row': the label is printed in the row itself. redo = earlier classes that this table corrects."""
    BLOCKS.setdefault(src, []).append(dict(start=start, labels=labels, mode=mode, end=end, maxlines=maxlines, how=how, redo=set(redo), colsplit=colsplit, chrcheck=chrcheck, pairs=pairs, pvecheck=pvecheck, byvalue=byvalue, skip=set(skip))); QUOTES.setdefault(src, []).extend(quotes)

# --- Li et al. 2022 (Plant Mol Biol Rep 40): Chinese white noodle (CWN) texture; Tables 2-5 group the SNP rows under the trait printed in the Trait column
new('Quality', 'Chinese white noodle springiness', 'Chinese white noodle adhesiveness', 'Chinese white noodle chewiness', 'Chinese white noodle cohesiveness', 'Chinese white noodle gumminess',
    'Chinese white noodle hardness', 'Chinese white noodle resilience', 'Chinese white noodle sensory firmness', 'Dried noodle breaking strength', 'Cooked noodle tensile peak force', 'Cooked noodle tensile travel')
_li = 'DX_WB_B30_1473'
block(_li, r'^Table 2\s+SNP markers', [(r'(?<![A-Za-z])Springiness', 'Chinese white noodle springiness', 'Springiness'), (r'(?<![A-Za-z])Adhesiveness', 'Chinese white noodle adhesiveness', 'Adhesiveness'),
      (r'(?<![A-Za-z])Chewiness', 'Chinese white noodle chewiness', 'Chewiness'), (r'(?<![A-Za-z])Cohesiveness', 'Chinese white noodle cohesiveness', 'Cohesiveness'),
      (r'(?<![A-Za-z])Gumminess', 'Chinese white noodle gumminess', 'Gumminess'), (r'(?<![A-Za-z])Hardness', 'Chinese white noodle hardness', 'Hardness'),
      (r'(?<![A-Za-z])Resilience', 'Chinese white noodle resilience', 'Resilience')], end=r'were same as Table 1', redo=('Grain hardness',))
block(_li, r'^Table 3\s+SNP markers', [(r'(?<![A-Za-z])Breaking', 'Dried noodle breaking strength', 'Breaking strength (g)')], end=r'were same as Table 1')
block(_li, r'^Table 4\s+SNP markers', [(r'Travel \(mm\)', 'Cooked noodle tensile travel', 'Travel (mm)'), (r'Peak force\(g\)', 'Cooked noodle tensile peak force', 'Peak force (g)')], end=r'were same as Table 1')
block(_li, r'^Table 5\s+SNP markers', [(r'(?<![A-Za-z])Firmness', 'Chinese white noodle sensory firmness', 'Firmness')], end=r'were same as Table 1|^\s*Fig\. 4', redo=('Pasta cooked firmness',))

# earlier classes that a table of round 5 corrects (records of rounds 3/4 whose class does not fit the trait the paper names)
CORRECT_WHY = {'Grain hardness': 'the Hardness of this paper is the texture-profile hardness of cooked Chinese white noodles, not the hardness of the wheat kernel',
               'Pasta cooked firmness': 'this paper scores Chinese white noodles (sensory firmness), not pasta'}

# --- Godoy et al. 2018 (Crop Sci 58): Table 4 groups the SNP rows under the trait code of its first column; the codes are defined in the footnote of the table
_go = 'DX_WB_B26_1266'
block(_go, r'^\s*Table 4\. Significant \(p', [
    (r'^\s*HDD\b', 'Days to heading', 'HDD, days to heading'), (r'^\s*FWD\b', 'Days to flowering', 'FWD, days to flowering'), (r'^\s*GFD\b', 'Grain filling period', 'GFD, grain-filling duration'),
    (r'^\s*MAT\b', 'Days to maturity', 'MAT, days to maturity'), (r'^\s*PHT\b', 'Plant height', 'PHT, plant height'), (r'^\s*PDL\b', 'Peduncle length', 'PDL, peduncle length'),
    (r'^\s*SSD\b', 'Stem solidness', 'SSD, stem solidness'), (r'^\s*SPL\b', 'Spike length', 'SPL, spike length'), (r'^\s*SKD\b', 'Spikelet number per spike', 'SKD, spikelets per head'),
    (r'^\s*KPS\b', 'Grain number per spike', 'KPS, kernels per spike'), (r'^\s*TKW\b', 'Thousand grain weight', 'TKW, thousand-kernel weight'), (r'^\s*TWT\b', 'Test weight', 'TWT, test weight'),
    (r'^\s*WGP\b', 'Grain protein content', 'WGP, whole-grain protein'), (r'^\s*SDS\b', 'Sedimentation value', 'SDS, sodium dodecyl sulfate sedimentation'), (r'^\s*HIN\b', 'Harvest index', 'HIN, harvest index'),
    (r'^\s*GNY\b', 'Grain yield', 'GNY, grain yield')], end=r'^\s*† HDD, days to heading',
    quotes=['HDD, days to heading; FWD, days to flowering; GFD, grain-filling duration; MAT, days to maturity; PHT, plant height; PDL, peduncle length; SSD, stem solidness; SPL,',
            'spike length; SKD, spikelets per head; KPS, kernels per spike; TKW, thousand-kernel weight; TWT, test weight; WGP, whole-grain protein; SDS, sodium dodecyl sulfate',
            'sedimentation; HIN, harvest index; GNY, grain yield'])

# --- DX_WB_B32_1531 (Plant Mol Biol Rep 44:35, 2026): kernel traits under water shortage / well-watered conditions; Tables 3 and 4 hold two or three column groups, each headed by the trait code of its block
_kw = 'DX_WB_B32_1531'
_kwl = [(r'^\s*GWS(?=\s|$)', 'Grain weight per spike', 'GWS, grain weight per spike'), (r'^\s*TKW(?=\s|$)', 'Thousand grain weight', 'TKW, thousand-kernel weight'), (r'^\s*GL/GW(?=\s|$)', 'Grain length to width ratio', 'GL/GW, grain length/grain width'),
        (r'^\s*GL(?=\s|$)', 'Grain length', 'GL, grain length'), (r'^\s*GW(?=\s|$)', 'Grain width', 'GW, grain width')]
_kwq = ['GWS grain weight per spike, TKW thousand-kernel weight, GL grain length, GW grain width, GL/GW grain length/grain width']
block(_kw, r'^\s*Table 3\s+A compilation', _kwl, end=r'^\s*Chr chromosome, Pos position', colsplit=r'Trait/SNP', quotes=_kwq)
block(_kw, r'^\s*Table 4\s+List of significant', _kwl, end=r'^\s*Chr chromosome, Pos position', colsplit=r'Trait/SNP', quotes=_kwq)

new('Grain', 'Grain length to width ratio')

# --- Yu et al. 2022 (Cereal Res Commun 51): internode diameters ID-1 ... ID-5 of the KJ-RIL population; the abbreviation list of the paper defines them; Table 3 lists the QTL under the trait code
new('Agronomic', 'First internode diameter (peduncle)', 'Second internode diameter', 'Third internode diameter', 'Fourth internode diameter', 'Fifth internode diameter')
block('DX_WB_B38_1859', r'^\s*Table 3\s+Putative additive QTLs', [
    (r'^\s*ID-1\b', 'First internode diameter (peduncle)', 'ID-1, the first internode diameter (peduncle)'), (r'^\s*ID-2\b', 'Second internode diameter', 'ID-2, the second internode diameter'),
    (r'^\s*ID-3\b', 'Third internode diameter', 'ID-3, the third internode diameter'), (r'^\s*ID-4\b', 'Fourth internode diameter', 'ID-4, the fourth internode diameter'),
    (r'^\s*ID-5\b', 'Fifth internode diameter', 'ID-5, the fifth internode diameter')], end=r'^\s*(a|\xa0)?\s*QTL name|^\s*Fig\.|^\s*Table 4', pairs=True,
    quotes=['ID-1	The first internode diameter (peduncle)', 'ID-2	The second internode diameter', 'ID-3	The third internode diameter', 'ID-4	The fourth internode diameter', 'ID-5	The fifth internode diameter'])

# --- Sierra-Gonzalez et al. 2026 (Euphytica 222, 100): dry-matter partitioning at GS65 + 7 d in the HIBAP I panel; Table 2 groups the MTAs under the trait code printed in its Traits column; the footnote of the table defines the codes
new('Agronomic', 'Lamina dry weight per shoot', 'Spike dry weight per shoot', 'Stem dry weight per shoot', 'Spike dry matter per unit area', 'Lamina partitioning index', 'Spike partitioning index', 'Stem partitioning index',
    'Green area per shoot', 'Stem internode 3 length')
_nb = r'(?<![A-Za-z0-9])'; _na = r'(?![A-Za-z0-9])'
block('DX_WB_B35_1715', r'^\s*Table 2\s+Summary of the marker', [
    (_nb + 'DTA' + _na, 'Days to anthesis', 'DTA: Days from emergence to anthesis'), (_nb + r'DM Lam' + _na, 'Lamina dry weight per shoot', 'DM Lam: Dry weight lamina'),
    (_nb + r'DM Spk' + _na, 'Spike dry weight per shoot', 'DM Spk: Dry weight spike'), (_nb + r'DM Ste' + _na, 'Stem dry weight per shoot', 'DM Ste: Dry weight stem'),
    (_nb + 'DMSpkgm' + _na, 'Spike dry matter per unit area', 'DMSpkgm: Spike DM per unit area'), (_nb + 'LamPI' + _na, 'Lamina partitioning index', 'LamPI: Lamina Partitioning Index'),
    (_nb + 'StePI' + _na, 'Stem partitioning index', 'StePI: Stem Partitioning Index'), (_nb + 'SPI' + _na, 'Spike partitioning index', 'SPI: Spike Partitioning Index'),
    (_nb + 'Spklspk' + _na, 'Spikelet number per spike', 'Spklspk: Spikelets per spike'), (_nb + 'GA' + _na, 'Green area per shoot', 'GA: Green Area'), (_nb + 'PH' + _na, 'Plant height', 'PH: Plant Height'),
    (_nb + 'LnAwns' + _na, 'Awn length', 'LnAwns: Length awns'), (_nb + 'LnSpk' + _na, 'Spike length', 'LnSpk (LSpk: Length Spike)'), (_nb + 'LnPed' + _na, 'Peduncle length', 'LnPed: Length peduncle'),
    (_nb + 'LnInt3' + _na, 'Stem internode 3 length', 'LnInt3: Length internode 3'), (_nb + 'FE' + _na, 'Fruiting efficiency', 'FE: Fruiting Efficiency')],
    end=r'^\s*A \+ 7: Anthesis \+ 7 days; DTA', maxlines=200,
    quotes=['DTA: Days from emergence to anthesis; DM Lam: Dry weight lamina; LamPI: Lamina Partitioning Index; DM Spk: Dry weight spike; SPI: Spike',
            'Partitioning Index; DM Ste: Dry weight stem; StePI: Stem Partitioning Index; DMSpkgm: Spike DM per unit area; Spklspk: Spikelets per spike; GA: Green Area; PH: Plant',
            'Height; LnAwns: Length awns; LnPed: Length peduncle; LnInt3: Length internode 3; FE: Fruiting Efficiency', 'LSpk: Length Spike'])

# --- Euphytica 216:151 (2020), starch and amylose-lipid complex gelatinization (DSC) in wheat varieties: Table 1 groups the SSR markers under a section (I starch, II amylose-lipid complex) and a letter heading (a onset ... e enthalpy);
# the QTL name of each row starts with the code of its trait (SGTo/p/c/r/e, ALCGTo/p/c/r/e). A row whose own code disagrees with the heading is not used (listed in blocks_label_disagree_r5.csv).
def _gel(prefix):
    return [(r'^\s*\(a\) Onset', prefix + ' onset temperature', 'Onset temperature (a)', r'\b' + {'Starch gelatinization': 'SGTo', 'Amylose\u2013lipid complex gelatinization': 'ALCGTo'}[prefix] + r'\.'),
            (r'^\s*\(b\) Peak', prefix + ' peak temperature', 'Peak temperature (b)', r'\b' + {'Starch gelatinization': 'SGTp', 'Amylose\u2013lipid complex gelatinization': 'ALCGTp'}[prefix] + r'\.'),
            (r'^\s*\(c\) Conclusion', prefix + ' conclusion temperature', 'Conclusion temperature (c)', r'\b' + {'Starch gelatinization': 'SGTc', 'Amylose\u2013lipid complex gelatinization': 'ALCGTc'}[prefix] + r'\.'),
            (r'^\s*\(d\) Range', prefix + ' temperature range', 'Range temperature (d)', r'\b' + {'Starch gelatinization': 'SGTr', 'Amylose\u2013lipid complex gelatinization': 'ALCGTr'}[prefix] + r'\.'),
            (r'^\s*\(e\) Enthalpy', prefix + ' enthalpy', 'Enthalpy (e)', r'\b' + {'Starch gelatinization': 'SGTe', 'Amylose\u2013lipid complex gelatinization': 'ALCGTe'}[prefix] + r'\.')]
block('EX_10_1007_S10681_020_02688_6', r'^\s*I\. Starch gelatinization', _gel('Starch gelatinization'), end=r'^\s*II\. Amylose', pvecheck=True, maxlines=80, how='trait named in the table block (section I)')
block('EX_10_1007_S10681_020_02688_6', r'^\s*II\. Amylose.*complex gelatinization', _gel('Amylose\u2013lipid complex gelatinization'), end=r'^Marker identification was done', pvecheck=True, maxlines=80, how='trait named in the table block (section II)')

# --- Crop Science 58 (2018), GWAS of grain yield and yield components under three water regimes (wheat landraces/cultivars, IWA SNPs): Table 4 prints the trait code at the head of each group of rows, the footnote defines the codes.
# Only the left part of Table 4 (marker, chromosome, position) is read; the rows of the later rotated table whose IWA names stand in separate columns are not readable and stay unchanged.
block('DX_WB_B23_1093', r'^\s*Table 4\. Marker-trait associations', [
    (r'^\s*GY\s+[1-7][ABD]\s+(?=IWA)', 'Grain yield', 'GY, grain yield'), (r'^\s*GNS\s+[1-7][ABD]\s+(?=IWA)', 'Grain number per spike', 'GNS, grain number per spike'),
    (r'^\s*TKW\s+[1-7][ABD]\s+(?=IWA)', 'Thousand grain weight', 'TKW, thousand-kernel weight'), (r'^\s*TW\s+[1-7][ABD]\s+(?=IWA)', 'Test weight', 'TW, test weight'),
    (r'^\s*HD\s+[1-7][ABD]\s+(?=IWA)', 'Days to heading', 'HD, days to heading after sowing'), (r'^\s*SG\s+[1-7][ABD]\s+(?=IWA)', 'Stay green', 'SG, stay-green')],
    end=r'^\s*OT13\s*$', chrcheck=False, maxlines=420,
    quotes=['GY, grain yield; GNS, grain number per spike; TKW, thousand-kernel weight; TW, test weight; HD, days to heading after sowing; SG, stay-green'])

# --- Acta Agronomica Sinica 2022 (bilingual), RNA-seq and GWAS of wheat stem traits: Table 5 prints the trait code in the row of each SNP; the code list under Table 3 defines them (ZJ = diameter, CD = length of the basal first, second and third internodes).
new('Agronomic', 'Basal internode 1 length', 'Basal internode 3 length', 'Basal internode 3 diameter')
_st = 'DX_WB_B27_1294'
block(_st, r'^\s*Table 5 Candidate genes for wheat stem traits', [
    (r'^\s*ZJ1\b', 'Basal internode 1 diameter', 'ZJ1, diameter of the basal first internode'), (r'^\s*ZJ2\b', 'Basal internode 2 diameter', 'ZJ2, diameter of the basal second internode'),
    (r'^\s*ZJ3\b', 'Basal internode 3 diameter', 'ZJ3, diameter of the basal third internode'), (r'^\s*CD1\b', 'Basal internode 1 length', 'CD1, length of the basal first internode'),
    (r'^\s*CD2\b', 'Basal internode 2 length', 'CD2, length of the basal second internode'), (r'^\s*CD3\b', 'Basal internode 3 length', 'CD3, length of the basal third internode')],
    mode='row', maxlines=120,
    quotes=['CD1, CD2, and CD3: length of basal first, second, and third internodes, respectively; ZJ1, ZJ2, and ZJ3: diameter of basal first, second, and third internodes, respectively'])

# --- Zhang et al. 2006 (J Integr Plant Biol 48), QTL for post-anthesis dry matter accumulation, Hanxuan 10 x Lumai 14: Table 3 prints the trait code at the head of each group of intervals; the table's own footnote defines the codes.
new('Agronomic', 'Flag leaf greenness', 'Flag leaf weight', 'Post-anthesis dry matter accumulation per culm')
block('EX_10_1111_J_1744_7909_2006_00252_X', r'^\s*Table 3\. Quantitative trait loci detected in the', [
    (r'^\s*FLG\s+(?=[1-7][ABD]\s)', 'Flag leaf greenness', 'FLG, flag leaf greenness'), (r'^\s*FLW\s+(?=[1-7][ABD]\s)', 'Flag leaf weight', 'FLW, flag leaf weight'),
    (r'^\s*DMA\s+(?=[1-7][ABD]\s)', 'Post-anthesis dry matter accumulation per culm', 'DMA, dry matter accumulation'), (r'^\s*GWE\s+(?=[1-7][ABD]\s)', 'Grain weight per spike', 'GWE, grain weight per ear')],
    end=r'^\s*% VE, percentage of the variation explained', pvecheck=True, byvalue=r'[1-7][ABD]|DMA|FLG|FLW|GWE', how='trait named in the table block (record named by its chromosome or trait code: row identified by chromosome and value)', maxlines=60,
    quotes=['DMA, dry matter accumulation; FLG, flag leaf greenness; FLW, flag leaf weight; GWE, grain weight per ear'])

# --- Table 3 of DX_WB_B36_1735 (GWAS of grain yield and thousand grain weight in wheat, combined environments): trait code GY / TGW at the head of the group of rows
block('DX_WB_B36_1735', r'^\s*Table 3\s+Most significant\s+Trait', [
    (r'\s{3,}GY\s{2,}(?=\S)', 'Grain yield', 'GY, grain yield'), (r'^\s*(?:TGW)', 'Thousand grain weight', 'TGW, thousand grain weight')],
    end=r'^\s*Only one peak SNPs', maxlines=60)
block('DX_WB_B36_1735', r'^\s*Table 4\s+Most significant\s+SNP name', [(r'^\s*with grain number\s*\(\S*\s*m\S*\)\s*', 'Grain number per unit area', 'grain number (m-2)')],
    end=r'^\s*Only one-peak SNPs', maxlines=60)

# --- Chinese Journal (2023), flag leaf chlorophyll content QTL on 2D, 4D and 6A: Table 3 lists the chlorophyll QTL of earlier studies; the text that introduces it calls them QTL for flag leaf chlorophyll content.
# qHChlb2D (EXB084804) carries 'Chlb' in its own name and is left unchanged: the table does not state which chlorophyll trait that one is.
new('Physiology', 'Flag leaf chlorophyll content')
block('EX_10_3724_SP_J_1006_2023_21018', r'^\s*Table 3 Chlorophyll QTLs on chromosomes', [(r'^\s*Table 3 Chlorophyll QTLs on chromosomes 2D, 4D, and 6A from previous studies', 'Flag leaf chlorophyll content', 'flag leaf chlorophyll content QTL (Table 3)')],
    end=r'为了验证', maxlines=60, skip=['EXB084804'], how='trait named in the text introducing the table (flag leaf chlorophyll content QTL)',
    quotes=['旗叶叶绿素含量'])

# --- Lu et al. 2013? (Chin J Appl Environ Biol 23), yield-trait QTL of ChuanMai 42: Table 5 groups the QTL under the trait code printed at the head of each group; the footnote defines the codes.
new('Agronomic', 'Tiller number per plant', 'Individual plant production')
block('DX_WB_B18_0870', r'^\s*Table 5 QTL detected in this study', [
    (r'^\s*PH\s+(?=\d{4}S)', 'Plant height', 'PH: Plant height'), (r'^\s*SPLT\s+(?=\d{4}S)', 'Spike length', 'SPLT: Spike length'), (r'^\s*TPP\s+(?=\d{4}S)', 'Tiller number per plant', 'TPP: Tiller per plant'),
    (r'^\s*KWPS\s+(?=\d{4}S)', 'Grain weight per spike', 'KWPS: Kernel weight per spike'), (r'^\s*KNPS\s+(?=\d{4}S)', 'Grain number per spike', 'KNPS: Kernel number per spike'),
    (r'^\s*TKW\s+(?=\d{4}S)', 'Thousand grain weight', 'TKW: Thousand kernels weight'), (r'^\s*KL\s+(?=\d{4}S)', 'Grain length', 'KL: Kernel length'), (r'^\s*KW\s+(?=\d{4}S)', 'Grain width', 'KW: Kernel width'),
    (r'^\s*KS\s+(?=\d{4}S)', 'Kernel size', 'KS: Kernel size'), (r'^\s*IPP\s+(?=\d{4}S)', 'Individual plant production', 'IPP: Individual plant production')],
    end=r'^\s*a represents Student', maxlines=140,
    quotes=['PH: Plant height; SPLT: Spike length; TPP: Tiller per plant; KWPS: Kernel weight per spike: KNPS: Kernel number per spike; TKW: Thousand kernels weight;', 'KL: Kernel length; KW: Kernel width; KS: Kernel size; IPP: Individual plant production.'])

# --- Theor Appl Genet (2020), QTL for fertile floret efficiency (FFE), fruiting efficiency (FE) and fruiting efficiency at maturity (FEm), B19/B2002 DH population: Table 3 prints the trait code at the head of each group; the Abbreviations list defines them.
new('Spike', 'Fertile floret efficiency', 'Fruiting efficiency at maturity')
block('DX_WB_B34_1645', r'^\s*Table 3\s+QTL identified for FFE, FE and FEm', [
    (r'^\s*FFE\s+(?=[1-7][ABD]\s)', 'Fertile floret efficiency', 'FFE, fertile floret efficiency'), (r'^\s*FEm\s+(?=[1-7][ABD]\s)', 'Fruiting efficiency at maturity', 'FEm, fruiting efficiency at maturity'),
    (r'^\s*FE\s+(?=[1-7][ABD]\s)', 'Fruiting efficiency', 'FE, fruiting efficiency')], end=r'^\s*Fig\. 2', maxlines=80,
    quotes=['FFE Fertile floret efficiency', 'FE Fruiting efficiency', 'FEm Fruiting efficiency at maturity'])

# --- Mol Breed 46:92 (2026), QTL for spike length (SL) and spikelet density (SD) in the LH6 x LT26 RIL population: Table 2 prints the trait name of each row (year + site + SL/SD, or SLBLUP/SDBLUP); the text defines SL and SD.
new('Spike', 'Spikelet density')
block('EX_10_1007_S11032_026_01713_1', r'^\s*Table 2 Quantitative trait loci \(QTL\) for SD and SL', [
    (r'(?<![A-Za-z0-9])(?:\d{4}[A-Z]*SL|SLBLUP)(?![A-Za-z0-9])', 'Spike length', 'SL (Spike length), trait name of the row'), (r'(?<![A-Za-z0-9])(?:\d{4}[A-Z]*SD|SDBLUP)(?![A-Za-z0-9])', 'Spikelet density', 'SD (Spikelet Density), trait name of the row')],
    mode='row', pvecheck=True, maxlines=60, quotes=['SL (Spike length)', 'SD (Spikelet Density)'])

# --- Theor Appl Genet 134 (2021), QTL for spike compactness (SC) and spike length (SL) in the CK1 and CC populations: Table 2 prints the QTL name (QSC / QSL) at the head of each group of rows; the caption defines SC and SL.
block('DX_WB_B30_1468', r'^\s*Table 2\s+Quantitative trait loci \(QTL\) for spike compactness', [
    (r'^\s*QSC\.', 'Spike compactness', 'QSC, QTL for spike compactness (SC)'), (r'^\s*QSL\.', 'Spike length', 'QSL, QTL for spike length (SL)')],
    end=r'^\s*PVE phenotypic variation explained', pairs=True, maxlines=160,
    quotes=['Quantitative trait loci (QTL) for spike compactness (SC) and spike length (SL)'])
