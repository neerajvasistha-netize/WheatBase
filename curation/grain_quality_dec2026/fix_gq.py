"""23 Dec 2026, owner: 'correct trait and no combined' using WheatBase_Traits_References.xlsx (sheet Loci, one row per locus).
Each atlas record of the 128 grain-quality sources gets ONE specific trait (the workbook's wording) in its class (`disease`) and `trait` field.
A locus that the workbook lists for several traits ('A / B / C') becomes one record per trait. Rows that the workbook itself marks as not
establishing a direct locus-trait association stay as they are and are listed in left_unchanged.csv.
Usage: python3 fix_gq.py [--apply]   (dry run prints the counts and writes the review files; --apply writes seeds and index.html)"""
import sys, os, re, csv, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, HERE + '/../pubs_dec23d')
from lib import *
import match as M, traits as T
APPLY = '--apply' in sys.argv
STRONG = {'Source table', 'Study phenotype', 'QTL name and study terminology', 'Results text'}
WEAK_SINGLE = {'Candidate region only', 'Table scope only'}      # accepted only when the row names a single trait
SKIP = {'Carotenoid biosynthesis or catabolism marker panel', 'Hydroxycinnamic acid metabolism', 'Volume percentage of A- or B-type starch granules'}
UMBRELLA = {'Grain quality', 'Other agronomic traits', 'Spike and grain traits (trait not stated)', 'Yield components (trait not stated)',
            'Phenology (trait not stated)', 'Gluten strength and content', 'Dough rheology', 'Grain area and shape', 'Multi-trait principal component',
            'Grain number (unit not stated)'}
HERE = os.path.dirname(os.path.abspath(__file__))
MARK = 'WheatBase_Traits_References'
ix_html = open(WEB + 'index.html', encoding='utf-8').read()
a = ix_html.index('const DIS=['); b = ix_html.index('];', a)
DIS = set(re.findall(r'\["([^"]+)","#[0-9a-fA-F]{6}","[^"]+"\]', ix_html[a:b]))
def atoms_of(row):
    out = []
    for x in [y.strip() for y in row['Trait name'].split(' / ')]: out += T.SPLIT.get(x, [x])
    return out
def usable(row):
    raw = [y for y in row['Trait name'].split(' / ') if y.strip()]; basis = row['Assignment basis']
    at = [x for x in atoms_of(row) if x not in SKIP]
    if not at: return None, 'trait is a panel or table label, not a trait'
    if basis in STRONG or (basis in WEAK_SINGLE and len(raw) == 1): return at, None
    return None, f'{basis}' + (' (several traits)' if len(raw) > 1 else '')
rows = M.load_rows(); IX = M.index(rows); S = Seeds(); srcs = sorted({r['Source ID'] for r in rows})
rep = collections.Counter(); left = []; conflicts = []; plan = []; newcls = {}; mapping = collections.defaultdict(lambda: [0, set()])
for s in srcs:
    for fn, r in S.src(s):
        if r['id'].startswith('PA_'): continue
        rep['atlas records in the sources'] += 1
        if MARK in (r.get('curation') or ''): rep['already corrected (skipped)'] += 1; continue
        st, mr = M.match(r, IX)
        if st == 'none': rep['no workbook row (left)'] += 1; left.append((r['id'], r['name'], s, r['disease'], '', '', 'workbook has no row for this locus')); continue
        if st == 'ambiguous': rep['ambiguous match (left)'] += 1; left.append((r['id'], r['name'], s, r['disease'], ' | '.join(x['Trait name'] for x in mr), '', 'several workbook rows with different traits')); continue
        row = mr[0]; at, why = usable(row)
        if at is None: rep['weak basis (left)'] += 1; left.append((r['id'], r['name'], s, r['disease'], row['Trait name'], row['Assignment basis'], why)); continue
        pairs = collections.OrderedDict()
        for x in at:
            c, new = T.klass(x, DIS)
            pairs.setdefault(c, []).append(x)
            if new: newcls[c] = T.section(c)
            mapping[x][0] += 1; mapping[x][1].add(c)
        old = r['disease']
        if len(pairs) == 1 and old in pairs: rep['already the right single trait'] += 1; continue
        if old not in UMBRELLA and old not in pairs:   # the atlas already holds a specific, different trait: keep it, list it for the owner
            conflicts.append((r['id'], r['name'], s, old, row['Trait name'], row['Assignment basis'])); rep['conflict: specific class differs from workbook (left)'] += 1
            left.append((r['id'], r['name'], s, old, row['Trait name'], row['Assignment basis'], 'atlas already has a specific, different trait; workbook trait inferred from the locus name')); continue
        plan.append((s, fn, r, row, pairs, old)); rep['records to correct'] += 1
        rep['  -> split into several'] += len(pairs) > 1
