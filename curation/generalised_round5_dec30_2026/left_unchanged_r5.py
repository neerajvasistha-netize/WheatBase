"""30 Dec 2026 round 5: lists the loci of the 138 newly downloaded papers that are still in an umbrella class after the round, with the reason.
Reads the seed files as they are now. Usage: python3 -I left_unchanged_r5.py"""
import sys, os, csv, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../pubs_dec23d')
import lib
S = lib.Seeds()
UMB = {'Other agronomic traits', 'Yield components (trait not stated)', 'Grain number (unit not stated)', 'Spike and grain traits (trait not stated)', 'Grain quality', 'Agronomic / complex trait', 'Yield-related trait (specific trait not stated in the extraction)'}
scope = {x[1]: x for x in json.load(open(HERE + '/r5_scope_new.json'))}
def ids(fn):
    p = HERE + '/' + fn
    return {r['Atlas id']: fn for r in csv.DictReader(open(p, encoding='utf-8'))} if os.path.exists(p) else {}
unm, conf, dis = ids('blocks_unmatched_r5.csv'), ids('blocks_chr_conflict_r5.csv'), ids('blocks_label_disagree_r5.csv')
read = {r['Source'] for r in csv.DictReader(open(HERE + '/blocks_decisions_r5.csv', encoding='utf-8'))}
NOTE = {
 'EX_10_2135_CROPSCI2011_03_0172': 'the records come from the table of loci screened, which gives no trait for them',
 'EX_10_1111_J_1744_7909_2010_00967_X': 'meta-QTL records that combine several traits, no single trait is stated',
 'DX_WB_B35_1698': 'review table of disease QTL; QTL names wrap across lines and the trait column is a general disease category',
 'EX_10_1111_NPH_14624': 'record names are garbled in the extraction (for example 2012, 5A+)',
 'DX_WB_B18_0862': 'candidate-gene table with no trait column',
}
out = []; seen = set()
for fn, (d, _) in S.f.items():
    for r in d['reports']:
        s = r.get('source')
        if s not in scope or r['id'] in seen or 'disease' not in r: continue
        if r['disease'] not in UMB or 'source (30 Dec 2026)' in (r.get('curation') or '') or 'from the source paper (30 Dec 2026)' in (r.get('curation') or ''): continue
        seen.add(r['id'])
        if r['id'] in conf: why = 'the table row names another chromosome than the atlas record; left unchanged (blocks_chr_conflict_r5.csv)'
        elif r['id'] in dis: why = 'the row code disagrees with the table heading; left unchanged (blocks_label_disagree_r5.csv)'
        elif r['id'] in unm: why = 'table read, but this locus could not be matched to one row (wrapped name, rotated table or name printed differently)'
        elif s in NOTE: why = NOTE[s]
        elif s in read: why = 'table read, locus not found in the table block'
        else: why = 'paper not read for this round: no table with one trait per locus was read with certainty'
        out.append([r['id'], r.get('marker') or r.get('name') or '', s, r['disease'], why])
with open(HERE + '/left_unchanged_r5.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Locus', 'Source', 'Atlas class (unchanged)', 'Why not specified']); w.writerows(sorted(out))
c = collections.Counter(x[4].split(';')[0].split(':')[0][:60] for x in out)
print(len(out), 'records left in umbrella classes in', len({x[2] for x in out}), 'sources'); [print(' ', n, k) for k, n in c.most_common()]
