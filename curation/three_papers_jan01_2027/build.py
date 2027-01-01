"""Three papers supplied on 1 Jan 2027 (re-runnable only on a clean checkout of web/seed_dx03.json, seed_ab01.json and index.html).

  1. Tidakbi et al. 2026, G3 16(12):jkag291 (FHB GWAS, US winter wheat).  Already in the atlas (source Tidakbi2026G3, records S180-001..020,
     seed_ad64.json): 19 SNP records plus the Jamestown 1BL haplotype record that holds the three 1B SNPs = the 22 loci of Table 3.
     Nothing added (standing rule: skip papers already in the atlas).
  2. Li et al. 2026, Theor Appl Genet 140:1 (weak-gluten QTL, Mianmai 902 x Taichung 29 RILs).  Already in the atlas as 53 chromosome-only
     records (source DX_WB_B31_1483, seed_dx03.json, markers cut to 6 characters).  This script completes them from Table 2 and Table 3 of the
     paper (full flanking probes, LOD, PVE, additive effect, positions) and adds the three Table 2 QTL that were missing.
  3. Kaur et al. 2026, Plant Pathology 76:e70352 (QTL-seq, WL711 x WL711-IL297): new, one locus QPm.eubs-2B (new seed file seed_j27a.json).

Positions of the Li records (RefSeq v1.0, then RefSeq v2.1 and the 13 cultivars by the atlas liftover):
  * the two flanking markers are the pair of a Table 3 cluster and the cluster interval is <= 50 Mb: the interval printed in Table 3, grade B;
  * otherwise both flanking Axiom probes (Sun et al. 2020 660K table, curation/axiom_positions_dec2026) lie on the stated chromosome within 30 Mb
    of each other: interval between the probes, grade C;
  * otherwise the record stays chromosome-only (grade D) and the note says why.
Run from the repo root:  python3 -I curation/three_papers_jan01_2027/build.py
"""
import json, os, re, sys, collections, copy
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, '..', '..', 'web') + '/'
sys.path.insert(0, os.path.join(HERE, '..', 'pangenome_anchors_dec2026'))
import relift as R

TODAY = '1 Jan 2027'
ENV = {'PD': 'Pidu, Chengdu', 'XJ': 'Xiaojian, Mianyang', 'QY': 'Qingyi, Mianyang'}
# Table 3 of Li et al.: QTL clusters, physical positions on RefSeq v1.0 as printed (bp)
CLUSTERS = {frozenset(('AX-110072786', 'AX-111956072')): ('2D', 34428838, 37041235, 1),
            frozenset(('AX-111570872', 'AX-110492596')): ('2A', 124363723, 651597865, 2),
            frozenset(('AX-109459390', 'AX-111481379')): ('5D', 459210485, 495064805, 3),
            frozenset(('AX-108891954', 'AX-110469098')): ('6A', 233809045, 587549709, 4)}
CL_MAX_MB, PROBE_MAX_MB = 50, 30


def seed_asm(r):
    """asm for a record with its own RefSeq coordinates: own assembly as reported, the other converted, then the 13 cultivars (relift.fix)."""
    ch = r['chr']; iv = r.get('start') is not None and r.get('end') is not None
    s = r['start'] if iv else r['peak']; e = r['end'] if iv else s
    s, e = min(s, e), max(s, e)
    own = {'start': s, 'end': e} if iv else {'peak': s}

    def put(res, flag):
        o = {'chr': res.get('chr', ch), 'flag': flag if res.get('flag') == 'ok' else res['flag']}
        if 'start' in res: o.update({'start': res['start'], 'end': res['end']} if iv else {'peak': res['start']})
        return o
    a = {}
    if r['ref'] == 'RefSeq v1.0':
        a['RefSeq v1.0'] = {'chr': ch, 'flag': 'as_reported', **own}
        a['RefSeq v2.1'] = put(R.L.lift(ch, s, e, R.anc, R.v21), 'converted from RefSeq v1.0')
    else:
        a['RefSeq v2.1'] = {'chr': ch, 'flag': 'as_reported', **own}
        a['RefSeq v1.0'] = put(R.L.lift(ch, s, e, R.rev, R.ref), 'converted from RefSeq v2.1')
    r['asm'] = a; R.fix(r)


def env_text(rows):
    out = []
    for x in rows:
        out.append(f"{x['env']} ({ENV[x['env']]}): {x['chr']} at {x['cm']:g} cM, {x['left']} to {x['right']}, LOD {x['lod']}, PVE {x['pve']}%, additive effect {x['add']}")
    return '; '.join(out)


