"""Round 9 (30 Dec 2026): the traits read from the 22 papers that the owner downloaded for the unresolved-trait list.
Each decision is (atlas id, source, atlas class, trait as printed in the paper, how it was read, why an earlier class is corrected or '', extra note or '', classes the record may be in now).
A record that has several traits in the paper gets several decisions with the same atlas id (the first keeps the id, the others become <id>-t2, -t3).
Only what the paper prints is used; where the paper prints no trait for a row the record is left as it is (see LEFT_UNCHANGED)."""
UMB = ('Grain quality', 'Grain area and shape', 'Spike and grain traits (trait not stated)', 'Yield components (trait not stated)', 'Grain number (unit not stated)', 'Other agronomic traits')

# classes that do not exist yet (name -> section)
NEWC = {
    'Root hair length': 'Root',
    'Copper tolerance': 'Abiotic',
    'Alveograph strength': 'Quality',
    'Deep root weight': 'Root',
    'Friability': 'Quality',
    'Gliadin polypeptides': 'Quality',
}

D = []   # decisions
def add(rid, src, cls, label, how, why='', extra='', before=UMB):
    D.append((rid, src, cls, label, how, why, extra, tuple(before)))

# ---- 10.1016/j.cj.2020.02.007 (Huang et al. 2020): root hair length QTL (QRhl) and markers
for n in range(3324, 3334):
    add(f'DX-{n:05d}', 'DX_WB_B17_0838', 'Root hair length', 'root hair length (RHL)', 'QTL named QRhl; the paper maps root hair length (RHL)')

# ---- 10.1016/j.cj.2020.12.006 (Lin et al. 2021): Gns = grain number per spikelet
for i in (218, 220, 222):
    add(f'DX-{i:05d}', 'DX_WB_B17_0839', 'Grain number per spikelet', 'grain number per spikelet (GNS)', "the paper defines 'Gns' as grain number per spikelet")
for i in (215, 216, 217, 219, 221):
    add(f'DX-{i:05d}', 'DX_WB_B17_0839', 'Grain number per spikelet', 'grain number per spikelet (GNS)', "QGns QTL; the paper defines 'Gns' as grain number per spikelet",
        why='the QGns.sicau QTL are for grain number per spikelet, not per spike', before=('Grain number per spike',))

# ---- 10.1016/j.cj.2023.05.001 (Ma et al. 2023)
add('DX-03337', 'DX_WB_B18_0845', 'Grain length-width ratio', 'kernel length-width ratio (KLWR)', "QTL named QKlwr; the paper defines KLWR as kernel length-width ratio")

# ---- 10.1016/j.envexpbot.2008.11.004 (Balint et al. 2009)
add('EXB080880', 'EX_10_1016_J_ENVEXPBOT_2008_11_004', 'Copper tolerance', 'Cu tolerance (QCut.ipk-5B)', 'Fig. 3 of the paper maps QCut.ipk-5B, a QTL for Cu tolerance on chromosome 5B')

# ---- 10.1016/j.jcs.2004.03.001 (Turner et al. 2004): Table 1 = protein, Table 2 = grain texture
for rid in ('EXB080943', 'EXB080945'):
    add(rid, 'EX_10_1016_J_JCS_2004_03_001', 'Grain protein content', '(%protein)', 'row of Table 1, the table of grain protein')
for rid in ('EXB080947', 'EXB080948'):
    add(rid, 'EX_10_1016_J_JCS_2004_03_001', 'Grain hardness', 'grain texture', 'row of Table 2, the table of grain texture')
for rid in ('EXB080944', 'EXB080946'):
    add(rid, 'EX_10_1016_J_JCS_2004_03_001', 'Grain protein content', '(%protein)', 'row of Table 1, the table of grain protein',
        why='this row is in the protein table (Table 1) of the paper, not the grain texture table', before=('Grain hardness',),
        extra='The locus name 2001 / 2002 is the year column of the table, not a locus name.')

