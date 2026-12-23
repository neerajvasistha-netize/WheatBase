"""Yang et al. (2020) Front. Plant Sci. 11:1091 (atlas source SX_029): trait names from the paper's Tables 1 and 4."""
import re, collections
from lib import *
SRC = 'SX_029'
CODE = {'CDB': 'GPC', 'GPC': 'GPC', 'DF': 'TSC', 'TSC': 'TSC', 'MJ': 'WGC', 'WGC': 'WGC', 'CJZ': 'SV', 'SV': 'SV', 'RZ': 'GTW', 'GTW': 'GTW',
        'CFL': 'FY', 'FY': 'FY', 'XSL': 'DWA', 'DWA': 'DWA', 'XCSJ': 'DDT', 'DDT': 'DDT', 'WDSJ': 'DST', 'DST': 'DST'}
ORDER = ['GPC', 'WGC', 'TSC', 'SV', 'GTW', 'FY', 'DWA', 'DDT', 'DST']
TRAIT = {'GPC': 'Grain protein content', 'WGC': 'Wet gluten content', 'TSC': 'Total starch content', 'SV': 'SDS sedimentation volume', 'GTW': 'Grain test weight',
         'FY': 'Flour yield', 'DWA': 'Dough water absorption', 'DDT': 'Dough development time', 'DST': 'Dough stability time'}
CLS = {'GPC': 'Grain protein content', 'WGC': 'Wet gluten content', 'TSC': 'Starch content', 'SV': 'Sedimentation value', 'GTW': 'Test weight',
       'FY': 'Flour yield', 'DWA': 'Dough water absorption', 'DDT': 'Dough development time', 'DST': 'Dough stability time'}
NEWCLS = {'Wet gluten content': 'Quality', 'Dough water absorption': 'Quality', 'Dough development time': 'Quality'}
GQ = {'GPC', 'WGC', 'TSC', 'SV', 'GTW', 'FY'}; DR = {'DWA', 'DDT', 'DST'}
ENV = {'E1': '2017', 'E2': '2018', 'E3': '2019', 'E4': 'BLUP'}
DECODE = ('Trait codes decoded with Yang et al. (2020) Tables 1 and 4: CDB = crude protein (GPC), DF = starch (TSC), MJ = wet gluten (WGC), CJZ = sedimentation value (SV), '
          'RZ = test weight (GTW), CFL = flour yield (FY), XSL = water absorption (DWA), XCSJ = development time (DDT), WDSJ = stability time (DST); E1-E4 = 2017, 2018, 2019 and BLUP.')
def t4():
    T = {}
    lines = open(HERE + '/yang2020_table4.txt', encoding='utf-8').read().split('\n'); i = 0
    while i < len(lines):
        m = re.match(r'^(q\d[ABD]-\d+)\s+(\d[ABD])\s+(AX-\d+)\s+(\d+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+(?:\u2013[\d.]+)?)\s+[\d, ]+\s+(.*)$', lines[i])
        if m:
            tr = m[9]; j = i + 1
            while j < len(lines) and lines[j].strip() and not re.match(r'^q\d|^a\s|^\s*Core', lines[j]) and re.match(r'^\s+[A-Z]{2,3}_E\d', lines[j]): tr += ' ' + lines[j].strip(); j += 1
            mb = [float(x) for x in m[8].split('\u2013')]
            T[m[1]] = dict(chr=m[2], snp=m[3], bp=int(m[4]), mb=mb, traits=re.findall(r'([A-Z]{2,3})_E(\d)', tr))
        i += 1
    return T
def toks(note):
    m = re.search(r'\(trait as reported: ([^)]*)\)', note)
    return re.findall(r'([A-Z]+)_E(\d)', m[1]) if m else []