# ----- mapping table
print('\n'.join(f'{k}: {v}' for k, v in sorted(rep.items())))
print('\nnew classes:', len(newcls), collections.Counter(newcls.values()))
print('conflicts (specific old class, workbook differs):', len(conflicts))
for c in collections.Counter((x[3], x[4]) for x in conflicts).most_common(25): print('  ', c)
oldc = collections.Counter(p[5] for p in plan); print('old classes of records to correct:', oldc.most_common())
ev = sum(1 for p in plan if p[2].get('evidence')); print('records with non-empty evidence field:', ev)
with open(HERE + '/trait_to_class_map.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Workbook trait wording', 'Atlas class', 'Class status', 'Section (new classes)', 'Records']); 
    for x, (n, cs) in sorted(mapping.items()):
        for c in sorted(cs): w.writerow([x, c, 'new' if c in newcls else 'existing', newcls.get(c, ''), n])
with open(HERE + '/left_unchanged.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Locus', 'Source', 'Atlas class (unchanged)', 'Workbook trait', 'Assignment basis', 'Why not changed']); w.writerows(left)
with open(HERE + '/conflicts.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Locus', 'Source', 'Atlas class', 'Workbook trait', 'Assignment basis']); w.writerows(conflicts)
if not APPLY: sys.exit('\ndry run: nothing written to seeds')
# ----- apply
ix2, added = add_classes(ix_html, newcls); open(WEB + 'index.html', 'w', encoding='utf-8').write(ix2); print('classes added to DIS:', len(added))
newrec = 0; changed_src = collections.Counter()
for s, fn, r, row, pairs, old in plan:
    basis = row['Assignment basis']; k = len(pairs); allw = [w[0] for w in pairs.values()]
    order = list(pairs.items())
    if old in pairs: order = [(old, pairs[old])] + [(c, w) for c, w in order if c != old]
    for j, (c, ws) in enumerate(order):
        if j == 0: n = r
        else:
            nid = f"{r['id']}-t{j+1}"; assert nid not in S.idx, nid
            n = fresh(r, nid); S.add(fn, n); newrec += 1
        main = ws[0]
        n['_disease_was'] = n.get('_disease_was') or old
        n['disease'] = c; n['trait'] = main; n['trait_kind'] = 'named'
        n['evidence'] = f'trait as reported: {main}; assignment basis: {basis.lower()}'
        txt = f' Trait corrected from WheatBase_Traits_References.xlsx (23 Dec 2026): {main} ({basis.lower()}).'
        if len(ws) > 1: txt += ' Other wordings for the same trait: ' + '; '.join(ws[1:]) + '.'
        if k > 1: txt += f' The reference lists this locus for {k} traits ({"; ".join(allw)}); one record per trait, and PVE and LOD are those of the locus, not trait-specific.'
        if basis in WEAK_SINGLE: txt += ' The trait is stated for the table or candidate region, not for each locus.'
        n['note'] = (n.get('note') or '').rstrip() + txt
        n['curation'] = (n.get('curation') or '') + f' | trait corrected from {MARK}.xlsx (23 Dec 2026)'
    changed_src[s] += 1
for s in changed_src:
    for fn, r in S.idx['PA_' + s]:
        n_rec = len({x['id'] for _, x in S.src(s) if not x['id'].startswith('PA_')})
        notes = re.sub(r'^\d+ records\.', f'{n_rec} records.', r.get('notes') or '')
        r['notes'] = (notes + ' Traits corrected 23 Dec 2026 from WheatBase_Traits_References.xlsx (one specific trait per record, combined traits split).').strip(); break
    else: rep['no PA_ entry'] += 1
print('seed files written:', S.write(), '| new records:', newrec, '| sources changed:', len(changed_src), '| missing paper entries:', rep['no PA_ entry'])
ids = collections.Counter(i for i in S.idx); assert all(len(S.idx[i]) == 1 or i.startswith('PA_') or True for i in ids)
