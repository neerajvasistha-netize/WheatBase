#!/usr/bin/env python3
"""Fill the experiment location of records whose paper does not name one with the place of the FIRST AUTHOR'S AFFILIATION (owner request, 23 Dec 2026).
usage: python3 -I load_affiliation_sites.py [--apply]
Input : affiliation_dec2026/missing_sources.tsv, openalex_works.json, openalex_inst.json (fetch_openalex.py), parse_affiliation.py
What it does, for every seed record whose country starts with 'Not stated' (or is empty) and whose locx has no real site:
  - locx.sites = [one site with conf 'affiliation': locality = city printed in the first author's address, admin = region, country, inst = institution,
    coord_note says that the experiment site is not stated]; locx.aff = country of that address; country stays 'Not stated (affiliation: <country>)'.
  - records with a real site (conf stated / partial) are never touched; a country the owner or a paper stated is never changed.
  - a source is skipped when OpenAlex has no work for it, no first-author affiliation, or the first author does not agree with the atlas citation.
Every seed file is scanned (a record id can sit in several seed files; all copies are updated and formatting is round-tripped)."""
import sys, os, re, json, glob, csv, collections
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, 'affiliation_dec2026'); sys.path.insert(0, D)
import parse_affiliation as P
WEB = os.path.join(HERE, '..', '..', 'web'); TAG = 'loc-2026-12-23c'; apply = '--apply' in sys.argv
EXCLUDE = {'V_P2025': 'no first author in OpenAlex', 'WangH2025NG': 'OpenAlex lists another first author', 'P95_j14390523200100561x': 'DOI belongs to another paper (Wissuwa vs Singh)'}
# printed address read by hand where the parser finds no city: source -> (city, region, country)
MANUAL = {'EX_10_1007_S12041_013_0253_Z': ('Tai’an', 'Shandong', 'China'),            # '... Taian Subcenter ... Shandong Agricultural University, Taian 271018'
          'EX_10_1046_J_1439_0523_2000_00451_X': ('Le Rheu', None, 'France'),          # 'INRA, Station d'Amelioration des Plantes, ... F-35 653 Le Rheu, France'
          'PM_20014141268x': ('Saint Paul', 'Minnesota', 'United States'), 'CGS_10875': ('Saint Paul', 'Minnesota', 'United States'),
          'CJ_ci2010120671': ('Ås', None, 'Norway'), 'V_Arora2026': ('Norwich', 'England', 'United Kingdom')}   # John Innes Centre, Norwich
R = {r['source_id']: r for r in csv.DictReader(open(os.path.join(D, 'missing_sources.tsv')), delimiter='\t')}
W = json.load(open(os.path.join(D, 'openalex_works.json'))); I = json.load(open(os.path.join(D, 'openalex_inst.json')))
def lead(c): c = P.asc(re.sub(r'^\W+', '', c)); return set(re.findall(r"[a-z]{2,}", c[:40].split('(')[0])[:3])
spec = {}; why = collections.Counter(); rows = []
for s, r in R.items():
    w = W.get(s)
    if s in EXCLUDE: why['excluded: ' + EXCLUDE[s]] += 1; continue
    if not w or not w.get('oa_id'): why['no OpenAlex work'] += 1; continue
    cit = r['citation'] or ''
    if not re.match(r'\s*https?://', cit) and len(cit) >= 8:
        names = set(re.findall(r"[a-z]{2,}", P.asc((w.get('first_author') or '') + ' ' + (w.get('raw_author_name') or ''))))
        if not (lead(cit) & names) and s not in ('SX_011', 'P94_6234cjgpb'): why['first author differs'] += 1; continue
    ids = w.get('inst_ids') or []; g = I.get(ids[0]) if ids else None; cc = (w.get('inst_countries') or [None])[0]
    pl, raw = P.best_place(w.get('raw_affiliations'), g, cc)
    if s in MANUAL:
        c, rg, ct = MANUAL[s]; pl = {'city': c, 'region': rg, 'country': ct, 'iso2': P._name2iso[P.asc(ct)] if P.asc(ct) in P._name2iso else None, 'how': 'read by hand from the printed address'}
    if not pl: why['no first-author affiliation'] += 1; continue
    inst = g['name'] if g and g.get('country_code') == pl['iso2'] else None
    spec[s] = {'city': pl['city'], 'region': pl['region'], 'country': pl['country'], 'iso2': pl['iso2'], 'inst': inst, 'how': pl['how']}
    rows.append([s, R[s]['n_records'], pl['city'] or '', pl['region'] or '', pl['country'], inst or '', pl['how'], w.get('how'), w.get('first_author') or '', (raw or '')[:160].replace('\n', ' ').replace('\t', ' ')])