def place(rows, rec_chr):
    """-> (start_mb, end_mb, grade, how) or (None, None, 'D', reason)"""
    x = rows[0]; pair = frozenset((x['left'], x['right']))
    L, Rr = x.get('L'), x.get('R')
    ps = [f"{x['left']} at {L[1]/1e6:.3f} Mb" if L else f"{x['left']} (not in the Axiom 660K probe table)",
          f"{x['right']} at {Rr[1]/1e6:.3f} Mb" if Rr else f"{x['right']} (not in the Axiom 660K probe table)"]
    if pair in CLUSTERS:
        ch, a, b, n = CLUSTERS[pair]
        if ch == rec_chr:
            span = (b - a) / 1e6
            if span <= CL_MAX_MB:
                return a / 1e6, b / 1e6, 'B', f"Interval as printed in Table 3 (QTL cluster {n}, chromosome {ch}, {a:,} to {b:,} bp, RefSeq v1.0)."
            return None, None, 'D', (f"Table 3 (QTL cluster {n}, chromosome {ch}) prints the interval {a:,} to {b:,} bp for these two flanking markers, {span:.0f} Mb, "
                                     f"too wide to place as a locus; the record stays on the chromosome only.")
    if not (L and Rr):
        return None, None, 'D', f"Flanking probes: {ps[0]}; {ps[1]}. Not placed because a flanking probe has no position."
    if L[0] != rec_chr or Rr[0] != rec_chr:
        return None, None, 'D', f"Flanking probes: {ps[0]} on {L[0]}; {ps[1]} on {Rr[0]}. Not placed because a probe is not on {rec_chr}."
    lo, hi = sorted((L[1], Rr[1])); span = (hi - lo) / 1e6
    if span > PROBE_MAX_MB:
        return None, None, 'D', f"Flanking probes: {ps[0]}; {ps[1]}. Not placed because they are {span:.0f} Mb apart, more than the {PROBE_MAX_MB} Mb limit used for placing records from markers."
    return lo / 1e6, hi / 1e6, 'C', (f"Interval between the two flanking Axiom probes ({ps[0]}; {ps[1]}; probe positions on RefSeq v1.0 from the Axiom 660K table of "
                                     f"Sun et al. 2020; Table 3 of the paper prints the same probes 35 bp higher).")


rows_all = json.load(open(HERE + '/li2027_table2_rows.json'))
by_name = collections.OrderedDict()
for x in rows_all: by_name.setdefault(x['qtl'], []).append(x)

dx = json.load(open(W + 'seed_dx03.json'))
SRC = 'DX_WB_B31_1483'
li = [r for r in dx['reports'] if r.get('source') == SRC]
ids_of = collections.defaultdict(list)
for r in li:
    if r['cls'] == 'QTL': ids_of[r['name']].append(r['id'])
rep_of = {n: min(v) for n, v in ids_of.items()}
stats = collections.Counter()
R_BY_ID = {r['id']: r for r in li}
SIGN = "Positive additive effects mean the increasing allele comes from MM902, negative from Taichung 29."
QUIRK = {
    'QWGC.swust-2DL': "The abstract gives PVE 21.13% for this QTL; Table 2 gives 23.13%, which is used here.",
    'QZS.swust-6AL': "Table 2 lists identical values (LOD 4.11, PVE 7.37, additive effect 1.79) for the Pidu and Qingyi detections.",
    'QGH.swust-6AL': "Table 3 lists this QTL in cluster 4, but its own flanking markers differ from the cluster's marker pair.",
    'QTW.swust-4DL.2': "Table 2 gives the chromosome as 4DS; the left probe AX-169335100 is not in the Axiom 660K probe table.",
    'QZS.swust-7AS': "Table 2 gives the chromosome as 7AL, but both flanking probes lie on 7A at 11.0 and 27.1 Mb, the short-arm end of the chromosome.",
}

for name, rows in by_name.items():
    rid = rep_of.get(name)
    if rid is None: continue                                    # new record, built below
    r = R_BY_ID[rid]; best = max(rows, key=lambda x: float(x['pve']))
    s, e, g, how = place(rows, r['chr'])
    pves = sorted({float(x['pve']) for x in rows}); lods = [float(x['lod']) for x in rows]
    r['marker'] = f"{best['left']} to {best['right']}"
    r['pve'] = f"{pves[0]:g}" if len(pves) == 1 else f"{pves[0]:g}-{pves[-1]:g}"
    r['stat'] = f"LOD {max(lods):g}"
    r['effect'] = f"additive effect {best['add']} (highest-PVE detection, {best['env']})"
    old = re.sub(r'\s*[;.]?\s*no physical position in the extraction; chromosome only\.?', '.', r['note'])
    add = [f"Completed from the paper on {TODAY}. Table 2, {len(rows)} detection{'s' if len(rows) > 1 else ''}: {env_text(rows)}. {SIGN}"]
    if name in QUIRK: add.append(QUIRK[name])
    add.append(how if g != 'D' else how)
    if len(rows) > 1: add.append("PVE is given as the range over detections, LOD as the highest.")
    r['note'] = (old.rstrip() + ' ' + ' '.join(add)).strip()
    r['curation'] = (r.get('curation') or '') + f" | markers, statistics and position added from the paper ({TODAY})"
    if g != 'D':
        r.update({'start': round(s, 6), 'end': round(e, 6), 'peak': None, 'ref': 'RefSeq v1.0', 'grade': g}); seed_asm(r); stats['placed ' + g] += 1
    else:
        stats['unplaced'] += 1
    stats['enriched'] += 1
