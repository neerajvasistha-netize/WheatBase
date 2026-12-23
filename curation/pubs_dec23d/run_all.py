#!/usr/bin/env python3
"""python3 -I run_all.py [--apply]   corrections of 23 Dec 2026 (see README.md); without --apply nothing is written"""
import sys, os, collections, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
apply = '--apply' in sys.argv
S = Seeds(); rep = collections.Counter(); newcls = {}
import fix_yang, fix_li2020, fix_litai2024, fix_mokrzycka
for m in (fix_yang, fix_li2020, fix_litai2024, fix_mokrzycka): newcls.update(m.run(S, rep))
print(json.dumps(rep, indent=1, default=str))
ix = open(WEB + 'index.html', encoding='utf-8').read()
ix2, added = add_classes(ix, newcls); print('new DIS classes:', added)
dis = set(re.findall(r'\["([^"]+)","#[0-9a-fA-F]{6}","[^"]+"\]', ix2[ix2.index('const DIS=['):ix2.index('];', ix2.index('const DIS=['))]))
bad = collections.Counter()
for src in ('SX_029', 'EX_10_3389_FPLS_2020_00175', 'EX_10_1016_J_XPLC_2023_100739', 'EX_10_3390_IJMS232315321'):
    for fn, r in S.src(src):
        if r['disease'] not in dis: bad[r['disease']] += 1
print('classes missing from DIS:', dict(bad)); assert not bad
for fn, (d, _) in S.f.items():
    ids = [r['id'] for r in d['reports']]; assert len(ids) == len(set(ids)), fn
if apply:
    n = S.write(); print('seed files rewritten:', n)
    if ix2 != ix: open(WEB + 'index.html', 'w', encoding='utf-8').write(ix2)
    for fn in sorted(S.f):
        sz = os.path.getsize(fn)
        if sz > 4_000_000: print('WARNING over 4 MB:', fn, sz)
    print('applied')
