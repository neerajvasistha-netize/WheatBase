"""30 Dec 2026, Grain area and shape: one class per trait. RULES = (source, selector, atlas class, trait wording, how read). Selector ('trait', exact trait field) or ('name', regex on the QTL name).
A record takes the first rule that matches. The wording is the paper's own (or the source file's); the class is the existing atlas class for that one trait, or a new one-trait class listed in NEWC.
CORRECT_ID = records that an earlier round had put in a class that the paper does not support (id -> why). LEFT_GAS = source -> reason it stays in Grain area and shape."""
NEWC = {'Grain diameter': 'Grain', 'Grain circumference': 'Grain', 'Grain area ratio': 'Grain', 'Crease depth': 'Grain'}
T = 'trait'; N = 'name'
RULES = [
 ('SX_013', (T, 'Grain roundness'), 'Grain roundness', 'Grain roundness', 'trait named in the paper\'s supplementary table'),
 ('SX_013', (T, 'Grain perimeter'), 'Grain perimeter', 'Grain perimeter', 'trait named in the paper\'s supplementary table'),
 ('SX_013', (T, 'Grain area'), 'Grain area', 'Grain area', 'trait named in the paper\'s supplementary table'),
 ('SX_013', (T, 'Grain diameter'), 'Grain diameter', 'Grain diameter', 'trait named in the paper\'s supplementary table'),
 ('SX_013', (T, 'Grain area ratio'), 'Grain area ratio', 'Grain area ratio', 'trait named in the paper\'s supplementary table'),
 ('SX_018', (T, 'Grain diameter (GD)'), 'Grain diameter', 'Grain diameter (GD)', 'trait named in the source table'),
 ('SX_018', (T, 'Grain roundness (GR)'), 'Grain roundness', 'Grain roundness (GR)', 'trait named in the source table'),
 ('SX_018', (T, 'Grain surface area (GSA)'), 'Grain surface area', 'Grain surface area (GSA)', 'trait named in the source table'),
 ('SX_018', (T, 'Grain circumference (GC)'), 'Grain circumference', 'Grain circumference (GC)', 'trait named in the source table'),
 ('EX_10_1186_S12870_022_03844_X', (T, 'Grain perimeter (mm)'), 'Grain perimeter', 'Grain perimeter (mm)', 'trait named in the source file'),
 ('EX_10_1186_S12870_022_03844_X', (T, 'Grain surface area (mm2)'), 'Grain surface area', 'Grain surface area (mm2)', 'trait named in the source file (the paper\'s own code is Area_mm2)'),
 ('EX_10_1016_J_FCR_2025_109892', (T, 'Grain area'), 'Grain area', 'Grain area', 'trait named in the source file'),
 ('DX_WB_B4_0170', (T, 'Grain area'), 'Grain area', 'Grain area', 'trait named in the source file'),
 ('SX_008', (T, 'MARVIN grain area (mm2)'), 'Grain area', 'MARVIN grain area (mm2)', 'trait named in the source file'),
 ('EX_10_3389_FPLS_2023_1203253', (T, 'Crease depth (CD)'), 'Crease depth', 'Crease depth (CD)', 'trait named in the source file'),
 ('DX_WB_B13_0617', (N, r'^QKa\.'), 'Grain surface area', 'Kernel surface area (KA)', 'QTL name code QKa and the trait list of the paper (KA, kernel surface area)'),
 ('DX_WB_B13_0617', (T, 'Kernel roundness'), 'Grain roundness', 'Kernel roundness', 'trait named in the source file'),
 ('SX_KUMAR2016', (N, r'^QKA\.'), 'Grain area', 'Kernel area', 'trait named in the source file (the co-located traits are kept in the note)'),
 ('SX_046', (T, 'Kernel diameter'), 'Kernel diameter', 'Kernel diameter', 'trait named in the source file'),
 ('DX_WB_B35_1676', (N, r'^QKdr\.'), 'Kernel diameter ratio', 'Kernel diameter ratio (KDR = KL/KW)', 'QTL name code QKdr; KDR is defined in the paper as kernel length divided by kernel width'),
 ('DX_WB_B4_0196', (N, r'^QGa\.'), 'Grain area', 'Grain area (GA)', 'QTL name code QGa; GA is grain area in the paper\'s trait list'),
 ('DX_WB_B38_1827', (T, 'Kernel perimeter'), 'Grain perimeter', 'Kernel perimeter', 'trait named in the source file'),
 ('DX_WB_B38_1827', (N, r'^QKa\.'), 'Grain area', 'Kernel area (KA)', 'QTL name code QKa; KA is kernel area in the paper\'s trait list'),
 ('DX_WB_B2_0090', (N, r'^QGa\.'), 'Grain surface area', 'Grain surface area (GA)', 'QTL name code QGa; the paper defines GA as grain surface area'),
 ('DX_WB_B29_1393', (N, r'^QKa\.'), 'Grain area', 'Kernel area', 'QTL name code QKa (kernel area)'),
 ('GM_Ma2015', (T, 'Seed size'), 'Kernel size', 'Seed size', 'trait named in the source file (seed and kernel are the same organ in wheat)'),
 ('DX_WB_B4_0165', (T, 'Kernel perimeter'), 'Grain perimeter', 'Kernel perimeter', 'trait named in the source file'),
 ('DX_WB_B4_0165', (T, 'Kernel area'), 'Grain area', 'Kernel area', 'trait named in the source file'),
 ('DX_WB_B39_1890', (T, 'Grain perimeter'), 'Grain perimeter', 'Grain perimeter', 'trait named in the source file'),
 ('EX_10_3724_SP_J_1006_2009_00270', (N, r'^qGd'), 'Grain diameter', 'Grain diameter', 'trait named in the source file (printed as Chinese plus Grain diameter)'),
 ('EX_10_1111_TPJ_14650', (T, 'Seed perimeter'), 'Grain perimeter', 'Seed perimeter', 'trait named in the source file'),
 ('SX_041', (N, r'^QGa\.'), 'Grain area', 'Grain area (GA)', 'QTL name code QGa (grain area)'),
 ('DX_WB_B17_0824', (N, r'^QGa\.'), 'Grain area', 'Grain area (GA)', 'Table 2 of the paper: GA, grain area, QGa.cib-5A'),
 ('EX_10_3389_FPLS_2017_01705', (N, r'^QGa\.'), 'Grain area', 'Grain area (GA)', 'QTL name code QGa (grain area)'),
 ('EX_10_1016_J_CJ_2013_07_003', (N, r'^Qga\.'), 'A-type starch granule content', 'Content of A-type starch granules', 'Table 3 of the paper: QTL for the content of A-type starch granules'),
]
CORRECT_ID = {i: 'in this paper QKdr is the kernel diameter ratio (KDR = KL/KW), not kernel width or kernel diameter' for i in
    ('DX-13189 DX-13190 DX-13191 DX-13192 DX-13193 DX-13194 DX-13195 DX-13196 DX-13207 DX-13214 DX-13215 DX-13237 DX-13238 DX-13239 DX-13240 DX-13241 DX-13242').split()}
CORRECT_ID.update({i: 'Qga in this paper is the content of A-type starch granules (Table 3), not grain area' for i in ('EXB080922', 'EXB080923', 'EXB080924')})
LEFT_GAS = {'DX_WB_B4_0182': 'no source text on file; the QTL name QKa.sau-6A.2 gives no trait that the paper confirms'}