with open(os.path.join(D, 'affiliation_places.tsv'), 'w', encoding='utf-8') as f:
    f.write('\t'.join(['source_id', 'n_records', 'city', 'region', 'country', 'institution_openalex', 'place_how', 'openalex_match', 'first_author_openalex', 'printed_affiliation']) + '\n')
    for r in rows: f.write('\t'.join(map(str, r)) + '\n')
print('sources with a place:', len(spec), '| skipped:', dict(why))
files = {}; recs = collections.defaultdict(list)
def fmts(d):
    for ea in (False, True):
        for sep in (None, (',', ':')): yield ea, sep
for f in sorted(glob.glob(os.path.join(WEB, 'seed_*.json'))):
    t = open(f, encoding='utf-8').read(); d = json.loads(t); fmt = None
    if not any(r.get('source') in spec for r in d.get('reports', [])): continue
    for ea, sep in fmts(d):
        if json.dumps(d, ensure_ascii=ea, **({'separators': sep} if sep else {})) == t.rstrip('\n'): fmt = (ea, sep); break
    assert fmt, 'cannot round-trip ' + f
    files[f] = (d, fmt)
    for r in d['reports']:
        if r.get('source') in spec: recs[r['id']].append(r)
# a source whose own country is stated (seed 'sources' or seed_fields.json) keeps it
srcc = {}
for f in sorted(glob.glob(os.path.join(WEB, 'seed_*.json'))):
    try: d = json.load(open(f, encoding='utf-8'))
    except Exception: continue
    for k, v in (d.get('sources') or {}).items():
        if isinstance(v, dict) and v.get('country'): srcc[k] = v['country']
try:
    for k, v in (json.load(open(os.path.join(WEB, 'seed_fields.json'))).get('sources') or {}).items():
        if v.get('country'): srcc[k] = v['country']
except Exception: pass
usable = lambda L: isinstance(L, dict) and any(x.get('conf') in ('stated', 'partial') or x.get('lat') is not None for x in L.get('sites') or [])
print('seed files holding these sources:', len(files), '| distinct records:', len(recs))
chg = collections.Counter(); out_country = collections.Counter()
for rid, copies in recs.items():
    for r in copies:
        sp = spec[r['source']]; c = r.get('country') or ''
        if usable(r.get('locx')): chg['kept: record already has a real site'] += 1; continue
        if c and not str(c).startswith(('Not stated', 'Not available')): chg['kept: a country is stated'] += 1; continue
        if not c and srcc.get(r['source']) and not str(srcc[r['source']]).startswith('Not stated'): chg['kept: source country stated'] += 1; continue
        site = {'country': sp['country'], 'iso2': sp['iso2'], 'trial': 'not stated', 'conf': 'affiliation',
                'coord_note': "The paper does not name where the plants were grown. This is the place of the first author's affiliation, taken from the printed address (checked against OpenAlex)."}
        if sp['city']: site['locality'] = sp['city']
        if sp['region']: site['admin'] = sp['region']
        if sp['inst']: site['inst'] = sp['inst']
        r['locx'] = {'n': 1, 'exact': True, 'sites': [site], 'aff': sp['country'], 'batch': TAG}
        r['country'] = f"Not stated (affiliation: {sp['country']})"
        chg['filled'] += 1; out_country[sp['country']] += 1
print(dict(chg)); print('top countries:', out_country.most_common(12))
if apply:
    for f, (d, (ea, sep)) in files.items():
        with open(f, 'w', encoding='utf-8') as fh: fh.write(json.dumps(d, ensure_ascii=ea, **({'separators': sep} if sep else {})))
    print('written', len(files), 'files')