# later entries of the same QTL name (mentions in Table 4 / Table 5 or text) and the MTA copies are left unplaced
for name, ids in ids_of.items():
    for i in ids:
        if i != rep_of[name]:
            r = R_BY_ID[i]
            r['note'] = r['note'].rstrip() + f" This QTL appears once in Table 2 of the paper; its values and position are on {rep_of[name]}. This later mention is left unplaced so that the locus is not counted twice ({TODAY})."
            stats['duplicate mention noted'] += 1

# ------------------------------------------------------------------ the three Table 2 QTL that were missing from the atlas
tmpl = copy.deepcopy(R_BY_ID['DX-08154'])
NEW = []
for k, name in enumerate(n for n in by_name if n not in rep_of):
    rows = by_name[name]; x = rows[0]; chn = x['chr'][:2]
    r = copy.deepcopy(tmpl)
    for key in ('_disease_was', 'effect'): r.pop(key, None)
    trait, cls = {'GPC': ('Grain protein content', 'Grain protein content'), 'ZSV': ('Zeleny sedimentation value', 'Sedimentation value')}[
        'GPC' if name.startswith('QGPC') else 'ZSV']
    s, e, g, how = place(rows, chn)
    pves = sorted({float(y['pve']) for y in rows}); best = max(rows, key=lambda y: float(y['pve']))
    r.update({'id': f'LI27-{k+1:02d}', 'name': name, 'cls': 'QTL', 'disease': cls, 'trait': trait, 'trait_kind': 'named', 'chr': chn, 'ref': 'RefSeq v1.0',
              'start': None, 'end': None, 'peak': None, 'grade': 'D', 'asm': {}, 'marker': f"{x['left']} to {x['right']}", 'pve': f"{pves[0]:g}",
              'stat': f"LOD {x['lod']}", 'effect': f"additive effect {x['add']} ({x['env']})",
              'curation': f"read from the paper ({TODAY}); Table 2 QTL missing from the earlier extraction",
              'evidence': f"Table 2: {x['chr']}, {x['left']} to {x['right']} (LOD {x['lod']}, PVE {x['pve']}%)",
              'note': f"QTL reported by Li et al. (2026), Table 2, read from the paper on {TODAY}: {env_text(rows)}. {SIGN} "
                      + (QUIRK.get(name, '') + ' ' if name in QUIRK else '') + how})
    if g != 'D':
        r.update({'start': round(s, 6), 'end': round(e, 6), 'grade': g}); seed_asm(r); stats['new placed ' + g] += 1
    NEW.append(r)
stats['new Li records'] = len(NEW)

