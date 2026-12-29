"""29 Dec 2026: the class 'Germination and seedling vigour' named two different traits (germination = the seed sprouting; seedling vigour = how the emerged
seedling grows). Every record of the class is moved to a class that names ONE trait, decided only from the trait the record itself states (table in MAP;
nothing is added that the record does not state). A record whose stated trait names several traits becomes one record per trait (ids -t2, -t3), unless the
atlas already holds the record for that trait (same source, locus, marker, class). Then the old class is removed from the trait list (DIS).
Usage: python3 -I split_germ.py [--apply]"""
import sys, os, re, csv, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.abspath(HERE + '/../pubs_dec23d'); sys.path.insert(0, P)
import lib
Seeds, add_classes, fresh, WEB = lib.Seeds, lib.add_classes, lib.fresh, lib.WEB
APPLY = '--apply' in sys.argv
G = 'Germination and seedling vigour'
MARK = f'trait class split from "{G}" (29 Dec 2026)'
SOW = 'Seedling emergence from deep sowing'
NEWC = {SOW: 'Phenology', 'Germination percentage under drought': 'Phenology', 'Relative germination (drought to control)': 'Phenology', 'Primary root length': 'Root'}
# (source, trait as stated in the record) -> [(atlas class, trait label)]; label None = keep the stated wording
MAP = {
 ('AB_Maccaferri2016', 'Shoot length'): [('Shoot length', None)],
 ('GM_Genome2026b', 'Shoot length (coleoptile length)'): [('Shoot length', None)],
 ('GM_Genome2026b', 'Shoot length and primary root length (shared)'): [('Shoot length', 'Shoot length'), ('Primary root length', 'Primary root length')],
 ('EX_10_1002_FES3_70289', 'Germination Rate'): [('Germination rate', 'Germination rate')],
 ('EX_10_1007_S00299_026_04014_1', 'Germination rate, drought resistance coefficient (GR-DRC)'): [('Germination rate (drought coefficient)', None)],
 ('EX_10_1007_S00299_026_04014_1', 'Germination potential, drought resistance coefficient (GP-DRC)'): [('Germination potential (drought coefficient)', None)],
 ('EX_10_1007_S00299_026_04014_1', 'Shoot length, drought resistance coefficient (SL-DRC)'): [('Shoot length (drought coefficient)', None)],
 ('EX_10_1007_S10142_017_0563_Y', 'Coleoptile length, plant height'): [('Coleoptile length', 'Coleoptile length'), ('Plant height', 'Plant height')],
 ('EX_10_1007_S10142_017_0563_Y', 'Coleoptile length, plant height, lodging'): [('Coleoptile length', 'Coleoptile length'), ('Plant height', 'Plant height'), ('Lodging resistance', 'Lodging')],
 ('EX_10_1007_S10681_021_02778_Z', 'Coleoptile length qCL'): [('Coleoptile length', 'Coleoptile length')],
 ('EX_10_1007_S42976_026_00842_9', 'Germination percentage'): [('Germination percentage', None)],
 ('EX_10_3390_IJMS21072372', 'Germination under control conditions'): [('Germination percentage', 'Germination percentage under control conditions')],
 ('EX_10_3390_IJMS21072372', 'Germination under drought'): [('Germination percentage under drought', 'Germination percentage under drought')],
 ('EX_10_3390_IJMS21072372', 'Relative germination'): [('Relative germination (drought to control)', 'Relative germination')],
 ('SX_034', 'Seedling emergence from deep planting'): [(SOW, SOW)],
 ('SX_034', 'Seedling emergence from deep sowing'): [(SOW, SOW)],
 ('SX_034', 'Seedling emergence, trait-specific effect in the multi-trait model (EM)'): [(SOW, None)],
}
for t, tag, long in (('FULL', 'FULL', 'full-model'), ('COM', 'COM', 'common-effect')):
    pair = [(SOW, f'Seedling emergence, multi-trait {long} test ({tag})'), ('Coleoptile length', f'Coleoptile length, multi-trait {long} test ({tag})')]
    MAP[('SX_034', f'Seedling emergence and coleoptile length, multi-trait {long} test ({tag})')] = pair
    MAP[('SX_034', f'Multi-trait association ({tag})')] = pair
