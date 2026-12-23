"""Li, Tai et al. (2024) Plant Commun 5:100739 (atlas source EX_10_1016_J_XPLC_2023_100739): trait names from Table S2/S4 codes; add the Table S4 rows missing from the atlas."""
import re, collections, openpyxl
from lib import *
SRC = 'EX_10_1016_J_XPLC_2023_100739'; XLSX = '/mnt/user-data/uploads/1d14b2bc-mmc2.xlsx'
NEWCLS = {'Root length': 'Root', 'Shoot length': 'Agronomic'}
TRT = {'CK': ('untreated', 'untreated seeds (control, CK)'), 'GA': ('GA3', 'seeds treated with 50 µM GA3'), 'ABA': ('ABA', 'seeds treated with 50 µM ABA')}
SITE = {'2020': 'Qingdao 2020', '2021': 'Yangling 2021', '2022': 'Yangling 2022'}
def decode(code):
    """code -> (class, trait, description)"""
    m = re.fullmatch(r'(\d{4})(CK|GA|ABA)-(\d+)h', code)
    if m:
        y, t, h = m.groups()
        return ('Pre-harvest sprouting', f'Germination percentage ({TRT[t][0]}, {h} h)',
                f'germination percentage (%) of {TRT[t][1]} after {h} h, laboratory germination test {y}')
    m = re.fullmatch(r'(\d{4})(Root|Shoot) length', code)
    if m:
        y, o = m.groups(); return (f'{o} length', f'{o} length', f'{o.lower()} length in the pre-harvest sprouting test, {SITE[y]}')
    if code == '2022PVSK':
        return ('Pre-harvest sprouting', 'Percentage of visible sprouted kernels (PVSK)', 'percentage of visible sprouted kernels per spike (PVSK), pre-harvest sprouting test, Yangling 2022')
    raise KeyError(code)
def pstat(p):
    mant, ex = f'{p:.2e}'.split('e'); mant = mant.rstrip('0').rstrip('.'); return f'P {mant}E{int(ex)}'
def run(S, rep):
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    rows = [r for r in list(wb['Table S4'].iter_rows(values_only=True))[2:] if r and r[0] and r[7] and isinstance(r[3], (int, float))]
    rep['litai_tableS4_rows'] = len(rows)
    recs = S.src(SRC); seen = set(); cnt = collections.Counter(); byk = collections.defaultdict(list); fmt_ok = pos_ok = 0
    for fn, r in recs:
        m = re.search(r'trait as reported: ([^;]+)', r['evidence'])
        code = m[1]; k = (r['name'], code); cnt[k] += 1; byk[k].append(r)
    for r in rows:
        for rec in byk.get((r[0], r[7]), []):
            fmt_ok += rec['stat'] == pstat(r[5]); pos_ok += rec['peak'] == round(r[4], 4)
    rep['litai_format_check'] = f'stat format matches {fmt_ok}, position rounding matches {pos_ok} of {len(rows)}'
    # (a) rename existing
    for fn, r in recs:
        if r['id'] in seen: continue
        seen.add(r['id'])
        code = re.search(r'trait as reported: ([^;]+)', r['evidence'])[1]; cls, trait, desc = decode(code)
        env = re.search(r'environments: (.*)$', r['evidence']); env = env[1] if env else ''
        old_trait = r['trait']
        for _, c in S.full(r['id']):
            c['_disease_was'] = c['disease']; c['disease'] = cls; c['trait'] = trait; c['trait_kind'] = 'named'
            c['evidence'] = f'trait as reported: {code}; {desc}' + (f'; environments: {env}' if env else '')
            c['note'] = c['note'].replace(f'for Pre-harvest sprouting (PHS) - {code}', f'for {trait}', 1)
            assert f'for {trait}' in c['note'], c['note'][:120]
            c['curation'] += ' | trait name corrected from Tai et al. (2024) Tables S2 and S4 (23 Dec 2026)'
        rep['litai_renamed'] += 1
    # (b) rows of Table S4 missing from the atlas
    need = collections.Counter((r[0], r[7]) for r in rows); miss = []
    used = collections.Counter()
    for r in rows:
        k = (r[0], r[7]); used[k] += 1
        if used[k] > cnt.get(k, 0): miss.append(r)
    rep['litai_missing'] = len(miss)
    added = 0
    for r in miss:
        code = r[7]; cls, trait, desc = decode(code)
        base = next(rec for fn, rec in recs if re.search(r'trait as reported: ([^;]+)', rec['evidence'])[1] == code)
        nid = f'EXB-LT24-{r[0]}-{code}'.replace(' ', '_')
        n = fresh(base, nid)
        qtl = r[8] if r[8] else None
        env = re.search(r'environments: (.*)$', base['evidence']); env = env[1] if env else ''
        n.update({'name': r[0], 'marker': r[0], 'stat': pstat(r[5]), 'disease': cls, 'trait': trait, 'trait_kind': 'named', 'pve': '',
                  'evidence': f'trait as reported: {code}; {desc}' + (f'; environments: {env}' if env else ''),
                  'curation': 'owner-supplied Table S4 (mmc2.xlsx), rows missing from the earlier extraction, added 23 Dec 2026'})
        n.pop('_disease_was', None)
        n['note'] = (f'MTA reported by Tai et al. (2024) for {trait}. Peak marker: {r[0]}. Population: Association panel. Population details: 680 wheat accessions (Panel 1: 510 accessions; Panel 2: 232 resequenced accessions). '
                     f'Threshold: P <= 3.16e-4. Curation note: -log10(P)={r[6]}' + (f'; Near QTL/gene={qtl}' if qtl else '') + f'. Position as reported: {r[2]}:{r[3]}. Source: Table S4.')
        put_v1(n, r[2], round(r[4], 4))
        S.add(base_fn(S, 'seed_ex10.json'), n); added += 1
    rep['litai_added'] = added
    set_paper_note(S, 'PA_EX_10_1016_J_XPLC_2023_100739', 'Trait names corrected 23 Dec 2026 from the paper\'s Tables S2 and S4: germination percentage (untreated, GA3 or ABA; hours), percentage of visible sprouted kernels (PVSK), root length and shoot length; 13 Table S4 rows missing from the earlier extraction added.')
    return NEWCLS
def base_fn(S, name): return next(fn for fn in S.f if fn.endswith('/' + name))
