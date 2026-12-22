#!/usr/bin/env python3
"""Attach experiment locations from a ChatGPT extraction batch to the atlas records.

usage: python3 -I load_batch.py <batch.tsv> <batch-tag> [--apply]
Without --apply nothing is written. Every seed file is scanned, because a record id can sit in
several seed files and all copies must stay identical (the page keeps the last one it reads).
"""
import csv, json, glob, re, sys, collections, os
tsv, tag = sys.argv[1], sys.argv[2]; apply = '--apply' in sys.argv
WEB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'web')
SKIP_STATUS = ('pdf_not_found',)
rows = [r for r in csv.DictReader(open(tsv, encoding='utf-8'), delimiter='\t')]
NOTE_KEYS = re.compile(r'invalid|omitted|differs|transposed|conflict|ambiguous|approximate|unresolved|unspecified|identity|sign|printed', re.I)
WITHHOLD = {  # (source, locality): reason the printed coordinates are not stored
 ('EX_10_3389_FPLS_2020_00175', 'Shijiazhuang'): None,  # placeholder, see below
}
def num(v):
    try: return float(v)
    except Exception: return None
by = collections.OrderedDict()
report = collections.Counter(); notes = []
for r in rows:
    if any(s in (r['status'] or '') for s in SKIP_STATUS): report['rows skipped (pdf not found)'] += 1; continue
    sid = r['source_id']; s = {}
    def put(k, v):
        if v not in (None, ''): s[k] = v
    put('site', r['site_name']); put('locality', r['locality']); put('admin', r['admin_area'])
    s['country'] = r['country'] or 'Not stated'
    put('iso2', r['iso2']); lat, lon = num(r['latitude']), num(r['longitude'])
    cn = None
    if (lat is None) != (lon is None):
        cn = 'the source prints only one usable coordinate (the other is invalid or missing), so no pair is stored'
        lat = lon = None
    elif lat is not None and lat == int(lat) and lon == int(lon):
        cn = 'coordinates are printed to whole degrees, so the position is approximate'
    if lat is not None: s['lat'], s['lon'] = lat, lon
    put('alt_m', num(r['altitude_m'])); put('years', r['years']); put('season', r['season']); put('trial', r['trial_type'])
    put('env', r['environment_code']); put('conf', r['confidence']); put('quote', r['evidence_quote']); put('where', r['evidence_where'])
    st = (r['status'] or '').split(';', 1)
    extra = st[1].strip() if len(st) > 1 else ''
    if extra and NOTE_KEYS.search(extra) and cn is None: cn = extra
    if cn: s['coord_note'] = cn
    by.setdefault(sid, {'sites': [], 'aff': r['affiliation_countries']})['sites'].append((s, r['site_no']))
if os.environ.get('WITHHOLD'):
    for spec in os.environ['WITHHOLD'].split(','):
        sid, loc = spec.split(':')
        for s, _ in by[sid]['sites']:
            if s.get('locality') == loc and 'lat' in s:
                del s['lat'], s['lon']; s['coord_note'] = 'the printed coordinates do not fall in the place named, so none are stored'; report['coordinates withheld'] += 1
files = {}; recs = collections.defaultdict(list)
for f in sorted(glob.glob(os.path.join(WEB, 'seed_*.json'))):
    t = open(f, encoding='utf-8').read(); d = json.loads(t)
    compact = json.dumps(d, ensure_ascii=False, separators=(',', ':')) == t.rstrip('\n')
    files[f] = (d, compact)
    for r in d.get('reports', []):
        if r.get('source') in by: recs[r['id']].append(r)
def codes(env):
    return [c.strip() for c in re.split(r';', env or '') if len(c.strip()) >= 3]
def pick(sites, r):
    if len(sites) == 1: return [0], 'one'
    txt = ' '.join(str(r.get(k) or '') for k in ('note', 'evidence', 'name', 'marker'))
    hit = [i for i, (s, _) in enumerate(sites) if any(re.search(r'(?<![A-Za-z0-9])' + re.escape(c) + r'(?![A-Za-z0-9])', txt) for c in codes(s.get('env')))]
    if len(hit) == 1: return hit, 'split'
    return list(range(len(sites))), 'list'
kinds = collections.Counter(); cty = collections.Counter(); conflict = collections.Counter(); chg = 0
for rid, copies in recs.items():
    r0 = copies[0]; sites = by[r0['source']]['sites']; aff = by[r0['source']]['aff']
    idx, kind = pick(sites, r0)
    chosen = [dict(sites[i][0]) for i in idx]
    stated = [s for s in chosen if s['country'] != 'Not stated']
    exact = (kind in ('one', 'split')) and len(chosen) == 1
    locx = {'n': len(chosen) if not exact else 1, 'exact': exact, 'sites': chosen}
    if aff: locx['aff'] = aff
    locx['batch'] = tag
    if stated:
        names = []
        for s in stated:
            if s['country'] not in names: names.append(s['country'])
        country = '; '.join(names)
    else:
        country = f'Not stated (affiliation: {aff})' if aff else 'Not stated'
    for r in copies:
        old = r.get('country')
        if old and not str(old).startswith(('Not stated', 'Not available')) and old != country:
            conflict[(r['source'], old, country)] += 1
            country_use = old
        else: country_use = country
        r['locx'] = locx; r['country'] = country_use; chg += 1
    kinds[kind] += 1; cty[country] += 1
print('sources', len(by), 'records', len(recs), 'copies updated', chg)
print('how sites were attached (records):', dict(kinds))
print('top countries:', cty.most_common(12))
print('kept an existing stated country over the new one:', sum(conflict.values()), 'copies;', len(conflict), 'source/country pairs')
for k, v in list(conflict.items())[:10]: print('   ', k, v)
print(dict(report))
if apply:
    for f, (d, compact) in files.items():
        if any(r.get('batch') == tag for r in [x.get('locx') or {} for x in d.get('reports', [])]):
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write(json.dumps(d, ensure_ascii=False, separators=(',', ':')) if compact else json.dumps(d, ensure_ascii=False))
    print('written')
