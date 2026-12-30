"""Round 9: checks that each trait definition used in r9_curated.py is printed in the text of the source paper.
Text files: pdftotext -layout output of the downloaded PDFs (_text folder), or older extracted text of the same paper under /home/claude/work/txt/.
Usage: python3 -I quote_check_r9.py  -> quote_check_r9.csv"""
import re, os, csv, glob
HERE = os.path.dirname(os.path.abspath(__file__))
T1 = '/mnt/user-data/uploads/Downloads/WheatBase_Papers_unresolved/_text/'; T2 = '/home/claude/work/txt/'
DOI = {'DX_WB_B17_0838': '10.1016_j.cj.2020.02.007', 'DX_WB_B17_0839': '10.1016_j.cj.2020.12.006', 'DX_WB_B18_0845': '10.1016_j.cj.2023.05.001',
       'EX_10_1016_J_ENVEXPBOT_2008_11_004': '10.1016_j.envexpbot.2008.11.004', 'EX_10_1016_J_JCS_2004_03_001': '10.1016_j.jcs.2004.03.001',
       'DX_WB_B16_0764': '10.1016_j.jcs.2023.103679', 'EX_10_1017_S1479262116000265': '10.1017_s1479262116000265', 'DX_WB_B18_0856': '',
       'DX_WB_B4_0182': '10.3389_fpls.2021.713890', 'DX_WB_B5_0230': '10.3390_plants14040512', 'DX_WB_B31_1487': '10.3724_sp.j.1006.2008.01877',
       'DX_WB_B16_0771': '10.1016_j.ygeno.2006.02.001', 'EX_10_1017_S1479262120000192': '10.1017_s1479262120000192', 'EX_10_1534_GENETICS_105_044586': '10.1534_genetics.105.044586',
       'GM_Qaseem2019': '10.1371_journal.pone.0213407', 'EX_10_1016_J_STRESS_2026_101287': '10.1016_j.stress.2026.101287', 'SX_GUAN2020': '',
       'EX_10_2135_CROPSCI2001_4141275X': '10.2135_cropsci2001.4141275x', 'EX_10_1016_J_JCS_2024_103956': '10.1016_j.jcs.2024.103956',
       'EX_10_1111_J_1601_5223_1994_00131_X': '10.1111_j.1601-5223.1994.00131.x'}
def text(src):
    out = []
    for p in ([T1 + DOI[src] + '.txt'] if DOI.get(src) else []) + [T2 + src + '.txt'] + (['/home/claude/work/r9/turner.txt'] if src == 'EX_10_1016_J_JCS_2004_03_001' else []):
        if os.path.exists(p): out.append((p, re.sub(r'\s+', ' ', open(p, encoding='utf-8', errors='replace').read().replace('\u2010', '-').replace('\u2011', '-').replace('\u2013', '-').replace('\u2212', '-'))))
    return out