# ------------------------------------------------------------------ Kaur et al. 2026, Plant Pathology 76:e70352
KSRC = 'Kaur2026QTLseqPM'
kaur = {
    'id': 'KA27-01', 'name': 'QPm.eubs-2B', 'cls': 'QTL', 'disease': 'Powdery mildew', 'trait': 'Powdery mildew resistance', 'trait_kind': 'named',
    'chr': '2B', 'start': 530.048993, 'end': 540.08026, 'peak': 531.297586, 'ref': 'RefSeq v2.1',
    'marker': 'SNP_2B_530235618 (tightest linked; flanking SNP_2B_530048993 and SNP_2B_540080260)', 'pve': '',
    'stat': 'LOD 23.24; PVE 98% (selective genotyping of 15 resistant and 15 susceptible F2 plants, not comparable with PVE from full populations)',
    'source': KSRC, 'grade': 'A', 'curation': f'read from the paper ({TODAY})', 'donor': 'Aegilops triuncialis (introgression line WL711-IL297)',
    'evidence': 'Table 3 (QTL mapping: interval 530,048,993 to 540,080,260 bp, 10.03 Mb, 11 SNPs, peak delta-SNP 0.94 at 531,297,586 bp, LOD 23.24); '
                'QTL-seq peak region 530,235,656 to 538,412,338 bp; Table 4 (markers)',
    'note': ("F2 population WL711 x WL711-IL297 (wheat-Aegilops triuncialis introgression line), 547 plants scored 0-9 for powdery mildew in a polyhouse at Eternal University, "
             "Baru Sahib (414 resistant, 133 susceptible, 3:1 chi-square 0.14, p 0.71: one dominant gene). Bulks of 15 resistant and 15 susceptible F2 plants were sequenced "
             "(Illumina NovaSeq 6000), reads aligned to RefSeq v2.1 (BWA 0.7.17), 34,687 SNPs, QTL-seq with QTLseqR (10 Mb window): delta-SNP-index peaks of 0.43 and 0.50 on 2B "
             "(99% confidence interval), 183 significant SNPs, peak region 530.24 to 538.41 Mb. Interval mapping on the 30 selected plants (Table 3) gave 530.05 to 540.08 Mb. "
             "The tightest-linked marker SNP_2B_530235618 lies in exon 4 of TraesCS2B03G0943300 (ankyrin-3-like) and was converted to gel-based and KASP markers (Table 4). "
             "The PVE of 98% comes from the selectively genotyped extremes and is kept in the statistics field, not in the PVE field, because it is not comparable with "
             f"PVE from whole populations. Read from the paper on {TODAY}. The raw reads of the two parents and the 30 F2 plants are in the GitHub repository QTLseq_PM_wheat "
             "(data availability statement)."),
    'asm': {}, 'country': 'India', 'species': 'Triticum aestivum (bread wheat)',
    'locx': {'n': 1, 'exact': True, 'sites': [{'locality': 'Baru Sahib (Eternal University)', 'admin': 'Himachal Pradesh', 'country': 'India', 'iso2': 'IN',
                                               'years': '2020-2021', 'trial': 'polyhouse', 'conf': 'stated',
                                               'quote': 'conducted during the 2020/2021 growing season in a polyhouse at Eternal University, Baru Sahib, Himachal Pradesh, India',
                                               'where': 'PDF p. 2'}], 'aff': 'India', 'batch': 'loc-2027-01-01'}}
seed_asm(kaur); stats['Kaur'] = 1
# the original order of keys is irrelevant; records as one-line JSON like the other seed files
seed = {'reports': NEW + [kaur],
        'sources': {KSRC: {'citation': 'Kaur R, Dhariwal R, Dhaliwal HS, Vasistha NK (2026) Mapping of a powdery mildew resistance locus from a wheat-Aegilops triuncialis '
                                       'introgression line using QTL-seq. Plant Pathology 76:e70352 https://doi.org/10.1111/ppa.70352',
                           'url': 'https://doi.org/10.1111/ppa.70352', 'short': 'Kaur et al. (2026)', 'country': 'India'}}}
for r in seed['reports'] + li:
    for k in ('note', 'evidence', 'stat', 'curation', 'marker'):
        assert '\u2014' not in (r.get(k) or ''), (r['id'], k)
assert len({r['id'] for r in seed['reports']} | {r['id'] for r in dx['reports']}) == len(seed['reports']) + len(dx['reports'])
json.dump(seed, open(W + 'seed_j27a.json', 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(dx, open(W + 'seed_dx03.json', 'w', encoding='utf-8'), ensure_ascii=False)

# ------------------------------------------------------------------ papers list
ab = json.load(open(W + 'seed_ab01.json')); pa = {x['id']: x for x in ab['reports']}
e = ab['papers']['PA_DX_WB_B31_1483']   # the Li entry lives in the 'papers' dictionary, new entries go to 'reports' (as batch2 does)
if 'completed from the paper' not in e['notes']:
    e['notes'] = e['notes'].rstrip('; ') + f"; completed from the paper {TODAY}: flanking markers, LOD, PVE and positions added to {stats['placed B'] + stats['placed C']} records, 3 records added"
if 'PA_' + KSRC not in pa:
    ab['reports'].append({'id': 'PA_' + KSRC, 'disease': 'Powdery mildew', 'type': 'Mapping', 'authors': 'Kaur et al. (2026)',
                          'title': 'Mapping of a Powdery Mildew Resistance Locus From a Wheat-Aegilops triuncialis Introgression Line Using QTL-Seq', 'journal': '',
                          'link': 'https://doi.org/10.1111/ppa.70352', 'check': 'S', 'in_atlas': True, 'status': 'Added to atlas', 'assignee': '', 'where': '',
                          'notes': f'1 locus record (QPm.eubs-2B), read from the paper {TODAY}; citation checked against Crossref (Plant Pathology 76(1):e70352, online 31 Dec 2026)'})
json.dump(ab, open(W + 'seed_ab01.json', 'w', encoding='utf-8'), ensure_ascii=False)

# ------------------------------------------------------------------ seed registration
h = open(W + 'index.html', encoding='utf-8').read()
if '"seed_j27a.json"' not in h:
    assert h.count('"seed_fix03d.json"]') == 1
    h = h.replace('"seed_fix03d.json"]', '"seed_fix03d.json","seed_j27a.json"]')
    open(W + 'index.html', 'w', encoding='utf-8').write(h)
print(dict(stats))
