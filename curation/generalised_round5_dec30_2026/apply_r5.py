"""30 Dec 2026 round 5: applies the decisions of blocks_decisions_r5.csv (table-block reader, blocks_r5.py) and codes_decisions_r5.csv (per-paper trait codes, r5_curated.CODES) to the seed files.
The apply half is the one of ../generalised_round4_dec29_2026/fix_gen_r4.py: the record keeps its id and its first trait; a locus listed for several traits gets one record per trait (id <id>-t2, ...);
records that an earlier round had put in a wrong class (r5_curated.CORRECT_WHY) are corrected and say so in their note. Usage: python3 -I apply_r5.py [--apply]"""
import sys, os, re, csv, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.abspath(HERE + '/../trait_specific_dec24_2026'); sys.path.insert(0, ENG); os.chdir(ENG)
import importlib.util
_sp = importlib.util.spec_from_file_location('pubslib', ENG + '/../pubs_dec23d/lib.py'); _pl = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_pl)
Seeds, add_classes, fresh, WEB = _pl.Seeds, _pl.add_classes, _pl.fresh, _pl.WEB
import engine, sections, atlas_dis as D
sys.path.insert(0, HERE); import r5_curated
sections.EXPLICIT.update(r5_curated.NEWC)
UMB = engine.lib.UMB
APPLY = '--apply' in sys.argv
THREE = {'Other agronomic traits', 'Yield components (trait not stated)', 'Grain number (unit not stated)', 'Spike and grain traits (trait not stated)', 'Grain quality'}
UMB |= {'Agronomic / complex trait', 'Yield-related trait (specific trait not stated in the extraction)'}
MARK = 'trait specified from the source paper (30 Dec 2026)'
ix_html = open(WEB + 'index.html', encoding='utf-8').read()
EXIST = {n for n, c, s in D.DIS}
m = re.search(r'\[("seed_cgsw\.json".*?)\]\.forEach', ix_html, re.S)
ORDER = {n: i for i, n in enumerate(re.findall(r'"(seed_[A-Za-z0-9_]+\.json)"', m.group(1)))} if m else {}
rank = lambda fn: ORDER.get(fn, -1)
S = Seeds()
DECS = []
for fnm in ('blocks_decisions_r5.csv', 'codes_decisions_r5.csv'):
    if os.path.exists(HERE + '/' + fnm):
        for r in csv.DictReader(open(HERE + '/' + fnm, encoding='utf-8')): DECS.append((r['Atlas id'], r['Source'], r['Atlas class'], r['Trait as printed'], r['How read']))
bylocus = collections.OrderedDict()
for rid, s, cl, lab, how in DECS: bylocus.setdefault(rid, []).append((cl, lab, how))
rep = collections.Counter(); plan = []; newcls = {}; mapping = collections.defaultdict(int); dec = []
for rid, res in bylocus.items():
    copies = S.full(rid)
    if not copies: rep['id not found'] += 1; continue
    fn0, base = max(copies, key=lambda x: rank(x[0])); s = base.get('source')
    if MARK in (base.get('curation') or ''): rep['already specified in round 5 (skipped)'] += 1; continue
    was_cls = base['disease']
    if was_cls not in THREE and was_cls not in r5_curated.CORRECT_WHY: rep['record is in a specific class that round 5 does not correct (skipped)'] += 1; continue
    rep['specified' if was_cls in THREE else 'corrected'] += 1
    if len(res) > 1: rep['split into several records'] += 1
    for cl, lab, how in res:
        if cl not in EXIST: newcls[cl] = sections.section(cl)
        mapping[(lab, cl, how)] += 1; dec.append((rid, s, base.get('name'), was_cls, lab, cl, how))
    plan.append((s, fn0, base, copies, res))
print('\n'.join(f'{k}: {v}' for k, v in sorted(rep.items())))
print('new classes:', len(newcls), dict(collections.Counter(newcls.values())))
for c, sct in sorted(newcls.items()): print('   ', sct, '|', c)
with open(HERE + '/trait_to_class_map_r5.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Trait as read from the paper', 'Atlas class', 'Class status', 'Section (new classes)', 'How read', 'Records'])
    for (lab, cl, how), n in sorted(mapping.items(), key=lambda x: (x[0][1], x[0][0])): w.writerow([lab, cl, 'new' if cl not in EXIST else 'existing', newcls.get(cl, ''), how, n])
with open(HERE + '/decisions_r5.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Locus', 'Class before', 'Trait as read', 'Atlas class', 'How read']); w.writerows(dec)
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
    txt = f' Trait specified 30 Dec 2026 from the source paper: {lab} ({how}).' + (' Corrects the earlier class ' + was + ': ' + r5_curated.CORRECT_WHY[was] + '.' if was in r5_curated.CORRECT_WHY else '')
    if old and old not in UMB and old.lower() != lab.lower(): txt += f' Earlier trait field: {old}.'
    if k > 1: txt += f' The paper lists this locus for {k} traits ({"; ".join(allw)}); one record per trait, and the PVE and p-value are those of the locus as printed, not trait-specific.'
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
            pr['notes'] = re.sub(r'^\d+ records\.', f'{recs_n} records.', pr.get('notes') or '') + ' Trait specified 30 Dec 2026 from the paper.'
        else: pa_left.append((pid, pr['disease'], len(cls), len(still)))
print('seed files written:', S.write(), '| new records:', newrec, '| split duplicates not created:', len(dups), '| same-key records kept:', len(samekey), '| paper entries set:', pa_done, '| paper entries left:', len(pa_left))
for name, rows_ in (('duplicates_not_created_r5.csv', dups), ('possible_duplicates_kept_r5.csv', samekey)):
    with open(HERE + '/' + name, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['Atlas id', 'Locus', 'Source', 'Class', 'Note']); w.writerows(rows_)
json.dump({'pa_left': pa_left}, open(HERE + '/pa_left_r5.json', 'w'))