# ---- 10.1016/j.jcs.2023.103679 (Zhao et al. 2023)
add('DX-08793', 'DX_WB_B16_0764', 'Total alkylresorcinol content', 'total ARC', 'row of the ARC block of Table 4 (stable QTL for total alkylresorcinol content, ARC)')

# ---- 10.1017/s1479262116000265 (Gorafi et al. 2016)
add('EXB085274', 'EX_10_1017_S1479262116000265', 'Grain iron (Fe)', 'grain Fe', 'the text lists Xgwm157 among the markers associated with Fe')
add('EXB085275', 'EX_10_1017_S1479262116000265', 'Grain zinc (Zn)', 'grain Zn', 'the text lists Xgwm102 among the markers associated with Zn')

# ---- 10.1016/j.plgene.2020.100269 (Suliman et al. 2021)
S = 'DX_WB_B18_0856'
GL = ('Grain gluten content', 'grain gluten content (GL)'); PR = ('Grain protein content', 'grain protein content (PR)')
W = ('Alveograph strength', 'alveograph strength (W)'); YLD = ('Grain yield', 'grain yield (YLD)'); Z = ('Sedimentation value', 'Zeleny sedimentation test (Z)')
t2 = {'DX-03355': [Z], 'DX-03361': [W], 'DX-03356': [Z, W], 'DX-03357': [Z], 'DX-03358': [Z], 'DX-03359': [YLD], 'DX-03360': [YLD]}
t3 = {'DX-03362': [GL, PR], 'DX-03363': [GL, PR, W], 'DX-03364': [PR, W], 'DX-03365': [GL, PR], 'DX-03366': [GL, PR], 'DX-03367': [PR, W],
      'DX-03368': [GL, PR], 'DX-03369': [GL, PR], 'DX-03370': [W, Z], 'DX-03371': [PR, W], 'DX-03372': [GL, PR]}
for rid, trs in t2.items():
    for cl, lab in trs: add(rid, S, cl, lab, 'Table 2, the Trait column of the marker row')
for rid, trs in t3.items():
    for cl, lab in trs: add(rid, S, cl, lab, 'Table 3, the traits listed for the marker row')

# ---- 10.3389/fpls.2021.713890 (Ren et al. 2021)
add('DX-11117', 'DX_WB_B4_0182', 'Grain area', 'kernel area (KA)', "QTL QKa.sau-6A.2; the paper defines 'Ka' as the kernel area")

# ---- 10.3390/plants14040512 (Oiestad et al. 2025)
add('DX-06326', 'DX_WB_B5_0230', 'Grain number per plant', 'Seed No (seed number per plant)', 'Table 4 trait Seed No for marker BS00110350_51; the paper gives seed number per plant')

# ---- 10.3724/sp.j.1006.2008.01877 (source DX_WB_B31_1487)
add('DX-01662', 'DX_WB_B31_1487', 'Thousand grain weight', 'thousand grain weight (QGw.caas-3D)', 'the paper (in Chinese and English abstract) detects the thousand grain weight QTL QGw.caas-3D')

# ---- 10.1016/j.ygeno.2006.02.001 (chromosome 3A QTL)
add('DX-03188', 'DX_WB_B16_0771', 'Grain number per unit area', 'kernels per square meter (KPSM)', 'QKspm QTL; the table key defines KPSM as kernels per square meter')
add('DX-03189', 'DX_WB_B16_0771', 'Grain number per unit area', 'kernels per square meter (KPSM)', 'QKspm QTL; the table key defines KPSM as kernels per square meter')
add('DX-03191', 'DX_WB_B16_0771', 'Spike number per unit area', 'spikes per square meter (SPSM)', 'QSpsm QTL; the table key defines SPSM as spikes per square meter')

