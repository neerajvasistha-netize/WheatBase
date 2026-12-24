"""24 Dec 2026, owner: 'Glaucousness and cuticular wax / Spike and grain traits (trait not stated) / Grain quality: these traits are not descriptive and given
generalised ... search related papers on my Mac and do the correct trait ... do not generalise the trait'.
Every locus record that sits in one of those three classes gets ONE specific trait class, read from its own source paper (the paper's text, tables and supplementary
sheets found on the owner's Mac): its own wording, a trait code in the QTL name, the trait column or the trait code printed on the record's table row.
A locus the paper lists for several traits becomes one record per trait (ids <id>-t2, ...). Records whose paper files do not give the trait are left unchanged
and listed (left_unchanged.csv, download_list.csv) so that the paper or supplement can be added.
The page merges seed files by record id (later files replace earlier ones), so every copy of an id gets the same change and a new split id is created once.
Usage: python3 -I fix_traits.py [--apply]"""
import sys, os, re, csv, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib.util
_sp = importlib.util.spec_from_file_location('pubslib', HERE + '/../pubs_dec23d/lib.py'); _pl = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_pl)
Seeds, add_classes, fresh, WEB = _pl.Seeds, _pl.add_classes, _pl.fresh, _pl.WEB
import engine, sections, atlas_dis as D
UMB = engine.lib.UMB
APPLY = '--apply' in sys.argv
THREE = {'Glaucousness and cuticular wax', 'Spike and grain traits (trait not stated)', 'Grain quality'}
MARK = 'trait specified from the source paper (24 Dec 2026)'
ix_html = open(WEB + 'index.html', encoding='utf-8').read()
EXIST = {n for n, c, s in D.DIS}
m = re.search(r'\[("seed_cgsw\.json".*?)\]\.forEach', ix_html, re.S)
ORDER = {n: i for i, n in enumerate(re.findall(r'"(seed_[A-Za-z0-9_]+\.json)"', m.group(1)))} if m else {}
rank = lambda fn: ORDER.get(fn, -1)
S = Seeds()
rows = {r['source']: r for r in csv.DictReader(open(HERE + '/sources_in_scope.csv', encoding='utf-8'))}
groups = collections.OrderedDict()
for s in sorted(rows):
    for fn, r in S.src(s):
        if r['id'].startswith('PA_') or r.get('disease') not in THREE: continue
        groups.setdefault(r['id'], []).append((fn, r))
rep = collections.Counter(); plan = []; left = []; mapping = collections.defaultdict(int); newcls = {}
for rid, copies in groups.items():
    fn0, base = max(copies, key=lambda x: rank(x[0]))
    s = base['source']; rep['locus records (unique ids)'] += 1
    if any(MARK in (r.get('curation') or '') for fn, r in copies): rep['already specified (skipped)'] += 1; continue
    res, why = engine.resolve(base)
    if not res:
        rep['left unchanged'] += 1; left.append((rid, base.get('name'), s, base['disease'], why)); continue
    rep['specified'] += 1
    for cl, lab, how in res:
        if cl not in EXIST: newcls[cl] = sections.section(cl)
        mapping[(lab, cl, how.split(' code')[0].split(':')[0].split(' (')[0])] += 1
    if len(res) > 1: rep['split into several records'] += 1
    plan.append((s, fn0, base, copies, res))
print('\n'.join(f'{k}: {v}' for k, v in sorted(rep.items())))
print('new classes:', len(newcls), dict(collections.Counter(newcls.values())))
for c, sct in sorted(newcls.items()): print('   ', sct, '|', c)
print('classes of the specified records:', dict(collections.Counter(p[2]['disease'] for p in plan)))
with open(HERE + '/trait_to_class_map.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Trait as read from the paper', 'Atlas class', 'Class status', 'Section (new classes)', 'How read', 'Records'])
    for (lab, cl, how), n in sorted(mapping.items(), key=lambda x: (x[0][1], x[0][0])):
        w.writerow([lab, cl, 'new' if cl not in EXIST else 'existing', newcls.get(cl, ''), how, n])
with open(HERE + '/left_unchanged.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Locus', 'Source', 'Atlas class (unchanged)', 'Why not specified']); w.writerows(left)
if not APPLY: sys.exit('\ndry run: nothing written to seeds')