JOINT = {'SX_034': 'a joint multi-trait test of seedling emergence and coleoptile length (the paper tests both traits together)'}
S = Seeds()
ix = open(WEB + 'index.html', encoding='utf-8').read()
a = ix.index('const DIS=['); b = ix.index('];', a); DIS = json.loads(ix[a + len('const DIS='):b + 1]); EXIST = {n for n, c, s in DIS}
def _row(r):  # SX_034: the supplementary-sheet row the record was read from (FULL and COM are different rows with the same PVE and p-value)
    m = re.search(r'sheet ([\w-]+), row (\d+)', r.get('note') or ''); return (m.group(1) + ':' + m.group(2)) if (m and r.get('source') == 'SX_034') else ''
sig = lambda r, cl, pve: (r.get('source'), r.get('name'), r.get('chr'), str(r.get('marker')), str(r.get('peak')), cl, str(pve), str(r.get('stat')), _row(r))
have = collections.defaultdict(list)
for rid, lst in S.idx.items():
    for fn, r in lst:
        if 'disease' in r and not rid.startswith('PA_') and r.get('source') in {k[0] for k in MAP}: have[sig(r, r['disease'], r.get('pve'))].append(rid)
groups = collections.OrderedDict()
for rid, lst in S.idx.items():
    for fn, r in lst:
        if r.get('disease') == G and not rid.startswith('PA_'): groups.setdefault(rid, []).append((fn, r))
unmapped = collections.Counter((r['source'], r.get('trait')) for rid, l in groups.items() for fn, r in l if (r['source'], r.get('trait')) not in MAP)
if unmapped: sys.exit('UNMAPPED stated traits (nothing written): ' + json.dumps([list(k) + [v] for k, v in unmapped.items()]))
used = collections.Counter(); plan = []; newcls = collections.OrderedDict(); sib = []; dec = []
for rid, copies in groups.items():
    fn0, base = copies[0]
    res = MAP[(base['source'], base.get('trait'))]; used[(base['source'], base.get('trait'))] += 1
    for cl, lab in res:
        if cl not in EXIST: newcls[cl] = NEWC[cl]
    plan.append((fn0, base, copies, res))
    for cl, lab in res: dec.append((rid, base['source'], base.get('name'), base.get('trait'), cl, lab or base.get('trait')))
cnt = collections.Counter(); 
for k, v in used.items(): cnt[tuple(x[0] for x in MAP[k])] += v
print('records in the class:', len(groups), '| stated traits mapped:', len(used))
print('new classes:', dict(newcls))
print('records by target class (first/only record):', dict(collections.Counter(p[3][0][0] for p in plan)))
print('records that carry several traits:', sum(1 for p in plan if len(p[3]) > 1))
if not APPLY:
    for (s, t), n in sorted(used.items()): print(f'  {n:4d}  {s} | {t} -> {[x[0] for x in MAP[(s, t)]]}')
    sys.exit('\ndry run: nothing written')

GENERIC = 'Agronomic / complex trait'
def setrec(n, cl, lab, stated, k, allw, was, pve=None, joint=None, note_extra=''):
    lab = lab or stated
    n['_disease_was'] = n.get('_disease_was') or was
    n['disease'] = cl; n['trait'] = lab
    n['trait_kind'] = 'code' if re.fullmatch(r'[A-Za-z0-9_*]{1,6}', lab) else 'named'
    ev = (n.get('evidence') or '').strip()
    if not ev: ev = f'trait as reported: {stated}'
    elif GENERIC in ev: ev = ev.replace(GENERIC, stated)
    n['evidence'] = ev
    txt = f' Class set 29 Dec 2026: the former class "{G}" mixed two traits; the trait this record states ({stated}) now has its own one-trait class, {cl}.'
    if k > 1:
        if joint: txt += f' The record is {joint}; one record per trait, and the PVE and p-value are those of the joint test, not trait-specific.'
        else: txt += f' The paper lists this locus for {k} traits ({"; ".join(allw)}); one record per trait.' + note_extra
    n['note'] = (n.get('note') or '').rstrip() + txt
    n['curation'] = (n.get('curation') or '') + f' | {MARK}'
