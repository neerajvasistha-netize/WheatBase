"""30 Dec 2026 round 10: applies the decisions of r10_curated.D (traits read from the source papers of the records that were still in the class Grain quality) to the seed files,
and flags the records of r10_curated.FL (the paper was read and prints no trait for the record, or the record is not a locus of the paper; their class is not changed).
Same apply half as ../generalised_round9_dec30_2026/apply_r9.py: the record keeps its id and its first trait; a locus listed for several traits gets one record per trait (id <id>-t2, ...);
a record that an earlier round had put in a wrong class is corrected and says why in its note (the reason is given with each decision in r10_curated.py).
Usage: python3 -I apply_r10.py [--apply]"""
import sys, os, re, csv, json, collections, copy
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.abspath(HERE + '/../trait_specific_dec24_2026'); sys.path.insert(0, ENG); os.chdir(ENG)
import importlib.util
_sp = importlib.util.spec_from_file_location('pubslib', ENG + '/../pubs_dec23d/lib.py'); _pl = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_pl)
Seeds, add_classes, fresh, WEB = _pl.Seeds, _pl.add_classes, _pl.fresh, _pl.WEB
import engine, sections, atlas_dis as D
sys.path.insert(0, HERE); import r10_curated
sections.EXPLICIT.update(r10_curated.NEWC)
UMB = set(engine.lib.UMB)
APPLY = '--apply' in sys.argv
THREE = set(r10_curated.UMB)
UMB |= {'Agronomic / complex trait', 'Yield-related trait (specific trait not stated in the extraction)'}
MARK = 'trait specified from the source paper (30 Dec 2026, round 10)'
ix_html = open(WEB + 'index.html', encoding='utf-8').read()
EXIST = {n for n, c, s in D.DIS}
m = re.search(r'\[("seed_cgsw\.json".*?)\]\.forEach', ix_html, re.S)
ORDER = {n: i for i, n in enumerate(re.findall(r'"(seed_[A-Za-z0-9_]+\.json)"', m.group(1)))} if m else {}
rank = lambda fn: ORDER.get(fn, -1)
S = Seeds()
bylocus = collections.OrderedDict()
for rid, s, cl, lab, how, why, extra, before in r10_curated.D: bylocus.setdefault(rid, []).append((cl, lab, how, why, extra, before, s))
rep = collections.Counter(); plan = []; newcls = {}; mapping = collections.defaultdict(int); dec = []
for rid, res in bylocus.items():
    copies = S.full(rid)
    if not copies: rep['id not found'] += 1; print('NOT FOUND', rid); continue
    fn0, base = max(copies, key=lambda x: rank(x[0])); s = base.get('source')
    if s != res[0][6]: rep['source differs from the decision (skipped)'] += 1; print('SOURCE MISMATCH', rid, s, res[0][6]); continue
    if MARK in (base.get('curation') or ''): rep['already specified in round 10 (skipped)'] += 1; continue
    was_cls = base['disease']
    if was_cls not in res[0][5]: rep['record is in a class the decision does not expect (skipped)'] += 1; print('CLASS MISMATCH', rid, was_cls, res[0][5]); continue
    corr = bool(res[0][3])
    rep['corrected' if corr else 'specified'] += 1
    if len(res) > 1: rep['split into several records'] += 1
    for cl, lab, how, why, extra, before, _ in res:
        if cl not in EXIST: newcls[cl] = sections.section(cl)
        mapping[(lab, cl, how)] += 1; dec.append((rid, s, base.get('name'), was_cls, lab, cl, how, why))
    plan.append((s, fn0, base, copies, res))
print('\n'.join(f'{k}: {v}' for k, v in sorted(rep.items())))
print('new classes:', len(newcls), dict(collections.Counter(newcls.values())))
for c, sct in sorted(newcls.items()): print('   ', sct, '|', c)
with open(HERE + '/trait_to_class_map_r10.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Trait as read from the paper', 'Atlas class', 'Class status', 'Section (new classes)', 'How read', 'Records'])
    for (lab, cl, how), n in sorted(mapping.items(), key=lambda x: (x[0][1], x[0][0])): w.writerow([lab, cl, 'new' if cl not in EXIST else 'existing', newcls.get(cl, ''), how, n])
with open(HERE + '/decisions_r10.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Locus', 'Class before', 'Trait as read', 'Atlas class', 'How read', 'Why the earlier class is corrected']); w.writerows(dec)
if not APPLY: sys.exit('\ndry run: nothing written to seeds')

def clean_label(lab, cl):
    l = re.sub(r'\s+', ' ', lab).strip(' .;,')
    if re.match(r'^(the|a|an)\s', l, re.I) or re.search(r'\b(of|in|the|and)$', l, re.I) or len(l.split()) > 9 or len(l) < 2: return cl
    return l
