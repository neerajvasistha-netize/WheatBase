"""29 Dec 2026 round 4 (copy of ../generalised_round3_dec26_2026/fix_gen_r3.py): trait codes read by hand from the paper text (r4_curated.py), definitions re-checked by verify_r4.py, decisions re-checked in this script (second check). Original round 3 text: 26 Dec 2026 round 3: the papers and supplementary files the owner added to the Mac folder WheatBase_generalised_traits (text merged by merge_texts.py). Same reader and rules as ../generalised_resolve_dec25_2026/fix_gen.py, restricted to the sources of those papers. Original docstring: 25 Dec 2026, owner: class Other agronomic traits has generic trait descriptions; papers are on the owner's Mac. Same method as ../trait_specific_dec24_2026/fix_traits.py (own wording, rules, QTL-name code, trait column, trait code on the table row), applied to class Other agronomic traits. Usage: python3 -I fix_oa.py [--apply]"""
import sys, os, re, csv, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.abspath(HERE + '/../trait_specific_dec24_2026'); sys.path.insert(0, ENG); os.chdir(ENG)
import importlib.util
_sp = importlib.util.spec_from_file_location('pubslib', ENG + '/../pubs_dec23d/lib.py'); _pl = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_pl)
Seeds, add_classes, fresh, WEB = _pl.Seeds, _pl.add_classes, _pl.fresh, _pl.WEB
import engine, sections, atlas_dis as D
sys.path.insert(0, ENG + "/../other_agronomic_traits_dec25_2026"); sys.path.insert(0, os.path.abspath(HERE + '/../generalised_resolve_dec25_2026')); sys.path.insert(0, os.path.abspath(HERE + '/../generalised_round3_dec26_2026')); sys.path.insert(0, HERE); import oa_engine, gen_engine
UMB = engine.lib.UMB
APPLY = '--apply' in sys.argv
THREE = {'Other agronomic traits', 'Yield components (trait not stated)', 'Grain number (unit not stated)', 'Spike and grain traits (trait not stated)', 'Grain quality'}
UMB |= {'Agronomic / complex trait', 'Yield-related trait (specific trait not stated in the extraction)'}
MARK = 'trait specified from the source paper (29 Dec 2026)'
MARK3 = 'trait specified from the source paper (26 Dec 2026)'
ix_html = open(WEB + 'index.html', encoding='utf-8').read()
EXIST = {n for n, c, s in D.DIS}
m = re.search(r'\[("seed_cgsw\.json".*?)\]\.forEach', ix_html, re.S)
ORDER = {n: i for i, n in enumerate(re.findall(r'"(seed_[A-Za-z0-9_]+\.json)"', m.group(1)))} if m else {}
rank = lambda fn: ORDER.get(fn, -1)
S = Seeds()
OV = json.load(open(HERE + '/overrides_r4.json')) if os.path.exists(HERE + '/overrides_r4.json') else {}
import r3_curated, r4_curated
import sections as _sec3
for _m in (r3_curated, r4_curated):
    for _s, _c in _m.CODES.items(): engine.RULES.setdefault(_s, {}).setdefault('codes', {}).update(_c)
    _sec3.EXPLICIT.update(_m.NEWC)
    for _s, _r in _m.NAME_RULES.items(): engine.RULES.setdefault(_s, {})['name'] = _r

_sheet_cache = {}
def _sheets(sid):
    """sheet name -> list of rows (each row a list of tab-separated cells), from the merged paper text"""
    if sid in _sheet_cache: return _sheet_cache[sid]
    out = {}; cur = None
    for line in open('/home/claude/work/txt/' + sid + '.txt', errors='replace'):
        m = re.match(r'^--- SHEET (.+?)(?: \(\d+x\d+\))?\s*$', line)
        if m: cur = m.group(1).strip(); out.setdefault(cur, []); continue
        if line.startswith(('### ', '--- TABLE')): cur = None; continue
        if cur is not None:
            cells = [c.strip() for c in line.rstrip('\n').split('\t') if c.strip()]
            if cells: out[cur].append(cells)
    _sheet_cache[sid] = out; return out
def _pfmt(c):
    try: return '%.3e' % float(c)
    except Exception: return None
_orig_resolve = gen_engine.resolve
def _resolve_sheets(r):
    st = r3_curated.SHEET_TRAITS.get(r['source'])
    if st:
        nm = (r.get('name') or '').strip(); sh = _sheets(r['source']); res = []
        if nm and not re.match(r'^(TraesCS|TRIAE_CS|Traes_)', nm):
            mp = re.match(r'^\s*P\s*([0-9.]+e[+-]?\d+)', r.get('stat') or '')
            pstr = mp.group(1) if mp else None
            if pstr:  # the record carries its own P value: take the sheet row that has this marker AND this P value
                for sheet, (cl, lab) in st.items():
                    if any(nm in row and any(_pfmt(c) == pstr for c in row) for row in sh.get(sheet, ())):
                        res.append((cl, lab, 'trait named in the title of supplementary sheet ' + sheet + ' (row with this marker and P ' + pstr + ')'))
            if res: return res, ''
    return _orig_resolve(r)
gen_engine.resolve = _resolve_sheets
R4SRC = sorted(set(r4_curated.CODES) | set(r4_curated.NAME_RULES))
rows = {sid: {'source': sid} for sid in R4SRC}
groups = collections.OrderedDict()
for s in sorted(rows):
    for fn, r in S.src(s):
        if r['id'].startswith('PA_') or r.get('disease') not in THREE: continue
        groups.setdefault(r['id'], []).append((fn, r))
