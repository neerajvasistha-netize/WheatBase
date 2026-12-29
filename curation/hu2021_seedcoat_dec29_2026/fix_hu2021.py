"""29 Dec 2026. Hu et al. (2021) Agronomy 11:227, "Consensus Genetic Linkage Map Construction Based on One Common Parental Line for QTL Mapping in Wheat" (atlas source
EX_10_3390_AGRONOMY11020227). Table 3 of the paper lists 54 QTL detections for seed coat colour brightness (CIE-L), redness (CIE-a) and yellowness (CIE-b) with flanking markers,
physical region (Mbp, IWGSC RefSeq v1.0), trial, LOD, PVE and additive effect (hu2021_table3.tsv, made by extract_table3.py). The 48 records of the extraction workbook had
- no position (grade D, so never drawn on the genome view), the chromosome in place of the marker;
- PVE/LOD columns shifted for many rows (PVE holding the LOD or the additive effect; LOD holding a map position);
- 22 continuation rows of the table (blank QTL cell = same QTL in another trial) named just "3B", "2B", ... and filed under 'Other agronomic traits';
- 6 table rows missing (qCIE-a-3A-1, qCIE-a-4B-1, four further trial rows).
This script aligns the 48 records to the table rows (chromosome, QTL name and LOD/PVE/additive value must agree), fixes every field the table gives, places each record on RefSeq v1.0 from the
paper's physical region (v2.1 and the 13 cultivars by lift-over, as for all records), and adds the 6 missing rows. Nothing is estimated: a value the table does not give stays blank.
Usage: python3 -I fix_hu2021.py [--apply]   (dry run without --apply)"""
import os, sys, re, collections
MYDIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(MYDIR + '/../pubs_dec23d'))
from lib import *
APPLY = '--apply' in sys.argv
SRC = 'EX_10_3390_AGRONOMY11020227'
G = {'a': ('Grain redness (a*)', 'seed coat colour redness (CIE-a)'), 'b': ('Grain yellowness (b*)', 'seed coat colour yellowness (CIE-b)'),
     'L': ('Grain lightness (L*)', 'seed coat colour brightness (CIE-L)')}
POP = {'Sp7A': 'Sp7A (Spitfire × Bethlehem-7AS)', 'G7A': 'G7A (Gregory × Bethlehem-7AS)'}
SITE = {'W': 'Wongan Hills 2017', 'K': 'Katanning 2017', 'GH': 'glasshouse, Murdoch University 2017', 'M': 'Manjimup 2018'}
REP = {'1': 'replicate 1', '2': 'replicate 2', 'P': 'mean of the two replicates'}
rows = []
for l in open(MYDIR + '/hu2021_table3.tsv', encoding='utf-8'):
    g, q, ch, lf, rt, cm1, cm2, a, b, trial, lod, pve, add = l.rstrip('\n').split('\t')
    rows.append(dict(g=g, q=q, ch=ch, lf=lf, rt=rt, cm1=cm1, cm2=cm2, a=float(a), b=float(b), trial=trial, lod=lod, pve=pve, add=add))
assert len(rows) == 54
rows = rows[2:] + rows[:2]            # the table text lists the two last brightness rows (7A, 7B) first; record order is a, b, L as in the table
S = Seeds()
recs = sorted({r['id']: r for fn, r in S.src(SRC) if 'disease' in r and not r['id'].startswith('PA_')}.values(), key=lambda r: r['id'])
assert len(recs) == 48, len(recs)
def num(x):
    try: return float(re.sub('[^0-9.]', '', x))
    except Exception: return None
def match(r, w):
    if r['chr'] != w['ch']: return False
    if r['name'].startswith('qCIE') and r['name'] != w['q']: return False
    lod = num(r['stat'] or ''); pv = num(r['pve'] or '')
    vals = {float(w['lod']), float(w['pve']), abs(float(w['add'].replace('−', '-')))}
    return (lod in vals) or (pv in vals)
pairs = []; missing = []; k = 0
for r in recs:
    j = k
    while j < len(rows) and not match(r, rows[j]): j += 1
    assert j < len(rows), ('no table row for', r['id'], r['name'], r['stat'], r['pve'])
    missing += rows[k:j]; pairs.append((r, rows[j])); k = j + 1