newrec = 0; skipped = []; kept = []
for fn0, base, copies, res in plan:
    s = base['source']; stated = base.get('trait'); was = base['disease']; rid = base['id']; k = len(res); allw = [x[1] or stated for x in res]
    # (first record) stays in place; any further traits get their own record, unless the atlas already holds it
    pve0 = base.get('pve')
    for j, (cl, lab) in enumerate(res):
        if j == 0:
            if len(have[sig(base, cl, pve0)]) > 0 and any(x != rid for x in have[sig(base, cl, pve0)]): kept.append((rid, base.get('name'), s, cl, 'same locus, marker, class, PVE and p-value as another record of this paper (kept, please check)'))
            for fn, r in copies: setrec(r, cl, lab, stated, k, allw, was, joint=JOINT.get(s))
        else:
            pv = None if (s == 'GM_Genome2026b') else pve0   # GM-00938: the PVE (> 17 for SL) is printed for shoot length only
            key = sig(base, cl, pv)
            if have[key]:
                skipped.append((rid, base.get('name'), s, cl, 'the atlas already holds this locus for this trait as record ' + ', '.join(have[key]))); continue
            m_ = 2; nid = f'{rid}-t{m_}'
            while nid in S.idx: m_ += 1; nid = f'{rid}-t{m_}'
            n = fresh(base, nid); n.pop('_disease_was', None); n['trait'] = None; n['pve'] = pv
            n['evidence'] = ''  # rebuilt from the stated trait
            S.add(fn0, n); newrec += 1; have[key].append(nid)
            extra = ' The PVE printed with the locus is for shoot length only, so it is not given for this record.' if s == 'GM_Genome2026b' else ''
            setrec(n, cl, lab, stated, k, allw, was, joint=JOINT.get(s), note_extra=extra)
ix2, added = add_classes(ix, newcls)
# remove the old class from the trait list once no record carries it
left = [rid for rid, l in S.idx.items() for fn, r in l if r.get('disease') == G]
assert not left, f'{len(left)} records still carry the old class'
old = re.search(r',\["' + re.escape(G) + r'","#[0-9a-fA-F]{6}","[A-Za-z ]+"\]', ix2)
assert old, 'old DIS entry not found'
ix2 = ix2[:old.start()] + ix2[old.end():]
open(WEB + 'index.html', 'w', encoding='utf-8').write(ix2)
print('seed files written:', S.write(), '| new records:', newrec, '| classes added to DIS:', len(added), '| old class removed | already-held (not created):', len(skipped), '| same-key kept:', len(kept))
def w(name, head, rows):
    with open(HERE + '/' + name, 'w', newline='', encoding='utf-8') as f: c = csv.writer(f); c.writerow(head); c.writerows(rows)
w('decisions_germination_split.csv', ['Atlas id', 'Source', 'Locus', 'Trait as stated in the record', 'New one-trait class', 'Trait label'], dec)
w('already_held_not_created.csv', ['Atlas id', 'Locus', 'Source', 'Class', 'Note'], skipped)
w('possible_duplicates_kept.csv', ['Atlas id', 'Locus', 'Source', 'Class', 'Note'], kept)
w('trait_to_class_map.csv', ['Source', 'Trait as stated in the record', 'New one-trait class(es)', 'Records'], [(s, t, ' + '.join(x[0] for x in MAP[(s, t)]), n) for (s, t), n in sorted(used.items())])
