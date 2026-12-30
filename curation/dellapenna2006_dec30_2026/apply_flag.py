"""30 Dec 2026: DellaPenna D, Pogson BJ (2006) Vitamin synthesis in plants: tocopherols and carotenoids. Annu Rev Plant Biol 57:711-738, doi 10.1146/annurev.arplant.56.032604.144301
(source EX_10_1146_ANNUREV_ARPLANT_56_032604_144301). The PDF was supplied by the owner and read in full (31 pages, text extracted with pdftotext 24.02.0).
It is a review of the tocopherol and carotenoid biosynthetic pathways (Arabidopsis, cyanobacteria, maize, tomato). It reports no mapping population, no linkage map, no QTL or association scan,
no chromosome 6B, no LOD, PVE or p-value, and no wheat locus. The one atlas record from this source (EXB077519: locus '0.01', 6B, PVE 12.0, 'LOD 12.0; P 1.000e-02', F2 / F2:3,
'Mineral / heavy metal trait') therefore cannot be traced to this paper. No value is changed or invented: the record is flagged in its note so that the owner can decide (see README.md).
Usage: python3 -I apply_flag.py [--apply]"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.abspath(HERE + '/../pubs_dec23d'); sys.path.insert(0, LIB)
import importlib.util
sp = importlib.util.spec_from_file_location('pubslib', LIB + '/lib.py'); pl = importlib.util.module_from_spec(sp); sp.loader.exec_module(pl)
S = pl.Seeds(); APPLY = '--apply' in sys.argv
MARK = 'source paper checked against the PDF (30 Dec 2026, DellaPenna and Pogson 2006): record not found in the paper'
TXT = (' Checked 30 Dec 2026 against the source PDF (DellaPenna and Pogson 2006, Annu Rev Plant Biol 57:711-738): the paper is a review of tocopherol and carotenoid biosynthesis and reports '
       'no mapping population, no chromosome 6B, no LOD, PVE or p-value and no wheat locus, so this record (locus name, chromosome, PVE, LOD, p-value and the mineral / heavy metal trait) '
       'is not in the cited paper; the values are kept as extracted and the trait is not specified.')
cp = S.full('EXB077519')
assert len(cp) == 1 and cp[0][1]['source'] == 'EX_10_1146_ANNUREV_ARPLANT_56_032604_144301'
fn, r = cp[0]
if MARK in (r.get('curation') or ''): sys.exit('already flagged')
print(r['id'], r['name'], r['chr'], r['pve'], r['stat'], r['disease'])
if not APPLY: sys.exit('dry run')
r['note'] = r['note'].rstrip() + TXT
r['curation'] = (r.get('curation') or '') + f' | {MARK}'
print('seed files written:', S.write())