# ---- 10.1017/s1479262120000192 (Bektas 2020); the stored PVE of the first five is the Additive or PVE cell of Table 3
BK = 'EX_10_1017_S1479262120000192'
add('EXB084059', BK, 'Shoot biomass', 'shoot biomass (SM)', 'the stored value 8.5153 is the 2013 chromosome 2D SM row of Table 3', extra='The PVE stored for this record (8.5153) is the Additive column of the SM 2013 row of Table 3 (PVE there is 49.7337).')
add('EXB084061', BK, 'Root biomass', 'total root biomass (RM)', 'the stored value 0.7685 is the 2013 chromosome 2D RM row of Table 3', extra='The PVE stored for this record (0.7685) is the Additive column of the RM 2013 row of Table 3 (PVE there is 26.6052).')
add('EXB084063', BK, 'Shallow root weight', 'shallow root weight (SRW)', 'the stored value 0.6161 is the 2013 chromosome 2D SRW row of Table 3', extra='The PVE stored for this record (0.6161) is the Additive column of the SRW 2013 row of Table 3 (PVE there is 24.7044).')
add('EXB084065', BK, 'Deep root weight', 'deep root weight (DRW)', 'the stored PVE 17.0202 is the 2013 chromosome 2D DRW row of Table 3')
add('EXB084069', BK, 'Days to anthesis', 'days to anthesis (DTA)', 'the stored value 8.9389 is the 2013 chromosome 2D DTA row of Table 3', extra='The PVE stored for this record (8.9389) is the Additive column of the DTA 2013 row of Table 3 (PVE there is 40.4835).')
add('EXB084064', BK, 'Deep root weight', 'deep root weight (DRWd)', 'the stored LOD 3.1739 is the 2013 chromosome 2A DRW row of Table 3 (marker column DRWd)',
    why='the peak marker DRWd and LOD 3.1739 are the deep root weight row of Table 3, not grain yield', before=('Grain yield',))

# ---- 10.1534/genetics.105.044586 (Breseghello and Sorrells 2006): stored P-value matched to its cell of the table
GB = 'EX_10_1534_GENETICS_105_044586'
add('EXB028988', GB, 'Grain area', 'kernel area (AREA)', 'the stored P-value 0.012 is the AREA (NY) cell of Table 5 for Xcfd56', extra='The PVE stored for this record (7.0) is the map position (cM) of Xcfd56 in Table 5.')
add('EXB028989', GB, 'Single grain weight', 'kernel weight (KW, mg)', 'the stored P-value 0.007 is the KW (OH) cell of Table 5 for Xcfa2250', extra='The PVE stored for this record (0.649) is the WID (OH) P-value cell of Table 5.')
add('EXB028990', GB, 'Milling score', 'milling score (MS)', 'the stored P-value 0.008 is the milling score cell of Table 6 for Xgwm261',
    why='Table 6 is the table of milling quality traits (milling score, flour yield, endosperm separation index, friability, break-flour yield), not grain yield', before=('Grain yield',),
    extra='The PVE stored for this record (0.523) is the break-flour yield P-value cell of Table 6.')
add('EXB028991', GB, 'Friability', 'friability (FRIA)', 'the stored P-value 0.006 is the friability cell of Table 6 for Xwmc181',
    why='Table 6 is the table of milling quality traits (milling score, flour yield, endosperm separation index, friability, break-flour yield), not grain yield', before=('Grain yield',),
    extra='The PVE stored for this record (0.607) is the break-flour yield P-value cell of Table 6.')

# ---- 10.1371/journal.pone.0213407 (Qaseem et al. 2019): control treatment [C]
QA = 'GM_Qaseem2019'
for n in (1725, 1726, 1729, 1732, 1733, 1734, 1735, 1741, 1743, 1750, 1754, 1758, 1761):
    add(f'GM-{n:05d}', QA, 'Aboveground biomass', 'plant above ground dry weight (DW/Biomass)', 'the trait field names DW, which the paper defines as plant above ground dry weight (DW/Biomass); control treatment [C]')
for n in (1728, 1731, 1739, 1742, 1747, 1749, 1753, 1755, 1757, 1760, 1762):
    add(f'GM-{n:05d}', QA, 'Grain yield', 'grain yield (GY)', 'the trait field names GY, which the paper defines as grain yield; control treatment [C]')

