#!/usr/bin/env python3
"""Attach experiment locations from WheatBase_experiment_locations.xlsx (owner, 23 Dec 2026) to the atlas records.
usage: python3 -I load_xlsx_dec23.py <workbook.xlsx> [--apply]
 - 'Reported site', 'Supplement' and 'Abstract' rows (131 studies, 1,974 records) get their sites (country, ISO2, locality, admin area, evidence page);
   no coordinates, because the workbook gives none.
 - 'Affiliation' rows (311 studies) keep 'Not stated (affiliation: <country of the first author's address>)'; the address is never treated as a site.
 - 'Unresolved' and 'Candidate' rows (161 studies) are left untouched.
Every seed file is scanned, because a record id can sit in several seed files and all copies must stay identical."""
import sys, os, json, glob, re, collections
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import xlsx_sites as X, xlsx_aff as A
TAG = 'loc-2026-12-23b'; WEB = os.path.join(HERE, '..', '..', 'web')
xlsx = sys.argv[1]; apply = '--apply' in sys.argv
L = pd.read_excel(xlsx, sheet_name='Locations', header=4).iloc[:, 1:]
E = pd.read_excel(xlsx, sheet_name='Evidence', header=4).iloc[:, 1:].set_index('Source ID')
T = pd.read_excel(xlsx, sheet_name='Trial details', header=4).iloc[:, 1:]
nn = lambda v: None if (v is None or (isinstance(v, float) and v != v) or str(v).strip() in ('', 'nan')) else str(v).strip()
spec = {}; report = collections.Counter(); manual_aff = {}
for _, r in L.iterrows():
    sid, st = r['Source ID'], r['Evidence status']
    if st in ('Reported site', 'Supplement', 'Abstract'):
        sites = X.OVERRIDES.get(sid) or X.default(nn(r['Experiment location(s)']) or '', nn(r['Experiment country / countries']))
        page = nn(E.loc[sid, 'Page or section']) if sid in E.index else None
        out = []
        for s in sites:
            s = dict(s); assert s.get('country') in X.ISO, (sid, s)
            s['iso2'] = X.ISO[s['country']]
            partial = s.pop('partial', False) or st == 'Abstract'
            s['conf'] = 'partial' if partial else 'stated'
            s['where'] = 'Abstract (methods not verified)' if st == 'Abstract' else (page or '')
            if not s['where']: del s['where']
            if re.search(r'greenhouse', ' '.join(str(s.get(k) or '') for k in ('site', 'locality')), re.I): s['trial'] = 'greenhouse'
            out.append(s)
        if sid == 'WU2025NG':  # Table S5: trial code and season of every stripe rust trial (the 20YL leaf rust entry is not used)
            t = T[(T['Source ID'] == sid) & (T['Disease codes'].astype(str).str.contains('YR'))]
            by = collections.OrderedDict()
            for _, q in t.iterrows(): by.setdefault(q['Site'], []).append((q['Trial code'], q['Season']))
            out = []
            for site, tr in by.items():
                out.append({'locality': site, 'country': 'China', 'iso2': 'CN', 'years': ', '.join(dict.fromkeys(y for _, y in tr)), 'trial': 'field', 'env': '; '.join(c for c, _ in tr), 'conf': 'stated', 'where': 'Table S5 of the supplement (stripe rust trials)'})
        spec[sid] = {'kind': 'site', 'sites': out, 'aff': None}
    elif str(st).startswith('Affiliation'):
        addr = nn(r['First-author address only']); c = A.MANUAL.get(sid) or A.aff_country(addr)
        if c is None: manual_aff[sid] = addr
        note = ('Only the bibliographic record or a preview could be read, so the methods were not checked and may name a site.' if 'limited' in st
                else 'No experiment site was found in the searchable text.')
        spec[sid] = {'kind': 'aff', 'aff': c, 'note': note}
    else: report['studies left untouched (' + st + ')'] += 1
assert not manual_aff, manual_aff
files = {}; recs = collections.defaultdict(list)
def ser(d):
    for ea in (False, True):
        for sep in (None, (',', ':')):
            yield ea, sep
for f in sorted(glob.glob(os.path.join(WEB, 'seed_*.json'))):
    t = open(f, encoding='utf-8').read(); d = json.loads(t); fmt = None
    if not any(r.get('source') in spec for r in d.get('reports', [])): continue
    for ea, sep in ser(d):
        if json.dumps(d, ensure_ascii=ea, **({'separators': sep} if sep else {})) == t.rstrip('\n'): fmt = (ea, sep); break
    assert fmt, 'cannot round-trip ' + f
    files[f] = (d, fmt)
    for r in d['reports']:
        if r.get('source') in spec: recs[r['id']].append(r)
print('seed files holding these sources:', len(files), '| distinct records:', len(recs))
chg = 0; kinds = collections.Counter(); cty = collections.Counter(); keep = 0
for rid, copies in recs.items():
    r0 = copies[0]; sp = spec[r0['source']]
    if sp['kind'] == 'site':
        ch = [{k: v for k, v in s.items() if k != 'dis'} for s in sp['sites'] if not s.get('dis') or r0.get('disease') in s['dis']]
        if not ch: ch = [{k: v for k, v in s.items() if k != 'dis'} for s in sp['sites']]; report['records with no site for their disease: all sites listed'] += 1
        exact = len(ch) == 1
        locx = {'n': 1 if exact else len(ch), 'exact': exact, 'sites': ch, 'batch': TAG}
        names = []
        for s in ch:
            if s['country'] not in names: names.append(s['country'])
        country = '; '.join(names); kinds['site, exact' if exact else 'site list'] += 1
    else:
        locx = {'n': 1, 'exact': True, 'sites': [{'country': 'Not stated', 'trial': 'not stated', 'conf': 'not stated', 'coord_note': sp['note']}], 'batch': TAG}
        if sp['aff']: locx['aff'] = sp['aff']
        country = f"Not stated (affiliation: {sp['aff']})" if sp['aff'] else 'Not stated'; kinds['affiliation only'] += 1
    for r in copies:
        old = r.get('country')
        if old and not str(old).startswith(('Not stated', 'Not available')) and old != country: keep += 1; continue
        r['locx'] = locx; r['country'] = country; chg += 1
    cty[country] += 1
print('copies updated', chg, '| kept an existing stated country:', keep); print(dict(kinds)); print(dict(report)); print('top:', cty.most_common(10))
if apply:
    for f, (d, (ea, sep)) in files.items():
        with open(f, 'w', encoding='utf-8') as fh: fh.write(json.dumps(d, ensure_ascii=ea, **({'separators': sep} if sep else {})))
    print('written', len(files), 'files')