def run(S, rep):
    T = t4(); assert len(T) == 40, len(T)
    recs = [(fn, r) for fn, r in S.src(SRC)]
    mta = [r for fn, r in recs if r['cls'] == 'MTA']; qtn = [r for fn, r in recs if r['cls'] == 'QTN']
    # ---- MTA: one record per trait; rows of the same SNP with the same PVE/LOD (the three Table S5 sheets) are merged
    groups = collections.OrderedDict()
    for r in mta: groups.setdefault((r['name'], r['pve'], r['stat']), []).append(r)
    nrec = 0; mism = []; GT = {}
    for key, rows in groups.items():
        tr = GT[key] = collections.defaultdict(set)
        for r in rows:
            for c, e in toks(r['note']): tr[CODE[c]].add(int(e))
    for (snp, pve, stat), rows in groups.items():
        tr = GT[(snp, pve, stat)]
        orig = rows[0]
        for extra in rows[1:]: S.remove(extra['id'])
        old = orig['disease']; first = True
        order = [t for t in ORDER if t in tr]
        for t in order:
            envs = ', '.join(f'E{e} ({ENV["E"+str(e)]})' for e in sorted(tr[t]))
            if first:
                targets = [(fn, r) for fn, r in S.copies(orig['id'])]; rid = orig['id']
            else:
                rid = f"{orig['id']}-{t}"; targets = []
            def build(r):
                r['disease'] = CLS[t]; r['trait'] = TRAIT[t]; r['trait_kind'] = 'named'; r['_disease_was'] = old
                r['evidence'] = f'trait as reported: {TRAIT[t]}; environments: {envs}'
                base = re.sub(r' for [^.]*?\(trait as reported: [^)]*\)\.', ' for ' + TRAIT[t] + '.', r['note'].split(' | trait codes')[0], count=1)
                r['note'] = base + f' Environments with a significant association: {envs}. ' + DECODE + ' PVE and LOD are those of the SNP/region reported in the supplementary table, not trait-specific.'
                if 'trait names corrected' not in r['curation']: r['curation'] += ' | trait names corrected from Yang et al. (2020) Tables 1 and 4 (23 Dec 2026)'
            if first:
                for fn, r in targets: build(r)
            else:
                for fn, r0 in S.copies(orig['id']):
                    n = fresh(r0, rid); build(n); S.add(fn, n); nrec += 1; break
            first = False
        if not order: mism.append(snp)
        rep['yang_mta_groups'] += 1
    rep['yang_mta_new'] = nrec; rep['yang_mta_nodecode'] = mism
    # ---- core-region check: decoded traits of the SNP vs Table 4
    agree = 0; dis = []
    for reg, v in T.items():
        got = set()
        for (snp, pve, stat), tr in GT.items():
            if snp == v['snp']: got |= set(tr)
        want = {t for t, e in v['traits']}
        (agree := agree + 1) if want <= got else dis.append((reg, sorted(want - got)))
    rep['yang_t4_traits_covered'] = f'{agree}/40'; rep['yang_t4_missing'] = dis
    # ---- QTN: positions and single-trait resolution
    res = unres = unplaced = placed = 0
    for r in qtn:
        reg = r['name']; cat = 'DR' if (r.get('trait') or '').startswith('Dough') else 'GQ'; tr = {t for t, e in T[reg]['traits']} if reg in T else None
        for fn, c in S.copies(r['id']):
            if reg in T:
                mb = T[reg]['mb']; put_v1(c, T[reg]['chr'], mb[0], mb[1] if len(mb) > 1 else None); placed += 1
                c['note'] = re.sub(r' Position as reported: [^.]*? \(IWGSC refseq V1\.1\)\.', f' Region position from Yang et al. (2020) Table 4 ({"-".join(f"{x:g}" for x in mb)} Mb, IWGSC RefSeq v1.0/v1.1).', c['note'])
            else:
                unplace(c); unplaced += 1
                c['note'] = re.sub(r' Position as reported: [^.]*? \(IWGSC refseq V1\.1\)\.', ' The earlier extraction stored the region number as the position; it was removed because the paper gives positions only for the 40 core regions (Table 4).', c['note'])
                c['grade'] = 'C'
            if tr is not None:
                cand = sorted((tr & (GQ if cat == 'GQ' else DR)), key=ORDER.index)
                if len(cand) == 1:
                    t = cand[0]; c['_disease_was'] = c['disease']; c['disease'] = CLS[t]; c['trait'] = TRAIT[t]; c['trait_kind'] = 'named'
                    c['note'] += f' Trait resolved from Table 4: region {reg} lists only {TRAIT[t]} among the {"grain quality traits" if cat == "GQ" else "dough rheological properties"}.'
                else:
                    c['note'] += f' Table 4 lists for region {reg}: ' + (', '.join(TRAIT[x] for x in cand) if cand else 'none of this group') + ' (specific trait of this QTN not given).'
            c['trait'] = c.get('trait') or 'Grain quality traits (specific trait not given per QTN)'
            if 'trait names corrected' not in c['curation']: c['curation'] += ' | trait and position checked against Yang et al. (2020) Tables 1 and 4 (23 Dec 2026)'
        if reg in T and len(cand) == 1: res += 1
        else: unres += 1
    rep['yang_qtn'] = dict(core_placed=placed, unplaced=unplaced, resolved=res, left_category_level=unres)
    set_paper_note(S, 'PA_SX_029', 'Trait names corrected 23 Dec 2026 from the paper (Tables 1, 4): pinyin codes decoded, one record per trait; QTN region positions from Table 4.')
    return NEWCLS
