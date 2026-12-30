"""30 Dec 2026, round 7: the 86 Cabrera records that round 6 left in 'Grain quality' are not trait loci. They are moved to two classes, one per phenomenon:
  * Cabrera 2014 (58 records, Supplementary Table S1): regions where allele frequency changed with year of release -> 'Allele frequency change over release years'
  * Cabrera 2015 (28 records, Supplementary Table 3): blocks of skewed allele frequency in bi-parental populations -> 'Segregation distortion'
Both classes are in a new section 'Population genetics' (TRAIT_TREE group 'Population genetics and genome evolution'), since no existing section fits.
The record keeps its id and position (chromosome only); its note says what the row really is and what the extraction's fields hold.
Needs table_match_r7.csv (match_tables.py). Usage: python3 -I apply_r7.py [--apply]"""
import sys, os, re, csv, json, collections, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location('pubslib', HERE + '/../pubs_dec23d/lib.py'); _pl = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_pl)
Seeds, add_classes, WEB = _pl.Seeds, _pl.add_classes, _pl.WEB
APPLY = '--apply' in sys.argv
S14, S15 = 'EX_10_2135_CROPSCI2013_09_0601', 'EX_10_1007_S00122_015_2580_3'
SECTION = 'Population genetics'; GROUP = 'Population genetics and genome evolution'
CLS = {S14: 'Allele frequency change over release years', S15: 'Segregation distortion'}
MARK = 'moved out of Grain quality: not a trait locus (30 Dec 2026)'
UMB_EV = 'trait as reported: Grain & flour quality'
M = {r['Atlas id']: r for r in csv.DictReader(open(HERE + '/table_match_r7.csv', encoding='utf-8'))}
S = Seeds(); rep = collections.Counter(); dec = []

def note14(m):
    t = ' Corrected 30 Dec 2026 from the source paper (Cabrera 2014, Supplementary Table S1): this row is a region where allele frequency changed with year of release, not a marker-trait association for grain and flour quality.'
    if m['What the locus name is']: t += f' The locus name is not a marker: it is the {m["What the locus name is"]} (table column).'
    t += ' The PVE field is the R2 of the regression of allele frequency on release year, the p-value is that of the most significant marker of the region' + (f', and the markers are {m["Marker type (2014)"]}.' if m['Marker type (2014)'] else '.')
    return t + ' Earlier class: Grain quality.'
def note15(m):
    t = ' Corrected 30 Dec 2026 from the source paper (Cabrera 2015, Supplementary Table 3): this row is a genomic block of more than 20 cM in which allele frequencies are significantly skewed, not a marker-trait association for grain and flour quality.'
    t += f' The population is {m["Population (2015)"]} (not an association panel). The locus name is the number of markers in the block, the genetic position field is the length of the block in cM, and "favourable allele" and "donor" are the frequency and the parent of the predominant allele.'
    return t + ' Earlier class: Grain quality.'

plan = []
for src in (S14, S15):
    for fn, r in S.src(src):
        if 'disease' not in r or r['id'].startswith('PA_'): continue
        rid = r['id']
        if rid not in M: rep['record without a table match (skipped)'] += 1; continue
        if MARK in (r.get('curation') or ''): rep['already moved (skipped)'] += 1; continue
        if r['disease'] != 'Grain quality': rep['not in Grain quality (skipped): ' + r['disease']] += 1; continue
        plan.append((src, fn, r))
for src, fn, r in plan: rep['to move: ' + CLS[src]] += 1
ids = {r['id'] for _, _, r in plan}
print('\n'.join(f'{k}: {v}' for k, v in sorted(rep.items())), '\nrecords (ids):', len(ids), '| record copies:', len(plan))
pa = {s: [(fn, r) for fn, r in S.idx.get('PA_' + s, [])] for s in CLS}
print('paper entries:', {s: [(fn.split('/')[-1], r.get('disease')) for fn, r in v] for s, v in pa.items()})
if not APPLY: sys.exit('dry run: nothing written')

for src, fn, r in plan:
    m = M[r['id']]; cl = CLS[src]
    r['_disease_was'] = r.get('_disease_was') or 'Grain quality'
    r['disease'] = cl; r['trait'] = cl; r['trait_kind'] = 'named'
    r['evidence'] = f'{UMB_EV}; read from the source paper: {cl} ({"Supplementary Table S1" if src == S14 else "Supplementary Table 3"})'
    r['note'] = (r.get('note') or '').rstrip() + (note14(m) if src == S14 else note15(m))
    r['curation'] = (r.get('curation') or '') + f' | {MARK}'
    dec.append((r['id'], src, r.get('name'), 'Grain quality', cl, SECTION))
ix = open(WEB + 'index.html', encoding='utf-8').read()
ix, added = add_classes(ix, {c: SECTION for c in CLS.values()})
tail = '["Recombination and meiosis",["Recombination"]]]]];'
assert ix.count(tail) == 1 and GROUP not in ix
ix = ix.replace(tail, f'["Recombination and meiosis",["Recombination"]],["{GROUP}",["{SECTION}"]]]]];')
open(WEB + 'index.html', 'w', encoding='utf-8').write(ix); print('classes added to DIS:', added)
pad = 0
for s, v in pa.items():
    for fn, pr in v:
        if pr.get('disease') != 'Grain quality': continue
        pr['_disease_was'] = pr.get('_disease_was') or pr['disease']; pr['disease'] = CLS[s]
        pr['notes'] = (pr.get('notes') or '').rstrip() + ' Moved out of Grain quality 30 Dec 2026: the rows are ' + ('regions of allele frequency change over release years' if s == S14 else 'blocks of segregation distortion') + ', not trait loci.'; pad += 1
print('seed files written:', S.write(), '| paper entries set:', pad)
with open(HERE + '/decisions_r7.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Locus name as listed', 'Class before', 'Class now', 'Section']); w.writerows(dec)