# ---- 10.1016/j.stress.2026.101287 (Choudhary et al. 2026): main stem spike under heat
CH = 'EX_10_1016_J_STRESS_2026_101287'
for rid in ('EXB049943', 'EXB049947', 'EXB049944', 'EXB049948', 'EXB049949', 'EXB049991', 'EXB049950', 'EXB049945', 'EXB049946', 'EXB049951'):
    add(rid, CH, 'Grain number per main spike', 'grain number (GN, main stem)', 'trait field Grain number; the paper defines GN as grain number on the main stem spike')
for rid in ('EXB049955', 'EXB049953', 'EXB049956', 'EXB049954'):
    add(rid, CH, 'Single grain weight', 'average individual grain weight (GW, mg)', 'trait field Grain weight; the paper defines GW as the average individual grain weight (mg)')

# ---- 10.1007/s00122-020-03622-z (Guan et al. 2020), Table S8 of the supplement: candidate genes of the TGW QTL cluster on 4B
for n in range(6, 15):
    add(f'SX-G{n:04d}', 'SX_GUAN2020', 'Thousand grain weight', 'thousand grain weight (TGW), 4B QTL cluster',
        'candidate gene of the 4B QTL cluster linked to Rht-B1, listed in Table S8; the abstract of the paper reports this cluster as a QTL for thousand grain weight (TGW) on chromosome 4B',
        extra='The trait text of this record is that of the rice orthologue given in Table S8, not of the wheat gene.')

# ---- 10.2135/cropsci2001.4141275x (Campbell et al. 2001): Table 1 rows of the trait Flour protein on chromosome 2B
CP = 'EX_10_2135_CROPSCI2001_4141275X'
for rid, mk in (('EXB030780', 'cdo1445b, LOD 5.2, R2 24'), ('EXB030781', 'bcd1688a, LOD 4.5, R2 22'), ('EXB030782', 'bcd1307a, LOD 4.0, R2 20')):
    add(rid, CP, 'Flour protein content', 'Flour protein', f'row of Table 1 under the trait Flour protein ({mk})',
        why='Table 1 lists these 2B rows under Flour protein, not grain yield', before=('Grain yield',))

# ---- 10.1016/j.jcs.2024.103956 (Lopez-Fernandez et al. 2024)
add('EXB043690', 'EX_10_1016_J_JCS_2024_103956', 'GlutoPeak torque 15 s after maximum (PM)', 'Torque 15 s after BEM (PM)', 'the paper defines PM as torque 15 s after BEM (maximum torque)')

# ---- 10.1111/j.1601-5223.1994.00131.x (Redaelli), Table 2: gliadin polypeptides controlled by chromosome 6D
add('EXB080962', 'EX_10_1111_J_1601_5223_1994_00131_X', 'Gliadin polypeptides', 'gliadin polypeptides controlled by chromosome 6D', 'row 6D of Table 2: gliadin polypeptides resolved by A-PAGE and A-PAGE x SDS-PAGE, controlled by chromosome 6D',
    extra='The PVE (34.0) and LOD (5.0) stored for this record are cell fragments of Table 2 (the last protein number and the number of A-PAGE gliadins), not a PVE or a LOD.')

# records that were read and left as they are
LEFT_UNCHANGED = [
    ('THV-00817', 'EX_10_1002_TPG2_70075', 'TaTB1-4A, 4B, 4D: the paper gives inflorescence architecture as the gene function from the literature, not a trait mapped in this study'),
    ('THV-00818', 'EX_10_1002_TPG2_70075', 'same'),
    ('THV-00819', 'EX_10_1002_TPG2_70075', 'same'),
    ('DX-03184', 'DX_WB_B16_0765', 'marker IWB23253 sits in five QTL rows of Table 3 (GPC, GPC/GYS, GPC/TKW, GPC/HD, PH); the record does not say which one'),
    ('DX-08726..DX-08739', 'DX_WB_B16_0756', 'Nigro et al. 2017 Table 2: SNPs inside the candidate genes PAL1, PAL2, C4H, C3H, COMT1 and COMT2; the table gives no trait for the rows'),
    ('EXB030788', 'EX_10_2135_CROPSCI2001_4141275X', 'the trait field is a sentence of the Results text (CC had 1% higher protein than NY18); no row of Table 1 has this locus'),
]
