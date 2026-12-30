"""30 Dec 2026: corrects the 3 atlas records of Amiour et al. (2003), Theor Appl Genet 108:62-72, doi 10.1007/s00122-003-1411-0
(source EX_10_1007_S00122_003_1411_0), now that the PDF has been supplied. The records came from Table 1 and the running text of the paper and were mis-extracted:
a spot ID, an accession number and an ordinary word ('precisely') had been stored as locus names, the sequence-coverage percentages of Table 1 (SC %) had been stored as PVE and LOD,
and the trait 'Mineral / heavy metal trait' is not in the paper. Every value written below is printed in the paper; nothing is invented.
Usage (from anywhere): python3 -I apply_amiour.py [--apply]   (dry run by default)"""
import sys, os, re, copy
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.abspath(HERE + '/../pubs_dec23d'); sys.path.insert(0, LIB)
import importlib.util
sp = importlib.util.spec_from_file_location('pubslib', LIB + '/lib.py'); pl = importlib.util.module_from_spec(sp); sp.loader.exec_module(pl)
Seeds, add_classes, WEB = pl.Seeds, pl.add_classes, pl.WEB
APPLY = '--apply' in sys.argv
SRC = 'EX_10_1007_S00122_003_1411_0'
CLS = 'Amphiphilic protein spot quantity'
MARK = 'trait specified from the source paper (30 Dec 2026, Amiour 2003)'
PAPER = ('Amiour et al. (2003), Table 1 and text. Triton X-114 amphiphilic proteins of the 101 ITMI recombinant inbred lines (Synthetic W7984 x Opata) were separated by 2D gel electrophoresis; '
         'the quantity of each spot was analysed as a Protein Quantity Locus (PQL) with Mapmaker/QTL 1.1b, a major PQL being significant at LOD >= 2.0')
FIELD = 'Table 1 prints no LOD or PVE for individual spots, so none is given'
# id -> (name/marker, chromosome, evidence from the paper, extra note, what the earlier record held)
D = {
 'EXB080009': dict(name='amp45', chr='1B',
    trait='Quantity of amphiphilic protein spot amp45',
    ev='Table 1: spot amp45, MTL/PQL 1B/1B; protein identity Actin 104 (P93375, Nicotiana tabacum, sequence coverage 40%) and Lisophospholipase isolog, putative (NP177867, Arabidopsis thaliana, sequence coverage 53%), as printed; the text (Chromosome 1B) names amp45 as a lysophospholipase isologue',
    old='The earlier record held PVE 40.0 and LOD 40.0, which are the sequence coverage (SC %) of the Actin 104 identification in Table 1, not a PVE or LOD, and the trait \'Embryonic abundant protein group-3\', which is the identity of spot amp40, not amp45'),
 'EXB080010': dict(name='amp48', chr='1B',
    trait='Quantity of amphiphilic protein spot amp48',
    ev='Table 1: spot amp48 (marked *: submitted to PQL analysis), MTL/PQL 1B/1B; protein identity Chalcone synthase 1 (Q9ZS41, Daucus carota, sequence coverage 22%)',
    old='The earlier record was named Q9ZS41 (the accession number of the Chalcone synthase 1 hit of spot amp48), had the marker 1B/1B (the MTL/PQL column), PVE 22.0 and LOD 22.0 (the sequence coverage, SC %, of that hit) and the trait \'Embryonic abundant protein group-3\' (the identity of spot amp40)'),
 'EXB080011': dict(name='PQLs on 2D (spots not named)', chr='2D',
    trait='Quantity of amphiphilic protein spots with a PQL on chromosome 2D',
    ev='text (PQL detection): in group 2, where no APL was detected, 17 PQLs were observed (six on 2A, nine on 2B and two on 2D); the paper does not name the 2D spots and Table 1 lists no spot with a PQL on 2D',
    old='The earlier record was named \'precisely\' (a word of the text, \'determined more precisely\'), had PVE 6.0, LOD 3.0 and the trait \'ADP/ATP translocase and amp273 to an unknown protein\' (a sentence about the 7A spots amp261 and amp273); none of these values is printed for a 2D locus (LOD 3.0 occurs in the paper only as the Mapmaker threshold for assigning loci to anchor markers). The record stands for the two PQLs the paper reports on 2D, which it does not separate'),
}
ix = open(WEB + 'index.html', encoding='utf-8').read()
S = Seeds(); done = 0
for rid, d in D.items():
    cp = S.full(rid)
    if len(cp) != 1: sys.exit(f'{rid}: {len(cp)} full copies')
    fn, r = cp[0]
    if r.get('source') != SRC: sys.exit(f'{rid}: source {r.get("source")}')
    if MARK in (r.get('curation') or ''): print(rid, 'already corrected'); continue
    was = copy.deepcopy(r)
    print(f"{rid}: name {was['name']!r} -> {d['name']!r} | marker {was['marker']!r} | cls {was['cls']} -> QTL | chr {was['chr']} -> {d['chr']} | pve {was['pve']!r} -> '' | stat {was['stat']!r} -> '' | trait {was['trait']!r} -> {d['trait']!r}")
    if not APPLY: continue
    r['name'] = d['name']; r['marker'] = d['name'] if rid != 'EXB080011' else ''
    r['cls'] = 'QTL'; r['chr'] = d['chr']; r['pve'] = ''; r['stat'] = ''
    r['_disease_was'] = r.get('_disease_was') or was['disease']
    r['disease'] = CLS; r['trait'] = d['trait']; r['trait_kind'] = 'named'
    r['evidence'] = f"trait as reported: {d['trait']}; read from the source paper ({d['ev']})"
    r['note'] = (f"QTL (protein quantity locus, PQL) reported by {PAPER}. Trait specified 30 Dec 2026 from the source paper: {d['trait'].lower()} ({d['ev']}). "
                 f"{FIELD}. Population: RIL. Threshold: LOD >= 2.0. Source: Paper.pdf::Table 1. Extraction: WheatBase_DeepSearch_Batch5.xlsx. Awaiting a physical position. "
                 f"Corrected 30 Dec 2026 from the paper: {d['old']}; the earlier statement that the locus was reported for a mineral / heavy metal trait is not in the paper.")
    r['curation'] = (r.get('curation') or '') + f' | {MARK}'
    done += 1
if not APPLY: sys.exit('dry run: nothing written')
ix2, added = add_classes(ix, {CLS: 'Quality'}); open(WEB + 'index.html', 'w', encoding='utf-8').write(ix2); print('class added to DIS:', added)
pid = 'PA_' + SRC
for fn, pr in S.idx[pid]:
    pr['_disease_was'] = pr.get('_disease_was') or pr['disease']; pr['disease'] = CLS
    pr['notes'] = '3 locus records (2 spots on 1B and the 2D PQLs). Trait specified 30 Dec 2026 from the paper.'
print('seed files written:', S.write(), '| records corrected:', done)