QC = list(csv.DictReader(open(HERE + '/quote_check_r4.csv', encoding='utf-8')))  # verify_r4.py: the definitions quoted for each paper occur in its text
if any(r['Result'] not in ('exact', 'words within 400 characters') for r in QC): sys.exit('quote_check_r4.csv has definitions that were not found: run verify_r4.py and fix r4_curated.py')
SECOND = []  # second check: the locus name itself carries the code (or matches the name rule) that the decision rests on
dec = []; rep = collections.Counter(); plan = []; left = []; mapping = collections.defaultdict(int); newcls = {}
for rid, copies in groups.items():
    fn0, base = max(copies, key=lambda x: rank(x[0]))
    s = base['source']; rep['locus records (unique ids)'] += 1
    if any((MARK in (r.get('curation') or '')) or (MARK3 in (r.get('curation') or '')) for fn, r in copies): rep['already specified (skipped)'] += 1; continue
    res, why = gen_engine.resolve(base)
    if res:
        res2 = []
        for cl, lab, how in res:
            o = OV.get(s + '|' + lab) or OV.get(s + '|*')
            if o == 'SKIP': continue
            if o: cl = o; how = how + ' (wording checked in the paper)'
            res2.append((cl, lab, how))
        res = res2
        if not res: why = 'excluded after review (see overrides_r3.json)'
    if res:  # second check, independent of the engine: every decision must be traceable to the locus name (code after the q, or the name rule) or to a table row of the paper
        res3 = []
        for cl, lab, how in res:
            nm = (base.get('name') or '').lower(); code = None
            for c in r4_curated.CODES.get(s, {}):
                if re.match(r'^q\.?\s?' + re.escape(c.lower()) + r'(?![a-z])', nm): code = c
            rule = any(re.search(rx, base.get('name') or '') for rx, c_, l_ in r4_curated.NAME_RULES.get(s, ()))
            ok2 = bool(code) or rule
            SECOND.append((rid, base.get('name'), s, cl, lab, 'locus name carries the code ' + str(code) if code else ('name rule' if rule else 'NOT TRACEABLE TO THE LOCUS NAME')))
            if ok2: res3.append((cl, lab, how))
        res = res3
        if not res: why = 'decision not traceable to the locus name (second check)'
    if len(res) > 1:  # several wordings of the SAME class (e.g. the same trait in two years): one decision, qualifiers joined
        bycl = collections.OrderedDict()
        for cl_, lab_, how_ in res: bycl.setdefault(cl_, []).append((lab_, how_))
        res = []
        for cl_, items in bycl.items():
            if len(items) == 1: res.append((cl_, items[0][0], items[0][1])); continue
            stems = {re.sub(r'\s*\(([^)]*)\)\s*$', '', l).strip() for l, h in items}
            quals = [m.group(1) for l, h in items for m in [re.search(r'\(([^)]*)\)\s*$', l)] if m]
            lab_ = (stems.pop() + ' (' + ', '.join(dict.fromkeys(quals)) + ')') if len(stems) == 1 and quals else items[0][0]
            res.append((cl_, lab_, items[0][1]))
    if not res:
        rep['left unchanged'] += 1; left.append((rid, base.get('name'), s, base['disease'], why)); continue
    rep['specified'] += 1
    for cl, lab, how in res:
        if cl not in EXIST: newcls[cl] = sections.section(cl)
        mapping[(lab, cl, how.split(' code')[0].split(':')[0].split(' (')[0])] += 1
    if len(res) > 1: rep['split into several records'] += 1
    plan.append((s, fn0, base, copies, res))
    for cl, lab, how in res: dec.append((rid, s, base.get('name'), lab, cl, how))
print('\n'.join(f'{k}: {v}' for k, v in sorted(rep.items())))
print('new classes:', len(newcls), dict(collections.Counter(newcls.values())))
for c, sct in sorted(newcls.items()): print('   ', sct, '|', c)
print('classes of the specified records:', dict(collections.Counter(p[2]['disease'] for p in plan)))
with open(HERE + '/trait_to_class_map_r4.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Trait as read from the paper', 'Atlas class', 'Class status', 'Section (new classes)', 'How read', 'Records'])
    for (lab, cl, how), n in sorted(mapping.items(), key=lambda x: (x[0][1], x[0][0])):
        w.writerow([lab, cl, 'new' if cl not in EXIST else 'existing', newcls.get(cl, ''), how, n])
with open(HERE + '/decisions_r4.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Locus', 'Trait as read', 'Atlas class', 'How read']); w.writerows(dec)
with open(HERE + '/left_unchanged_r4.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Locus', 'Source', 'Atlas class (unchanged)', 'Why not specified']); w.writerows(left)
with open(HERE + '/second_check_r4.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Locus', 'Source', 'Atlas class', 'Trait as read', 'Second check']); w.writerows(SECOND)
print('second check failures:', sum(1 for x in SECOND if x[5].startswith('NOT')))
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
    txt = f' Trait specified 29 Dec 2026 from the source paper: {lab} ({how}).'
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
            pr['notes'] = re.sub(r'^\d+ records\.', f'{recs_n} records.', pr.get('notes') or '') + ' Trait specified 29 Dec 2026 from the paper.'
        else: pa_left.append((pid, pr['disease'], len(cls), len(still)))
print('seed files written:', S.write(), '| new records:', newrec, '| split duplicates not created:', len(dups), '| same-key records kept:', len(samekey), '| paper entries set:', pa_done, '| paper entries left:', len(pa_left))
for name, rows_ in (('duplicates_not_created_r4.csv', dups), ('possible_duplicates_kept_r4.csv', samekey)):
    with open(HERE + '/' + name, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['Atlas id', 'Locus', 'Source', 'Class', 'Note']); w.writerows(rows_)
json.dump({'pa_left': pa_left}, open(HERE + '/pa_left_r4.json', 'w'))
