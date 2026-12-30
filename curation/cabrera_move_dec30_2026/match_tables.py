"""30 Dec 2026, round 7, step 1: check the 86 Cabrera records left in 'Grain quality' against the supplementary tables they were extracted from,
and write table_match_r7.csv (one row per record: what the table row says). Needs the extracted paper texts (a folder with <source>.txt files).
Usage: python3 -I match_tables.py [TEXT_DIR]   (default /home/claude/work/txt/)"""
import sys, os, re, csv, collections, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location('pubslib', HERE + '/../pubs_dec23d/lib.py'); _pl = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_pl)
TXT = (sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/txt/').rstrip('/') + '/'
S14, S15 = 'EX_10_2135_CROPSCI2013_09_0601', 'EX_10_1007_S00122_015_2580_3'
S = _pl.Seeds()
out = []; stat = collections.Counter()
# ---- Cabrera 2014, Supplementary Table S1 (type, chromosome, interval, length, markers, R2, p-value, |change in frequency|, loci gaining (+) or losing (-) an allele)
L = open(TXT + S14 + '.txt', errors='replace').read().split('\n')
i0 = next(i for i, l in enumerate(L) if l.startswith('Supplementary Table S1.'))
rows = []
for l in L[i0:i0 + 120]:
    p = l.split('\t')
    if len(p) >= 8 and p[0] in ('DArT', 'SNP'): rows.append(p)
    elif rows and l.startswith('### SUPP'): break
pv = lambda x: None if x.strip().startswith('<') else float(x)
for fn, r in sorted(S.src(S14), key=lambda x: x[1]['id']):
    if 'disease' not in r: continue
    st = float(r['stat'].replace('P ', '')) if (r.get('stat') or '').startswith('P ') else None
    cand = [p for p in rows if p[1].strip() == r['chr'] and p[5].strip() == r['pve'] and pv(p[6]) is not None and st is not None and abs(pv(p[6]) - st) < 1e-9]
    types = {p[0] for p in cand}
    if len(cand) == 1:
        p = cand[0]; nm = 'number of markers in the region' if r['name'] == p[4].strip() else ('number of loci gaining (+) or losing (-) an allele' if r['name'] == p[8].strip() else '')
        out.append((r['id'], S14, p[0], '', nm, ' | '.join(x.strip() for x in p))); stat['2014 matched to one table row'] += 1
    elif cand:
        out.append((r['id'], S14, types.pop() if len(types) == 1 else '', '', '', f'{len(cand)} table rows share chromosome, R2 and p-value')); stat['2014 two candidate rows'] += 1
    else:
        out.append((r['id'], S14, '', '', '', 'no table row found')); stat['2014 no match'] += 1
# ---- Cabrera 2015, Supplementary Table 3 (population, chromosome, block length in cM, markers in block, frequency and source of the predominant allele)
L = open(TXT + S15 + '.txt', errors='replace').read().split('\n')
i0 = next(i for i, l in enumerate(L) if l.startswith('Supplementary Table 3.'))
rows = [p for p in (l.split('\t') for l in L[i0:i0 + 90]) if len(p) >= 5 and re.match(r'^\d[A-D]$', p[1].strip())]
for fn, r in sorted(S.src(S15), key=lambda x: x[1]['id']):
    if 'disease' not in r: continue
    cm = float(re.search(r'Genetic position \(cM\): ([\d.]+\d)', r['note']).group(1)); fav = re.search(r'Favourable allele: (.*?)\. Donor', r['note']).group(1).strip()
    cand = [p for p in rows if p[1].strip() == r['chr'] and p[3].strip() == r['name'] and float(p[2]) == cm and p[4].strip() == fav]
    if len(cand) == 1:
        p = cand[0]; out.append((r['id'], S15, '', p[0].strip(), 'number of markers in the block', ' | '.join(x.strip() for x in p))); stat['2015 matched to one table row'] += 1
    else:
        out.append((r['id'], S15, '', '', '', f'{len(cand)} table rows match')); stat['2015 not matched'] += 1
with open(HERE + '/table_match_r7.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Marker type (2014)', 'Population (2015)', 'What the locus name is', 'Table row']); w.writerows(out)
print(dict(stat), len(out))
