#!/usr/bin/env python3
"""Resolve umbrella 'Grain quality' records into single-trait classes (owner request, 23 Dec 2026).
usage: python3 -I reclass.py [--apply]
 - Wu et al. 2022 (EX_10_1186_S12870_022_03874_5, 6,186 MTAs): one class per GlutoPeak parameter (PMT, BEM, AM, PM, A1-A5),
   read from the record's own trait name.
 - Bajgain et al. 2021 (EX_10_1002_CSC2_20432, 120 MTAs): same parameters (PMT, MT = BEM, AE), so one trait is never split over two classes.
 - Zhang et al. 2025 (SX_013, 297 MTAs): trait 'Hundred grain weight' (Table S14 trait names 'Hundred grain weight-environment1..4').
Only `disease` (and `_disease_was`) change; trait, evidence, note and positions are untouched. Every seed copy of a record is updated.
New classes are appended to DIS in web/index.html in their appropriate section (Quality / Grain)."""
import sys, os, json, glob, re, collections, hashlib, colorsys
HERE = os.path.dirname(os.path.abspath(__file__)); WEB = os.path.join(HERE, '..', '..', 'web')
apply = '--apply' in sys.argv
WU, BAJ, ZH = 'EX_10_1186_S12870_022_03874_5', 'EX_10_1002_CSC2_20432', 'SX_013'
PMT = 'GlutoPeak peak maximum time (PMT)'; MT = 'GlutoPeak maximum torque (BEM/MT)'
CLS = {  # (source, trait text before ' — ') -> class
 (WU, 'Gluten aggregation: peak maximum time (PMT)'): PMT,
 (WU, 'Gluten aggregation: maximum torque (BEM)'): MT,
 (WU, 'Gluten aggregation: torque 15 s before the maximum torque (BEM) (AM)'): 'GlutoPeak torque 15 s before maximum (AM)',
 (WU, 'Gluten aggregation: torque 15 s after the maximum torque (BEM) (PM)'): 'GlutoPeak torque 15 s after maximum (PM)',
 (WU, 'Gluten aggregation: area from the start of the test to the first maximum (A1)'): 'GlutoPeak area A1 (start to first maximum)',
 (WU, 'Gluten aggregation: area from the first maximum to the first minimum (A2)'): 'GlutoPeak area A2 (first maximum to first minimum)',
 (WU, 'Gluten aggregation: area from the first minimum to AM (A3)'): 'GlutoPeak area A3 (first minimum to AM)',
 (WU, 'Gluten aggregation: area from AM to BEM (A4)'): 'GlutoPeak area A4 (AM to BEM)',
 (WU, 'Gluten aggregation: area from BEM to PM (A5)'): 'GlutoPeak area A5 (BEM to PM)',
 (BAJ, 'GlutoPeak peak maximum time (PMT)'): PMT,
 (BAJ, 'GlutoPeak maximum torque (MT)'): MT,
 (BAJ, 'GlutoPeak aggregation energy (AE)'): 'GlutoPeak aggregation energy (AE)',
 (ZH, 'Hundred grain weight'): 'Hundred grain weight',
}
SECTION = {c: 'Quality' for c in CLS.values()}; SECTION['Hundred grain weight'] = 'Grain'
def target(r):
    if r.get('disease') != 'Grain quality': return None
    return CLS.get((r.get('source'), (r.get('trait') or '').split(' \u2014 ')[0]))
def ser(d):
    for ea in (False, True):
        for sep in (None, (',', ':')): yield ea, sep
files = {}; n = collections.Counter(); ids = collections.defaultdict(set); copies = 0; unmapped = collections.Counter()
for f in sorted(glob.glob(os.path.join(WEB, 'seed_*.json'))):
    t = open(f, encoding='utf-8').read(); d = json.loads(t)
    if not any(r.get('source') in (WU, BAJ, ZH) and r.get('disease') == 'Grain quality' for r in d.get('reports', [])): continue
    fmt = next(((ea, sep) for ea, sep in ser(d) if json.dumps(d, ensure_ascii=ea, **({'separators': sep} if sep else {})) == t.rstrip('\n')), None)
    assert fmt, 'cannot round-trip ' + f
    files[f] = (d, fmt)
    for r in d['reports']:
        if r.get('source') in (WU, BAJ, ZH) and r.get('disease') == 'Grain quality':
            c = target(r)
            if c is None: unmapped[(r['source'], r.get('trait'))] += 1; continue
            copies += 1; ids[c].add(r['id']); r['_disease_was'] = r['disease']; r['disease'] = c
print('left in Grain quality (not GlutoPeak or hundred grain weight):', dict(unmapped))
print('seed files touched:', len(files), '| record copies changed:', copies)
tot = 0
for c in sorted(ids, key=lambda c: -len(ids[c])): print(f'  {len(ids[c]):5d}  {c}  [{SECTION[c]}]'); tot += len(ids[c])
print('distinct records:', tot)
ix = open(os.path.join(WEB, 'index.html'), encoding='utf-8').read()
a = ix.index('const DIS=['); b = ix.index('];', a)
used = set(re.findall(r'"(#[0-9a-fA-F]{6})"', ix[a:b])); have = set(re.findall(r'\["([^"]+)","#', ix[a:b]))
def colour(name):
    h = int(hashlib.md5(name.encode()).hexdigest(), 16)
    for k in range(400):
        hue = ((h >> 3) + k * 37) % 360 / 360
        c = '#%02x%02x%02x' % tuple(int(255 * v) for v in colorsys.hls_to_rgb(hue, 0.42 + ((h >> 11) % 5) * 0.03, 0.55))
        if c not in used: used.add(c); return c
new = [c for c in dict.fromkeys(CLS.values()) if c not in have]
add = ''.join(',["%s","%s","%s"]' % (c, colour(c), SECTION[c]) for c in new)
print('new DIS classes:', len(new))
if apply:
    ix = ix[:b] + add + ix[b:]; open(os.path.join(WEB, 'index.html'), 'w', encoding='utf-8').write(ix)
    for f, (d, (ea, sep)) in files.items():
        open(f, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=ea, **({'separators': sep} if sep else {})))
    print('written', len(files), 'seed files + index.html')