missing += rows[k:]
exp = {('qCIE-a-3A-1', 'G7A_W2'), ('qCIE-a-3B-2', 'Sp7A_GH'), ('qCIE-a-3B-2', 'G7A_W2'), ('qCIE-a-3B-2', 'G7A_WP'), ('qCIE-a-4B-1', 'Sp7A_GH'), ('qCIE-L-2B-2', 'G7A_W2')}
assert {(w['q'], w['trial']) for w in missing} == exp, [(w['q'], w['trial']) for w in missing]
print('records aligned:', len(pairs), '| table rows with no record:', len(missing))
FIRST = {}
for w in rows: FIRST.setdefault(w['q'], id(w)); w['cont'] = FIRST[w['q']] != id(w)   # False for the named (first) row of a QTL, True for blank-QTL-cell rows
def texts(w, old=None):
    pop, rest = w['trial'].split('_'); st = re.match(r'(GH|W|K|M)', rest)[1]; rep = REP.get(rest[len(st):])
    tr = f"{w['trial']} ({SITE[st]}" + (f", {rep}" if rep else '') + ')'
    gl = G[w['g']][1]
    fixed = ['position added (the extraction had none)', 'flanking markers in place of the chromosome']
    if old and old['pve'] != w['pve']: fixed.append(f"PVE corrected (extraction: {old['pve']})")
    if old and old['stat'] != f"LOD {w['lod']}": fixed.append(f"LOD corrected (extraction: {old['stat']})")
    if old and w['cont']: fixed.append('QTL name and trait restored (continuation row of the table, blank QTL cell)')
    tail = ('Corrected 29 Dec 2026 from Table 3: ' + '; '.join(fixed) + '.') if old else \
           ('Added 29 Dec 2026: this row of Table 3' + (' (continuation row, blank QTL cell)' if w['cont'] else '') + ' was missing from the extraction workbook.')
    note = (f"QTL reported by Hu et al. (2021) for {gl}. Flanking markers: {w['lf']}, {w['rt']}. Population: DH, {POP[pop]}; trial {tr}. LOD {w['lod']}; PVE {w['pve']}%; additive effect {w['add']}. "
            f"Genetic position {w['cm1']} cM on the {pop} linkage map and {w['cm2']} cM on the consensus map (Sp7A_G7A). "
            f"Physical region {w['a']:g}–{w['b']:g} Mb on IWGSC RefSeq v1.0, as printed in Table 3 of the paper. LOD threshold 3 (1000 permutations, P = 0.05). Source: Paper.pdf::Table 3. "
            f"Extraction: Codex_ReExtraction_Additional_and_Remaining_Revised.xlsx. " + tail)
    return note, f"trait as reported: {gl}; QTL {w['q']}, trial {w['trial']}, Table 3 of the paper"
def setrec(r, w, new=False):
    cls, trait = G[w['g']]
    old = None if new else {'pve': r['pve'], 'stat': r['stat']}
    if r['disease'] != cls and not r.get('_disease_was'): r['_disease_was'] = r['disease']
    r['name'] = w['q']; r['disease'] = cls; r['trait'] = trait; r['trait_kind'] = 'named'
    r['marker'] = f"{w['lf']}, {w['rt']}"; r['pve'] = w['pve']; r['stat'] = f"LOD {w['lod']}"; r['grade'] = 'B'
    put_v1(r, w['ch'], w['a'], w['b'])
    r['note'], r['evidence'] = texts(w, old)
    if new: r['curation'] = 'owner-supplied PDF, Table 3 (row missing from the extraction workbook; added 29 Dec 2026)'
    else: r['curation'] = re.sub(r' \| trait specified from the source paper \(29 Dec 2026\)', '', r['curation']) + ' | position, marker, LOD, PVE, name and trait corrected from Table 3 of the paper (29 Dec 2026)'
for r, w in pairs:
    for fn, c in S.full(r['id']): setrec(c, w)
by_grp = collections.defaultdict(lambda: None)
for r, w in pairs: by_grp[w['g']] = by_grp[w['g']] or (r['id'])
for w in missing:
    base_id = by_grp[w['g']]; fn, base = S.full(base_id)[0]
    n = fresh(base, f"EXB-HU21-{w['q']}-{w['trial']}"); n.pop('_disease_was', None)
    assert n['id'] not in S.idx
    setrec(n, w, new=True); S.add(fn, n)
# paper-list entry
for fn, pr in S.idx['PA_' + SRC]:
    pr['notes'] = ('54 records. Positions, flanking markers, LOD, PVE, QTL names and traits corrected 29 Dec 2026 from Table 3 of the paper '
                   '(physical regions on RefSeq v1.0, as printed); 6 table rows missing from the extraction were added; the three seed coat colour traits (CIE-L, CIE-a, CIE-b) each have their own class.')
tot = collections.Counter(); 
for fn, (d, _) in S.f.items():
    for r in d['reports']:
        if r.get('source') == SRC and 'disease' in r and not r['id'].startswith('PA_'): tot[(r['disease'], 'placed' if r.get('start') is not None else 'unplaced')] += 1
print(dict(tot), '| total', sum(tot.values()))
if APPLY: print('seed files written:', S.write())
else: print('dry run (no files written)')