def setrec(n, cl, lab, how, k, allw, was, why, extra):
    lab = clean_label(lab, cl)
    old = (n.get('trait') or '').strip()
    n['_disease_was'] = n.get('_disease_was') or was
    n['disease'] = cl; n['trait'] = lab
    n['trait_kind'] = 'code' if re.fullmatch(r'[A-Za-z0-9_*]{1,6}', lab) else 'named'
    ev = (n.get('evidence') or '').strip()
    if not ev or any(ev == f'trait as reported: {u}' for u in UMB): n['evidence'] = f'trait as reported: {lab}; read from the source paper ({how})'
    else: n['evidence'] = ev.rstrip('; ') + f'; trait read from the source paper: {lab} ({how})'
    txt = f' Trait specified 30 Dec 2026 from the source paper: {lab} ({how}).' + (f' Corrects the earlier class {was}: {why}.' if why else '')
    if old and old not in UMB and old.lower() != lab.lower(): txt += f' Earlier trait field: {old}.'
    if k > 1: txt += f' The paper lists this locus for {k} traits ({"; ".join(allw)}); one record per trait, and the PVE and p-value are those of the locus as printed, not trait-specific.'
    if extra: txt += ' ' + extra
    n['note'] = (n.get('note') or '').rstrip() + txt
    n['curation'] = (n.get('curation') or '') + f' | {MARK}'

rows = {p_[0]: 1 for p_ in plan}
have = collections.defaultdict(set)
for s in rows:
    for fn, r in S.src(s):
        if not r['id'].startswith('PA_') and 'disease' in r: have[s].add((r.get('name'), r['disease'], str(r.get('pve')), str(r.get('stat'))))
ix2, added = add_classes(ix_html, newcls); open(WEB + 'index.html', 'w', encoding='utf-8').write(ix2); print('classes added to DIS:', len(added))
newrec = 0; dups = []; samekey = []; paper_cls = collections.defaultdict(set)
for s, fn0, base, copies, res in plan:
    was = base['disease']; k = len(res); allw = [x[1] for x in res]; rid = base['id']
    orig = copy.deepcopy(base)  # the record as it was, so that each further-trait record starts from it and not from the first trait's updated copy
    for j, (cl, lab, how, why, extra, before, _) in enumerate(res):
        paper_cls[s].add(cl)
        key = (base.get('name'), cl, str(base.get('pve')), str(base.get('stat')))
        if j == 0:
            if key in have[s]: samekey.append((rid, base.get('name'), s, cl, 'same locus, class, PVE and p-value as another record of this paper (kept, please check)'))
            have[s].add(key)
            for fn, r in copies: setrec(r, cl, lab, how, k, allw, was, why, extra)
        else:
            if key in have[s]: dups.append((rid, base.get('name'), s, cl, 'same locus, class, PVE and p-value already in the atlas')); continue
            have[s].add(key)
            m_ = 2; nid = f'{rid}-t{m_}'
            while nid in S.idx: m_ += 1; nid = f'{rid}-t{m_}'
            n = fresh(orig, nid); n.pop('_disease_was', None); n['trait'] = None
            S.add(fn0, n); newrec += 1
            setrec(n, cl, lab, how, k, allw, was, why, extra)

# ---- records that are only flagged (class not changed)
FMARK = 'source paper checked, record is not a trait locus or the paper prints no trait for it (30 Dec 2026, round 10)'
fl_done = 0; fl_skip = collections.Counter(); fl_rows = []
assert not ({f[0] for f in r10_curated.FL} & set(bylocus)), 'a record is both decided and flagged'
for rid, src, text in r10_curated.FL:
    copies = S.full(rid)
    if not copies: fl_skip['id not found'] += 1; print('FLAG NOT FOUND', rid); continue
    for fn, r in copies:
        if r.get('source') != src: fl_skip['source differs'] += 1; print('FLAG SOURCE MISMATCH', rid, r.get('source'), src); continue
        if FMARK in (r.get('curation') or ''): fl_skip['already flagged'] += 1; continue
        r['note'] = (r.get('note') or '').rstrip() + ' ' + text
        r['curation'] = (r.get('curation') or '') + f' | {FMARK}'
        fl_done += 1
    fl_rows.append((rid, src, copies[0][1].get('name'), copies[0][1].get('disease'), text))
print('flagged record copies:', fl_done, dict(fl_skip))
with open(HERE + '/flagged_not_changed_r10.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Locus', 'Class (unchanged)', 'What the paper shows']); w.writerows(fl_rows)
# paper-list entries (PA_<source>)
pa_done = 0; pa_left = []
for s in sorted(rows):
    pid = 'PA_' + s
    if pid not in S.idx: continue
    cls = paper_cls.get(s, set())
    still = [r for fn, r in S.src(s) if not r['id'].startswith('PA_') and r.get('disease') in THREE]
    recs_n = len({r['id'] for fn, r in S.src(s) if not r['id'].startswith('PA_') and 'disease' in r})
    for fn, pr in S.idx[pid]:
        if pr.get('disease') not in THREE: continue
        if len(cls) == 1 and not still:
            pr['_disease_was'] = pr.get('_disease_was') or pr['disease']; pr['disease'] = next(iter(cls)); pa_done += 1
            pr['notes'] = re.sub(r'^\d+ records\.', f'{recs_n} records.', pr.get('notes') or '') + ' Trait specified 30 Dec 2026 from the paper.'
        else: pa_left.append((pid, pr['disease'], len(cls), len(still)))
print('seed files written:', S.write(), '| new records:', newrec, '| split duplicates not created:', len(dups), '| same-key records kept:', len(samekey), '| paper entries set:', pa_done, '| paper entries left:', len(pa_left))
for name, rows_ in (('duplicates_not_created_r10.csv', dups), ('possible_duplicates_kept_r10.csv', samekey)):
    with open(HERE + '/' + name, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['Atlas id', 'Locus', 'Source', 'Class', 'Note']); w.writerows(rows_)
json.dump({'pa_left': pa_left}, open(HERE + '/pa_left_r10.json', 'w'))