CHK = [  # (source, what the record decision rests on, regex that must occur in the paper text)
 ('DX_WB_B17_0838', 'root hair length (RHL)', r'root hair length'),
 ('DX_WB_B17_0838', 'abbreviation RHL', r'\bRHL\b'),
 ('DX_WB_B17_0838', 'QTL name QRhl', r'QRhl'),
 ('DX_WB_B17_0839', 'grain number per spikelet', r'grain number per spikelet'),
 ('DX_WB_B17_0839', 'abbreviation Gns / GNS', r'\bG[Nn][Ss]\b'),
 ('DX_WB_B18_0845', 'kernel length-width ratio (KLWR)', r'kernel length[- ]width ratio'),
 ('DX_WB_B18_0845', 'abbreviation KLWR', r'\bKLWR\b'),
 ('EX_10_1016_J_ENVEXPBOT_2008_11_004', 'Cu tolerance QTL QCut.ipk-5B', r'QCut\.ipk-5B'),
 ('EX_10_1016_J_ENVEXPBOT_2008_11_004', 'Cu tolerance', r'Cu tolerance'),
 ('EX_10_1016_J_JCS_2004_03_001', 'Table 1 protein column', r'%\s*protein'),
 ('EX_10_1016_J_JCS_2004_03_001', 'grain texture', r'grain texture'),
 ('DX_WB_B16_0764', 'ARs contents (ARC)', r'ARs? contents? \(ARC\)|alkylresorcinol[s]? contents? \(ARC\)|\(ARC\)'),
 ('EX_10_1017_S1479262116000265', 'Xgwm157', r'Xgwm157|gwm157'),
 ('EX_10_1017_S1479262116000265', 'Xgwm102', r'Xgwm102|gwm102'),
 ('DX_WB_B18_0856', 'grain gluten content', r'gluten'),
 ('DX_WB_B18_0856', 'Zeleny sedimentation', r'Zeleny'),
 ('DX_WB_B18_0856', 'alveograph strength', r'alveograph'),
 ('DX_WB_B4_0182', 'kernel area (KA)', r'kernel area'),
 ('DX_WB_B5_0230', 'seed number per plant', r'seed number per plant|Seed No'),
 ('DX_WB_B31_1487', 'QGw.caas-3D', r'QGw\.caas-3D'),
 ('DX_WB_B16_0771', 'kernels per square meter', r'kernels? per square meter|KPSM'),
 ('DX_WB_B16_0771', 'spikes per square meter', r'spikes? per square meter|SPSM'),
 ('EX_10_1017_S1479262120000192', 'deep root weight', r'deep root weight|DRW'),
 ('EX_10_1017_S1479262120000192', 'shallow root weight', r'shallow root weight|SRW'),
 ('EX_10_1017_S1479262120000192', 'days to anthesis', r'days to anthesis|DTA'),
 ('EX_10_1534_GENETICS_105_044586', 'kernel weight (KW)', r'kernel weight'),
 ('EX_10_1534_GENETICS_105_044586', 'area of the projection of the kernel (AREA)', r'area of the projection'),
 ('EX_10_1534_GENETICS_105_044586', 'friability (FRIA)', r'friability'),
 ('EX_10_1534_GENETICS_105_044586', 'milling score', r'milling score'),
 ('GM_Qaseem2019', 'plant above ground dry weight', r'above ground dry weight|aboveground dry weight'),
 ('GM_Qaseem2019', 'grain yield (GY)', r'grain yield'),
 ('EX_10_1016_J_STRESS_2026_101287', 'grain number on the main stem', r'main stem'),
 ('EX_10_1016_J_STRESS_2026_101287', 'average individual grain weight', r'individual grain weight|grain weight'),
 ('SX_GUAN2020', 'TGW QTL on 4B', r'TGW|thousand[- ]grain weight'),
 ('EX_10_2135_CROPSCI2001_4141275X', 'Flour protein', r'[Ff]lour protein'),
 ('EX_10_1016_J_JCS_2024_103956', 'Torque 15 s after BEM (PM)', r'15 s after BEM'),
 ('EX_10_1111_J_1601_5223_1994_00131_X', 'gliadin polypeptides, chromosome 6D', r'gliadin'),
]
rows = []
for src, what, rx in CHK:
    hit = ''; where = ''
    for p, t in text(src):
        m = re.search(rx, t, re.I if not rx.startswith(r'\b') else 0)
        if m: hit = t[max(0, m.start() - 40): m.end() + 40]; where = os.path.basename(p); break
    rows.append([src, what, rx, 'found' if hit else 'NOT FOUND', where, hit])
with open(HERE + '/quote_check_r9.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Source', 'Definition or term checked', 'Pattern', 'Result', 'Text file', 'Context']); w.writerows(rows)
print(len(rows), 'checked;', sum(r[3] == 'found' for r in rows), 'found')
for r in rows:
    if r[3] != 'found': print('NOT FOUND:', r[0], '|', r[1])
