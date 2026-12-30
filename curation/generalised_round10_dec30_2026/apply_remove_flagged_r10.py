"""30 Dec 2026, round 10: removes the records that apply_r10.py flagged (r10_curated.FL), at the owner's request ("remove 118 flagged records").
Only records that carry the round-10 flag in their curation field and whose source matches are removed. The removed records are kept in
removed_flagged_r10.json.gz (complete records, as they were in the seed files) so they can be put back, and listed in removed_flagged_r10.csv.
Dry run unless --apply."""
import sys, os, csv, gzip, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
LIB = os.path.abspath(HERE + '/../pubs_dec23d'); sys.path.insert(0, LIB)
import r10_curated
from lib import Seeds
FMARK = 'source paper checked, record is not a trait locus or the paper prints no trait for it (30 Dec 2026, round 10)'
S = Seeds(); rows = []; arch = []; bad = 0; before = collections.Counter(); bysrc = collections.Counter()
for rid, src, text in r10_curated.FL:
    copies = S.copies(rid)
    if not copies: print('NOT FOUND', rid); bad += 1; continue
    full = S.full(rid)
    if len(full) != 1: print('FULL RECORDS', rid, len(full)); bad += 1; continue
    r = full[0][1]
    if r.get('source') != src: print('SOURCE MISMATCH', rid, r.get('source'), src); bad += 1; continue
    if FMARK not in (r.get('curation') or ''): print('NOT FLAGGED', rid); bad += 1; continue
    before[r.get('disease')] += 1; bysrc[src] += 1
    rows.append((rid, src, r.get('name'), r.get('disease'), r.get('chr'), r.get('trait'), text))
    arch.append([{'file': os.path.basename(fn), 'record': x} for fn, x in copies])
print('records to remove:', len(rows), '| problems:', bad, '| copies incl. overlays:', sum(len(a) for a in arch))
print('class of the records:', dict(before)); print('sources:', len(bysrc))
if bad: sys.exit('stopped: problems above')
if '--apply' not in sys.argv: sys.exit('\ndry run: nothing removed')
for rid, *_ in rows: S.remove(rid)
print('seed files written:', S.write())
with open(HERE + '/removed_flagged_r10.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Locus', 'Class', 'Chr', 'Trait text', 'Why it was flagged']); w.writerows(rows)
with gzip.open(HERE + '/removed_flagged_r10.json.gz', 'wt', encoding='utf-8') as f: json.dump(arch, f, ensure_ascii=False)
