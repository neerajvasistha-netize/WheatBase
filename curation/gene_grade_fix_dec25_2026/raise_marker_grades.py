r"""Raise grade D to C for records that were placed from markers but kept grade D (25 Dec 2026, owner's go-ahead).

Grade D means "chromosome arm or bin only, or unplaced (not drawn)". The placement scripts of Dec 2026 wrote a physical position into
records but set the grade only when it was empty, so records that already had D stayed D, were shown as not placed and were left out
of Meta-QTL / Meta-GWAS (physBasis returns null for D). Grade C is the grade those scripts give a record they place (marker position).

Rule: not a PA_ entry, grade D, has a peak or start, reference is not "arm only", and the curation note names one of the placement
methods: SNP probe alignment, marker file placement, DArT tag alignment, Axiom probe position, or "taken from the marker name".
Left at D (listed in kept_at_D.csv for review): hand-curated or auto-placed records whose note names none of these methods.
A record id can sit in several seed files (a later file corrects an earlier one), so the ids to change are taken from a dump of the loaded page: only
records whose final state is grade D with a position are touched.
Run from the repo root:  python3 -I curation/gene_grade_fix_dec25_2026/raise_marker_grades.py <dump dir> [--dry]
"""
import json, glob, csv, sys, os, collections
DRY = '--dry' in sys.argv
DUMP = [a for a in sys.argv[1:] if not a.startswith('--')][0]
TAGS = ('SNP probe', 'marker file', 'DArT', 'Axiom', 'taken from the marker name')
def has_pos(r):
    for k in ('peak', 'start'):
        v = r.get(k)
        if v not in (None, '', 'None'): return True
    return False
def has_pos0(r):
    return any(r.get(k) not in (None, '', 'None') for k in ('peak', 'start'))
FINAL = set()
for f in sorted(glob.glob(DUMP + '/part*.json')):
    for r in json.load(open(f)):
        if not str(r['id']).startswith('PA_') and r.get('grade') == 'D' and has_pos0(r): FINAL.add(r['id'])
log = []; kept = []; per = collections.Counter(); how = collections.Counter()
for fn in sorted(glob.glob('web/seed_*.json')):
    raw = open(fn, encoding='utf-8').read(); d = json.loads(raw)
    compact = json.dumps(d, ensure_ascii=False, separators=(',', ':')) == raw.rstrip('\n')
    assert compact or json.dumps(d, ensure_ascii=False) == raw.rstrip('\n'), 'unknown JSON layout: ' + fn
    ch = False
    for r in d.get('reports', []):
        if str(r.get('id', '')).startswith('PA_') or r.get('grade') != 'D' or not has_pos(r) or r['id'] not in FINAL: continue
        if str(r.get('ref') or '').startswith('arm only'):
            kept.append([r['id'], r.get('name'), r.get('cls'), r.get('disease'), r.get('chr'), r.get('ref'), (r.get('curation') or '')[:90], os.path.basename(fn)]); continue
        cur = r.get('curation') or ''; t = [x for x in TAGS if x in cur]
        if not t:
            kept.append([r['id'], r.get('name'), r.get('cls'), r.get('disease'), r.get('chr'), r.get('ref'), cur[:90], os.path.basename(fn)]); continue
        r['grade'] = 'C'
        r['curation'] = cur + ' | grade raised from D to C: the record carries a marker-derived position (25 Dec 2026)'
        log.append([r['id'], r.get('name'), r.get('cls'), r.get('disease'), r.get('chr'), r.get('ref'), t[0], r.get('source'), 'D', 'C', os.path.basename(fn)])
        per[os.path.basename(fn)] += 1; how[t[0]] += 1; ch = True
    if ch and not DRY:
        open(fn, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, separators=(',', ':')) if compact else json.dumps(d, ensure_ascii=False))
print('raised D to C:', len(log), '| unique ids:', len({x[0] for x in log}), '| files:', len(per)); print(how)
print('kept at D (have a position):', len({x[0] for x in kept}))
if not DRY:
    with open('curation/gene_grade_fix_dec25_2026/grade_C_raised_log.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['id', 'locus', 'class', 'trait class', 'chr', 'assembly', 'placement method', 'source', 'grade before', 'grade after', 'seed file']); w.writerows(log)
    with open('curation/gene_grade_fix_dec25_2026/kept_at_D.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['id', 'locus', 'class', 'trait class', 'chr', 'assembly', 'curation note (start)', 'seed file']); w.writerows(kept)