def clean_label(lab, cl):
    l = re.sub(r'\s+', ' ', lab).strip(' .;,')
    if re.match(r'^(the|a|an)\s', l, re.I) or re.search(r'\b(of|in|the|and)$', l, re.I) or len(l.split()) > 9 or len(l) < 2: return cl
    return l
def setrec(n, cl, lab, how, k, allw, was):
    lab = clean_label(lab, cl)
    old = (n.get('trait') or '').strip()
    n['_disease_was'] = n.get('_disease_was') or was
    n['disease'] = cl; n['trait'] = lab
    n['trait_kind'] = 'code' if re.fullmatch(r'[A-Za-z0-9_*]{1,6}', lab) else 'named'
    ev = (n.get('evidence') or '').strip()
    if not ev or any(ev == f'trait as reported: {u}' for u in UMB): n['evidence'] = f'trait as reported: {lab}; read from the source paper ({how})'
    else: n['evidence'] = ev.rstrip('; ') + f'; trait read from the source paper: {lab} ({how})'
    txt = f' Trait specified 24 Dec 2026 from the source paper: {lab} ({how}).'
    if old and old not in UMB and old.lower() != lab.lower(): txt += f' Earlier trait field: {old}.'
    if k > 1: txt += f' The paper lists this locus for {k} traits ({"; ".join(allw)}); one record per trait, and the PVE and p-value are those of the locus as printed, not trait-specific.'
    n['note'] = (n.get('note') or '').rstrip() + txt
    n['curation'] = (n.get('curation') or '') + f' | {MARK}'

have = collections.defaultdict(set)
for s in rows:
    for fn, r in S.src(s):
        if not r['id'].startswith('PA_') and 'disease' in r: have[s].add((r.get('name'), r['disease'], str(r.get('pve')), str(r.get('stat'))))
ix2, added = add_classes(ix_html, newcls); open(WEB + 'index.html', 'w', encoding='utf-8').write(ix2); print('classes added to DIS:', len(added))
newrec = 0; dups = []; samekey = []; paper_cls = collections.defaultdict(set)
for s, fn0, base, copies, res in plan:
    was = base['disease']; k = len(res); allw = [x[1] for x in res]; rid = base['id']
    for j, (cl, lab, how) in enumerate(res):
        paper_cls[s].add(cl)
        if j == 0:
            key = (base.get('name'), cl, str(base.get('pve')), str(base.get('stat')))
            if key in have[s]: samekey.append((rid, base.get('name'), s, cl, 'same locus, class, PVE and p-value as another record of this paper (kept, please check)'))
            have[s].add(key)
            for fn, r in copies: setrec(r, cl, lab, how, k, allw, was)
        else:
            key = (base.get('name'), cl, str(base.get('pve')), str(base.get('stat')))
            if key in have[s]: dups.append((rid, base.get('name'), s, cl, 'same locus, class, PVE and p-value already in the atlas')); continue
            have[s].add(key)
            m_ = 2; nid = f'{rid}-t{m_}'
            while nid in S.idx: m_ += 1; nid = f'{rid}-t{m_}'
            n = fresh(base, nid); n.pop('_disease_was', None); n['trait'] = None
            S.add(fn0, n); newrec += 1
            setrec(n, cl, lab, how, k, allw, was)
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
            pr['notes'] = re.sub(r'^\d+ records\.', f'{recs_n} records.', pr.get('notes') or '') + ' Trait specified 24 Dec 2026 from the paper.'
        else: pa_left.append((pid, pr['disease'], len(cls), len(still)))
print('seed files written:', S.write(), '| new records:', newrec, '| split duplicates not created:', len(dups), '| same-key records kept:', len(samekey), '| paper entries set:', pa_done, '| paper entries left:', len(pa_left))
for name, rows_ in (('duplicates_not_created.csv', dups), ('possible_duplicates_kept.csv', samekey)):
    with open(HERE + '/' + name, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['Atlas id', 'Locus', 'Source', 'Class', 'Note']); w.writerows(rows_)
json.dump({'pa_left': pa_left}, open(HERE + '/pa_left.json', 'w'))
