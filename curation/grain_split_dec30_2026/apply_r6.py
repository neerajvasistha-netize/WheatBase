"""30 Dec 2026, round 6: the umbrella classes 'Grain area and shape' (rules in r6_gas.py) and 'Grain quality' (per-record decisions in r6_gq.py) are split into one-trait classes.
Same apply half as ../generalised_round5_dec30_2026/apply_r5.py: a record keeps its id and its first trait; a locus listed for several traits gets one record per trait (id <id>-t2, ...); records that an
earlier round had put in a class the paper does not support (r6_gas.CORRECT_ID) are corrected and say so in their note. Records that the paper does not tie to one trait stay where they are and are listed in left_unchanged_r6.csv with the reason.
Usage: python3 -I apply_r6.py [--apply]"""
import sys, os, re, csv, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.abspath(HERE + '/../trait_specific_dec24_2026'); sys.path.insert(0, ENG); os.chdir(ENG)
import importlib.util
_sp = importlib.util.spec_from_file_location('pubslib', ENG + '/../pubs_dec23d/lib.py'); _pl = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_pl)
Seeds, add_classes, fresh, WEB = _pl.Seeds, _pl.add_classes, _pl.fresh, _pl.WEB
import engine, sections, atlas_dis as D
sys.path.insert(0, HERE); import r6_gq, r6_gas
NEWC = dict(r6_gq.NEWC); NEWC.update(r6_gas.NEWC)
sections.EXPLICIT.update(NEWC)
UMB = engine.lib.UMB
APPLY = '--apply' in sys.argv
UMBRELLA = {'Grain area and shape', 'Grain quality'}
THREE = {'Other agronomic traits', 'Yield components (trait not stated)', 'Grain number (unit not stated)', 'Spike and grain traits (trait not stated)', 'Grain quality', 'Grain area and shape'}
UMB |= {'Agronomic / complex trait', 'Yield-related trait (specific trait not stated in the extraction)'}
MARK = 'trait specified from the source paper (30 Dec 2026)'
ix_html = open(WEB + 'index.html', encoding='utf-8').read()
EXIST = {n for n, c, s in D.DIS}
m = re.search(r'\[("seed_cgsw\.json".*?)\]\.forEach', ix_html, re.S)
ORDER = {n: i for i, n in enumerate(re.findall(r'"(seed_[A-Za-z0-9_]+\.json)"', m.group(1)))} if m else {}
rank = lambda fn: ORDER.get(fn, -1)
S = Seeds()
def base_of(rid):
    copies = S.full(rid)
    return (max(copies, key=lambda x: rank(x[0])), copies) if copies else (None, [])
# ---- decisions: (id, source, class, trait wording, how read)
DECS = list(r6_gq.DEC)
gas_ids = []
for fn, (d, _) in S.f.items():
    for r in d['reports']:
        if r['id'].startswith('PA_') or 'disease' not in r: continue
        if r.get('disease') == 'Grain area and shape' and r['id'] not in gas_ids: gas_ids.append(r['id'])
for rid in list(r6_gas.CORRECT_ID):
    if rid not in gas_ids: gas_ids.append(rid)
nomatch_gas = []
for rid in gas_ids:
    (fn0, b), _c = base_of(rid)
    if b is None: continue
    s = b.get('source'); hit = None
    for src, (kind, pat), cl, lab, how in r6_gas.RULES:
        if src != s: continue
        if (kind == 'trait' and (b.get('trait') or '').strip() == pat) or (kind == 'name' and re.search(pat, b.get('name') or '')): hit = (cl, lab, how); break
    if hit: DECS.append((rid, s, hit[0], hit[1], hit[2]))
    else: nomatch_gas.append(rid)
bylocus = collections.OrderedDict()
for rid, s, cl, lab, how in DECS: bylocus.setdefault(rid, []).append((cl, lab, how))
rep = collections.Counter(); plan = []; newcls = {}; mapping = collections.defaultdict(int); dec = []
for rid, res in bylocus.items():
    (fn0, base), copies = base_of(rid)
    if base is None: rep['id not found'] += 1; continue
    s = base.get('source'); was_cls = base['disease']
    if MARK in (base.get('curation') or '') and rid not in r6_gas.CORRECT_ID: rep['already specified (skipped)'] += 1; continue
    if was_cls not in THREE and rid not in r6_gas.CORRECT_ID: rep['record is in a specific class that round 6 does not correct (skipped)'] += 1; continue
    rep['specified' if was_cls in THREE else 'corrected'] += 1
    if rid in r6_gas.CORRECT_ID and was_cls in THREE: rep['of the specified, corrected as well (earlier trait wrong)'] += 1
    if len(res) > 1: rep['split into several records'] += 1
    for cl, lab, how in res:
        if cl not in EXIST:
            if cl not in NEWC: sys.exit(f'new class without a section: {cl}')
            newcls[cl] = NEWC[cl]
        mapping[(lab, cl, how)] += 1; dec.append((rid, s, base.get('name'), was_cls, lab, cl, how))
    plan.append((s, fn0, base, copies, res))
