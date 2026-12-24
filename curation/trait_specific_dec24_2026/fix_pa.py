"""Paper-list entries (PA_<source>) of papers whose loci were all specified: one trait for the paper when all its loci agree; when the paper reports several traits
the class of the most frequent one, with all the traits named in the notes. Papers that still have unresolved loci are left for the next round (download list)."""
import sys, os, re, csv, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib.util
_sp = importlib.util.spec_from_file_location('pubslib', HERE + '/../pubs_dec23d/lib.py'); _pl = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_pl)
Seeds = _pl.Seeds
THREE = {'Glaucousness and cuticular wax', 'Spike and grain traits (trait not stated)', 'Grain quality'}
MARK = 'trait specified from the source paper (24 Dec 2026)'
S = Seeds(); out = []; n_one = n_multi = n_left = 0
for pid in sorted(k for k in S.idx if k.startswith('PA_')):
    s = pid[3:]
    recs = {}
    for fn, r in S.src(s):
        if r['id'].startswith('PA_') or 'disease' not in r: continue
        recs[r['id']] = r
    if not recs: continue
    for fn, pr in S.idx[pid]:
        if pr.get('disease') not in THREE: continue
        still = [r for r in recs.values() if r['disease'] in THREE]
        if still: n_left += 1; continue
        cnt = collections.Counter(r['disease'] for r in recs.values() if MARK in (r.get('curation') or ''))
        if not cnt: continue
        top = cnt.most_common(1)[0][0]
        pr['_disease_was'] = pr.get('_disease_was') or pr['disease']; pr['disease'] = top
        extra = 'Trait specified 24 Dec 2026 from the paper.'
        if len(cnt) > 1:
            n_multi += 1
            extra = f'Trait specified 24 Dec 2026 from the paper. The paper reports loci for {len(cnt)} traits: ' + '; '.join(f'{c} ({n})' for c, n in cnt.most_common(10)) + ('; ...' if len(cnt) > 10 else '') + '. Paper class is the most frequent trait.'
        else: n_one += 1
        pr['notes'] = re.sub(r'\s*Trait specified 24 Dec 2026 from the paper\.$', '', pr.get('notes') or '') + ' ' + extra
        out.append((pid, top, len(cnt)))
print('single-trait papers set:', n_one, '| multi-trait papers set:', n_multi, '| left (unresolved loci):', n_left)
print('seed files written:', S.write())
with open(HERE + '/paper_entries_set.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Paper entry', 'Class set', 'Traits in paper']); w.writerows(out)
