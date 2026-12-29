"""29 Dec 2026 (round 4, batch 3): correction of one earlier decision. Zhang et al. 2019 (DX_WB_B39_1886, Crop Pasture Sci 70:509) map QTL for six textural traits of northern-style Chinese steamed bread
(hardness, springiness, cohesiveness, resilience, gumminess, chewiness; hardness is "Hardness (g)" of the steamed bread, measured with a texture analyser). Record DX-13365 (QHa-4A, 'one QTL for hardness (QHa-4A)')
had been filed under 'Grain hardness' (kernel hardness) on 25 Dec 2026; it is a steamed bread trait, like the other five. Moves it to the new class 'Steamed bread hardness' (Quality).
Usage: python3 -I fix_steamed_bread_hardness.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(HERE + '/../pubs_dec23d'))
import lib
S = lib.Seeds(); WEB = lib.WEB
ix = open(WEB + 'index.html', encoding='utf-8').read(); ix, added = lib.add_classes(ix, {'Steamed bread hardness': 'Quality'}); open(WEB + 'index.html', 'w', encoding='utf-8').write(ix); print('class added to DIS:', added)
n = 0
for fn, r in S.full('DX-13365'):
    assert r['source'] == 'DX_WB_B39_1886' and r['name'] == 'QHa-4A', r['name']
    r['disease'] = 'Steamed bread hardness'; r['trait'] = 'hardness of northern-style Chinese steamed bread'
    r['curation'] = r['curation'] + ' | class corrected: steamed bread hardness, not grain hardness (29 Dec 2026)'
    r['evidence'] = 'trait as reported: Hardness; read from the source paper (abstract: "six textural quality traits, one QTL for hardness (QHa-4A)"; hardness (g) of the steamed bread, Table 1)'
    r['note'] = r['note'] + ' Class corrected 29 Dec 2026: the paper measures hardness of northern-style Chinese steamed bread (texture analyser), not kernel hardness.'
    n += 1
print('records changed:', n, '| seed files written:', S.write())
