"""Raise the grade of records that sit at the position of an annotated gene but were left at grade D (25 Dec 2026).

Grade D means "chromosome arm or bin only, or unplaced (not drawn)". The gene-model placement of 24 Dec 2026
(curation/gene_model_positions_dec2026.py) wrote a position into each such record but did not change the grade, so the
records stayed at D and were left out of Meta-QTL, Meta-GWAS and the other analyses that skip grade D.

Rule: record is not a paper entry (PA_), grade D, has a peak or start, its reference is not "arm only", and either its curation
note says "gene model position, Dec 2026" or its locus name or marker is an IWGSC gene ID (TraesCS..G......).
New grade B, the grade of the 3,031 gene-ID records that came with a position from the owner's extraction workbook.
Run from the repo root:  python3 -I curation/gene_grade_fix_dec25_2026/raise_gene_grades.py [--dry]
"""
import json, glob, re, csv, sys, os, collections
DRY = '--dry' in sys.argv
GENE = re.compile(r'TraesCS[1-7][ABD]0[123]G\d{6,7}')
def has_pos(r): return any(r.get(k) not in (None, '', 'None') for k in ('peak', 'start'))
log = []; per_file = collections.Counter()
for fn in sorted(glob.glob('web/seed_*.json')):
    raw = open(fn, encoding='utf-8').read()
    d = json.loads(raw)
    compact = json.dumps(d, ensure_ascii=False, separators=(',', ':')) == raw.rstrip('\n')
    plain = json.dumps(d, ensure_ascii=False) == raw.rstrip('\n')
    assert compact or plain, 'unknown JSON layout: ' + fn
    ch = False
    for r in d.get('reports', []):
        if str(r.get('id', '')).startswith('PA_') or r.get('grade') != 'D' or not has_pos(r): continue
        if 'arm only' in str(r.get('ref') or ''): continue
        cur = r.get('curation') or ''
        if 'gene model position, Dec 2026' not in cur and not (GENE.search(str(r.get('name') or '')) or GENE.search(str(r.get('marker') or ''))): continue
        r['grade'] = 'B'
        r['curation'] = cur + ' | grade raised from D to B: the record is placed at an annotated gene (25 Dec 2026)'
        log.append([r['id'], r.get('name'), r.get('cls'), r.get('disease'), r.get('chr'), r.get('peak') if r.get('peak') not in (None, '') else r.get('start'), r.get('ref'), r.get('source'), 'D', 'B', os.path.basename(fn)])
        per_file[os.path.basename(fn)] += 1; ch = True
    if ch and not DRY:
        open(fn, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, separators=(',', ':')) if compact else json.dumps(d, ensure_ascii=False))
print('records raised from D to B:', len(log), '| files:', len(per_file), '| unique ids:', len({x[0] for x in log}))
print(collections.Counter(x[2] for x in log).most_common(8)); print(collections.Counter(x[3] for x in log).most_common(8))
if not DRY:
    with open('curation/gene_grade_fix_dec25_2026/grade_raised_log.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['id', 'locus', 'class', 'trait class', 'chr', 'position Mb', 'assembly', 'source', 'grade before', 'grade after', 'seed file']); w.writerows(log)
