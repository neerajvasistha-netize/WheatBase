"""Li et al. (2020) Front. Plant Sci. 11:175 (atlas source EX_10_3389_FPLS_2020_00175): trait names from the paper's abbreviations and Table 1."""
import re, collections
from lib import *
SRC = 'EX_10_3389_FPLS_2020_00175'
TR = {'TKW': ('Thousand grain weight', '1,000-kernel weight (TKW)'), 'KNS': ('Grain number per spike', 'Kernel number per spike (KNS)'),
      'GWS': ('Grain weight per spike', 'Grain weight per spike (GWS)'), 'TSNS': ('Spikelet number per spike', 'Total spikelet number per spike (TSNS)'),
      'PH': ('Plant height', 'Plant height (PH)'), 'SNPP': ('Spike number per plant', 'Spike number per plant (SNPP)'),
      'SL': ('Spike length', 'Spike length (SL)'), 'FSNS': ('Fertile spikelet number', 'Fertile spikelet number per spike (FSNS)')}
UNRES = ('Other agronomic traits', 'Yield-related trait (specific trait not stated in the extraction)')
def table1():
    out = []; cur = None
    for l in open(HERE + '/li2020_table1.txt', encoding='utf-8'):
        m = re.match(r'^(TKW|KNS|GWS|TSNS|PH|SNPP)?\s+(AX-\d+)\s+(\d[ABD])\s+([\d.]+)?', l)
        if m:
            if m[1]: cur = m[1]
            out.append((cur, m[2], m[3], float(m[4]) if m[4] else None))
    return out
def run(S, rep):
    T1 = table1(); assert len(T1) == 45, len(T1)  # 3 TKW, 1 KNS, 14 GWS, 9 TSNS, 9 PH, 9 SNPP
    recs = S.src(SRC); by = collections.defaultdict(list)
    for fn, r in recs: by[r['name']].append(r)
    code = {'SL': 'SL', 'GWS': 'GWS', 'TSNS': 'TSNS', 'KNS': 'KNS', 'TKW': 'TKW'}
    seen = set()
    for fn, r in recs:
        if r['id'] in seen: continue
        seen.add(r['id'])
        m = re.match(r'trait as reported: (SL|GWS|TSNS|KNS|TKW);', r.get('evidence') or '')
        if m:
            for _, c in S.full(r['id']): c['trait'] = TR[m[1]][1]; c['trait_kind'] = 'named'
            rep['li20_good_named'] += 1
    mineral = {}
    for fn, r in recs:
        if 'Mineral' in (r.get('evidence') or ''): mineral.setdefault(r['name'], {})[r['id']] = r
    have = collections.defaultdict(set)
    for fn, r in recs:
        m = re.match(r'trait as reported: (SL|GWS|TSNS|KNS|TKW);', r.get('evidence') or '')
        if m: have[r['name']].add(m[1])
    pairs = collections.defaultdict(list)
    for t, m, c, p in T1: pairs[m].append((t, c, p))
    assigned = ambiguous = 0; added = 0; amb_ids = set()
    for m, lst in pairs.items():
        unc = [t for t, c, p in lst if t not in have[m]]; mins = mineral.get(m, {})
        if len(mins) == 1 and len(unc) == 1:
            rid, r = next(iter(mins.items())); t = unc[0]
            for fn, c in S.full(rid):
                c['_disease_was'] = c['disease']; c['disease'] = TR[t][0]; c['trait'] = TR[t][1]; c['trait_kind'] = 'named'
                c['evidence'] = f'trait as reported: {t}; {TR[t][1]} (assigned from Table 1 of the paper: marker {m})'
                c['note'] = c['note'].replace('for Mineral / heavy metal trait', f'for {TR[t][1]}', 1) + f' The extraction labelled this row "Mineral / heavy metal trait" (a placeholder); the paper\'s Table 1 lists {m} for {TR[t][1]} and the other traits of this marker are already present, so the trait was assigned from Table 1.'
                c['curation'] += ' | trait name corrected from Li et al. (2020) Table 1 (23 Dec 2026)'
            assigned += 1; amb_ids.add(rid)
        elif len(mins) == 0 and unc:
            for t in unc:
                c = next(c for t2, c, p in lst if t2 == t); p = next(p for t2, c2, p in lst if t2 == t)
                if p is None: continue
                base = by[m][0] if by.get(m) else None
                n = fresh(base, f'EXB-LI20-{m}-{t}') if base else {"id": f'EXB-LI20-{m}-{t}', "name": m, "marker": m, "source": SRC, "country": "China", "species": "Triticum aestivum (bread wheat)"}
                n.update({"cls": "MTA", "disease": TR[t][0], "pve": "", "stat": "", "grade": "B", "curation": "Li et al. (2020) Table 1 (23 Dec 2026)",
                          "evidence": f'trait as reported: {t}; {TR[t][1]} (Table 1)', "trait": TR[t][1], "trait_kind": "named",
                          "note": f'MTA reported by Li et al. (2020) for {TR[t][1]}. Peak marker: {m}. Listed in Table 1 of the paper for this trait; not among the rows of the Table S5 extraction. P-value and PVE are not given in Table 1. ' + ('Position taken from the other rows of the same marker in this paper.' if base else 'Position (Mb) from Table 1 of the paper (RefSeq v1.0).')})
                n.setdefault('chr', c)
                if not base: put_v1(n, c, p)
                S.add(recs[0][0], n); added += 1; continue
        elif mins: ambiguous += len(mins)
    left = 0
    for m, mins in mineral.items():
        for rid, r in mins.items():
            if rid in amb_ids: continue
            for fn, c in S.full(rid):
                c['_disease_was'] = c['disease']; c['disease'], c['trait'] = UNRES; c['trait_kind'] = 'named'
                c['evidence'] = 'trait as reported: one of the yield-related traits of the paper (the extraction column held a placeholder, "Mineral / heavy metal trait")'
                c['note'] = c['note'].replace('for Mineral / heavy metal trait', 'for a yield-related trait of the paper (PH, FSNS, SNPP or another; the extraction label "Mineral / heavy metal trait" was a placeholder)', 1) + ' Table S5 of the paper is needed to name the trait of this row.'
                c['curation'] += ' | placeholder trait label replaced (23 Dec 2026)'
            left += 1
    rep['li20'] = dict(assigned_from_table1=assigned, added_from_table1=added, unresolved_placeholder=left, table1_rows=len(T1))
    set_paper_note(S, 'PA_EX_10_3389_FPLS_2020_00175', 'Trait names corrected 23 Dec 2026 using the paper\'s trait abbreviations and Table 1; the placeholder trait "Mineral / heavy metal trait" was removed.')
    return {}
