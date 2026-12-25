r"""Give records that are only a gene ID their own class, TG (25 Dec 2026).

A record whose locus name is just an IWGSC gene-model ID (TraesCS1D02G009500) is a gene that a paper links to a trait; it is
not a QTL, a GWAS marker-trait association (MTA), a QTN or a cloned/designated/susceptibility (major) gene. Before this
change such records carried the class of the table they came from (MTA, QTL, CG) and so were drawn, counted and analysed
with the loci of those classes (Meta-QTL, Meta-GWAS, Major genes explorer, class statistics).

Rule: not a PA_ paper entry, locus name matches ^TraesCS[1-7][ABD]0[123]G\d{6,7}$ (whole name), class MTA, QTL, QTN, CG, DG, SG or BSA
-> class TG ("Trait-linked gene (gene-model ID only)"). Records whose name is a real locus name with a gene ID in brackets or in the
marker field (QFhb.haas-2DL (TraesCS..), Stb6 with marker TraesCS..) are left alone.
The old class is written to classified_log.csv (reversible) and a note is appended to the record's curation text.
Run from the repo root:  python3 -I curation/gene_grade_fix_dec25_2026/classify_gene_records.py [--dry]
"""
import json, glob, re, csv, sys, os, collections
DRY = '--dry' in sys.argv
PURE = re.compile(r'^TraesCS[1-7][ABD]0[123]G\d{6,7}$', re.I)
OLD = {'MTA', 'QTL', 'QTN', 'CG', 'DG', 'SG', 'BSA'}
log = []; per = collections.Counter()
for fn in sorted(glob.glob('web/seed_*.json')):
    raw = open(fn, encoding='utf-8').read()
    d = json.loads(raw)
    compact = json.dumps(d, ensure_ascii=False, separators=(',', ':')) == raw.rstrip('\n')
    plain = json.dumps(d, ensure_ascii=False) == raw.rstrip('\n')
    assert compact or plain, 'unknown JSON layout: ' + fn
    ch = False
    for r in d.get('reports', []):
        if str(r.get('id', '')).startswith('PA_') or r.get('cls') not in OLD: continue
        if not PURE.match(str(r.get('name') or '').strip()): continue
        old = r['cls']; r['cls'] = 'TG'
        r['curation'] = (r.get('curation') or '') + ' | class changed from %s to TG: the record is a gene ID only, not a locus (25 Dec 2026)' % old
        log.append([r['id'], r['name'], old, 'TG', r.get('disease'), r.get('chr'), r.get('grade'), r.get('source'), os.path.basename(fn)])
        per[os.path.basename(fn)] += 1; ch = True
    if ch and not DRY:
        open(fn, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, separators=(',', ':')) if compact else json.dumps(d, ensure_ascii=False))
print('records given class TG:', len(log), '| files:', len(per), '| unique ids:', len({x[0] for x in log}))
print(collections.Counter(x[2] for x in log))
if not DRY:
    with open('curation/gene_grade_fix_dec25_2026/classified_log.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh); w.writerow(['id', 'locus', 'class before', 'class after', 'trait class', 'chr', 'grade', 'source', 'seed file']); w.writerows(log)