print('\n'.join(f'{k}: {v}' for k, v in sorted(rep.items())))
print('new classes:', len(newcls), dict(collections.Counter(newcls.values())))
for c, sct in sorted(newcls.items()): print('   ', sct, '|', c)
print('Grain area and shape records without a rule:', len(nomatch_gas))
with open(HERE + '/trait_to_class_map_r6.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Trait as read from the paper', 'Atlas class', 'Class status', 'Section (new classes)', 'How read', 'Records'])
    for (lab, cl, how), n in sorted(mapping.items(), key=lambda x: (x[0][1], x[0][0])): w.writerow([lab, cl, 'new' if cl not in EXIST else 'existing', newcls.get(cl, ''), how, n])
with open(HERE + '/decisions_r6.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Locus', 'Class before', 'Trait as read', 'Atlas class', 'How read']); w.writerows(dec)
# ---- records that stay in an umbrella class, with the reason
GENERIC = {'Grain quality': 'the paper states no single trait for this record (a marker or chromosome row, a pooled or multi-trait table, a gene list, or no source text on file)',
           'Grain area and shape': 'no source text on file and the QTL name does not give a trait that a paper confirms'}
left_rows = []; seen = set()
for fn, (d, _) in S.f.items():
    for r in d['reports']:
        rid = r['id']
        if rid.startswith('PA_') or 'disease' not in r or rid in seen: continue
        (fn0, b), _c = base_of(rid)
        if b is None or b['disease'] not in UMBRELLA: continue
        seen.add(rid)
        if rid in bylocus: continue
        s = b.get('source')
        if b['disease'] == 'Grain quality' and s in r6_gq.LEFT and (r6_gq.LEFT[s][1] is None or rid in r6_gq.LEFT[s][1]): why = r6_gq.LEFT[s][0]
        elif b['disease'] == 'Grain area and shape' and s in r6_gas.LEFT_GAS: why = r6_gas.LEFT_GAS[s]
        else: why = GENERIC[b['disease']]
        left_rows.append((rid, s, b.get('name'), b['disease'], why))
with open(HERE + '/left_unchanged_r6.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Locus', 'Class (unchanged)', 'Why it stays']); w.writerows(left_rows)
print('records left in an umbrella class:', collections.Counter(x[3] for x in left_rows))
if not APPLY: sys.exit('\ndry run: nothing written to seeds')

def clean_label(lab, cl):
    l = re.sub(r'\s+', ' ', lab).strip(' .;,')
    if re.match(r'^(the|a|an)\s', l, re.I) or re.search(r'\b(of|in|the|and)$', l, re.I) or len(l.split()) > 9 or len(l) < 2: return cl
    return l
def setrec(n, cl, lab, how, k, allw, was, why):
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
    was = base['disease']; k = len(res); allw = [x[1] for x in res]; rid = base['id']; why = r6_gas.CORRECT_ID.get(rid)
    for j, (cl, lab, how) in enumerate(res):
        paper_cls[s].add(cl)
        key = (base.get('name'), cl, str(base.get('pve')), str(base.get('stat')))
        if j == 0:
            if key in have[s]: samekey.append((rid, base.get('name'), s, cl, 'same locus, class, PVE and p-value as another record of this paper (kept, please check)'))
            have[s].add(key)
            for fn, r in copies: setrec(r, cl, lab, how, k, allw, was, why)
        else:
            if key in have[s]: dups.append((rid, base.get('name'), s, cl, 'same locus, class, PVE and p-value already in the atlas')); continue
            have[s].add(key)
            m_ = 2; nid = f'{rid}-t{m_}'
            while nid in S.idx: m_ += 1; nid = f'{rid}-t{m_}'
            n = fresh(base, nid); n.pop('_disease_was', None); n['trait'] = None
            S.add(fn0, n); newrec += 1
            setrec(n, cl, lab, how, k, allw, was, why)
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
for name, rows_ in (('duplicates_not_created_r6.csv', dups), ('possible_duplicates_kept_r6.csv', samekey)):
    with open(HERE + '/' + name, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['Atlas id', 'Locus', 'Source', 'Class', 'Note']); w.writerows(rows_)
json.dump({'pa_left': pa_left}, open(HERE + '/pa_left_r6.json', 'w'))
