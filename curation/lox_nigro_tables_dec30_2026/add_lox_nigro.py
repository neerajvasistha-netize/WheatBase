"""Two owner-supplied tables, 30 Dec 2026. Run from the repository root:
    python3 -I curation/lox_nigro_tables_dec30_2026/add_lox_nigro.py [--dry]

1. Lv et al. (2021) J Exp Bot 72:6247-6259, doi 10.1093/jxb/erab264 (atlas source DX_WB_B25_1185), Supplementary Table S3
   'Significant SNPs identified by GWAS for Lox activity': 166 SNP rows become 166 new MTA records (web/seed_nw03.json), class
   'Lipoxygenase activity', trait 'Lox activity' (the wording of the 14 candidate-gene records of the same paper). Positions are bp
   (Indian digit grouping in the table) and are taken as IWGSC RefSeq v1.0: 148 of the 166 SNP names are in the atlas marker table with a
   v1.0 position within 0.01 Mb of the printed one, none contradicts it. RefSeq v2.1 and the 13 cultivars by relift.py. The 'R2(%)' column is not
   copied to the PVE field (see the note text of each record): its values (0.087 to 0.259) read like fractions, so the printed value is kept in the note only.
2. Nigro et al. (2017) J Cereal Sci 75:25-34, doi 10.1016/j.jcs.2017.01.022 (atlas source DX_WB_B16_0756), Table 4: the atlas already holds 21 of the
   22 rows (DX-08740 to DX-08759 and DX-08746-t2) with the right trait. They get the table's -log10(P), R2 (%), chromosome arm and map position (cM, durum
   consensus map of Maccaferri et al. 2015). The 22nd row, IWB9073 (a SNP in the coding sequence of PAL2, sub-threshold -log10(P) 2.9), is added as a
   chromosome-level record (the marker has no physical position in the atlas marker table).
3. Paper entries PA_DX_WB_B25_1185 and PA_DX_WB_B16_0756 get their record counts; seed_nw03.json is added to the seed list of web/index.html.
"""
import json, re, os, sys, csv, copy, collections
DRY = '--dry' in sys.argv
ROOT = os.getcwd(); W = ROOT + '/web/'; HERE = ROOT + '/curation/lox_nigro_tables_dec30_2026/'
sys.path.insert(0, ROOT + '/curation/pubs_dec23d'); import lib as PL
S = PL.Seeds()
LEN = json.load(open(ROOT + '/curation/position_range_fix_dec24_2026/chr_lengths.json'))['refseq_v1.0']
SRC_LV, SRC_NG = 'DX_WB_B25_1185', 'DX_WB_B16_0756'
MARK = 'owner-supplied table, 30 Dec 2026'
NW = W + 'seed_nw03.json'; S.f[NW] = ({'reports': [], 'sources': {}}, (False, (',', ':')))

# ------------------------------------------------------------------ 1. Lv et al. 2021, Table S3
rows = [r + [''] * (9 - len(r)) for r in list(csv.reader(open(HERE + 'Lv2021_Table_S3_Lox_activity_SNPs.tsv', encoding='utf-8'), delimiter='\t'))[1:]]
assert len(rows) == 166 and len({r[0] for r in rows}) == 166
tmpl = next(r for fn, r in S.src(SRC_LV) if r.get('cls') == 'TG' and r.get('disease') == 'Lipoxygenase activity' and r.get('locx'))
new_lv = []
for i, x in enumerate(rows, 1):
    snp, ch, pos, p, maf, r2, *envs = x
    bp = int(float(pos.replace(',', ''))); mb = round(bp / 1e6, 6)
    assert bp / 1e6 <= LEN[ch] / 1e6 + 0.0005, x
    envs = [e.strip().rstrip('.') for e in envs if e.strip()]
    r = {'id': 'DX-LV21-%03d' % i, 'name': snp, 'cls': 'MTA', 'disease': 'Lipoxygenase activity', 'chr': ch, 'start': None, 'end': None, 'peak': None, 'ref': 'RefSeq v1.0',
         'marker': snp, 'pve': '', 'stat': 'P = %s' % p, 'source': SRC_LV, 'grade': 'B',
         'curation': 'Supplementary Table S3 of the paper, supplied by the owner (30 Dec 2026); position as printed (bp), taken as RefSeq v1.0 | trait as named in the table',
         'evidence': 'trait as reported: Lox activity (Table S3, significant SNPs identified by GWAS for Lox activity); environment code(s) as printed: %s' % ', '.join(envs),
         'note': ('SNP significantly associated with Lox (lipoxygenase) activity in the GWAS reported by Lv et al. (2021), Supplementary Table S3. P value %s; MAF %.4f; '
                  'the table column headed R2(%%) prints %.4f (the values of the column, 0.087 to 0.259, look like fractions rather than percentages, so it is not entered as PVE). '
                  'Environment code(s) as printed in the table: %s. Position %s bp on %s; the table does not name the assembly, it is taken as IWGSC RefSeq v1.0 '
                  '(148 of the 166 SNP names of the table are in the atlas marker table at the same v1.0 position). Source: Supplementary Table S3.') % (
                  p, float(maf), float(r2), ', '.join(envs), format(bp, ','), ch),
         'country': 'China', 'locx': copy.deepcopy(tmpl['locx']), 'species': 'Triticum aestivum (bread wheat)', 'trait': 'Lox activity', 'trait_kind': 'named'}
    PL.put_v1(r, ch, mb)
    new_lv.append(r)
print('Lv records', len(new_lv), '| v2.1 lifted', sum(1 for r in new_lv if (r['asm'].get('RefSeq v2.1') or {}).get('peak') is not None),
      '| cultivar flags', dict(collections.Counter(v.get('flag') for r in new_lv for k, v in r['asm'].items() if k not in ('RefSeq v1.0', 'RefSeq v2.1')).most_common(5)))

# ------------------------------------------------------------------ 2. Nigro et al. 2017, Table 4
TRAIT = {'p-coumaric acid': 'p-Coumaric acid content', 'Ferulic acid': 'Ferulic acid content', 'Sinapic acid': 'Sinapic acid content', 'TSPC': 'Total soluble phenolic acid content'}
ng = [r + [''] * (7 - len(r)) for r in list(csv.reader(open(HERE + 'Nigro2017_Table_4_phenolic_acid_SNPs.tsv', encoding='utf-8'), delimiter='\t'))[1:]]
assert len(ng) == 22
have = collections.defaultdict(list)
for fn, r in S.src(SRC_NG):
    if r.get('cls') == 'MTA' and str(r.get('marker', '')).startswith('IWB') and r.get('disease') in TRAIT.values(): have[(r['marker'], r['disease'])].append(r)
upd = []; add_rows = []
TAIL = ('Table 4 of the paper (text supplied by the owner, 30 Dec 2026): chromosome arm %s, map position %s cM on the consensus map of Maccaferri et al. (2015), '
        '-log10(P) %s, R2 %s %% (phenotypic variation; MLM + K + PCs, markers with -log10(P) of 3 or more are listed).')
for snp, arm, cm, tr, lp, r2, foot in ng:
    cl = TRAIT[tr]; recs = have.get((snp, cl), [])
    if len(recs) == 1:
        r = recs[0]; assert r['chr'] == arm[:2], (snp, r['chr'], arm)
        r['stat'] = '-log10(P) = %s' % lp; r['pve'] = r2; r['arm'] = arm
        r['note'] = (r.get('note') or '').rstrip() + ' ' + TAIL % (arm, cm, lp, r2)
        r['curation'] = (r.get('curation') or '') + ' | -log10(P), R2, arm and map position added from Table 4 (30 Dec 2026)'
        upd.append((r['id'], snp, cl, arm, cm, lp, r2))
    else:
        assert not recs and snp == 'IWB9073', (snp, cl, len(recs))
        add_rows.append((snp, arm, cm, tr, lp, r2, foot))
assert len(upd) == 21 and len(add_rows) == 1, (len(upd), len(add_rows))
base = next(r for fn, r in S.src(SRC_NG) if r.get('id') == 'DX-08744')       # a chromosome-level sibling (IWB40211) as the template
new_ng = []
for snp, arm, cm, tr, lp, r2, foot in add_rows:
    n = PL.fresh(base, 'DX-NIG17-01'); n.pop('_disease_was', None)
    n.update({'name': snp, 'marker': snp, 'chr': arm[:2], 'arm': arm, 'disease': TRAIT[tr], 'trait': TRAIT[tr], 'stat': '-log10(P) = %s (sub-threshold)' % lp, 'pve': r2, 'grade': 'D',
              'curation': "Table 4 of the paper, text supplied by the owner (30 Dec 2026); no physical position for this marker in the atlas marker table | trait as named in the table",
              'evidence': 'trait as reported: %s (Table 4); %s' % (TRAIT[tr], foot),
              'note': ('SNP reported by Nigro et al. (2017), Table 4, for %s; SNP within the coding sequences of the gene PAL2, associated at the sub-threshold -log10(P) of %s '
                       '(the paper lists markers with -log10(P) of 3 or more, and this SNP below that as a gene SNP). ' % (TRAIT[tr], lp)) + TAIL % (arm, cm, lp, r2) +
                      ' No physical position (chromosome only). Source: Table 4, footnote a.'})
    new_ng.append(n)
for r in new_lv + new_ng: S.add(NW, r)
print('Nigro rows updated', len(upd), '| added', len(new_ng))

# ------------------------------------------------------------------ 3. records list, paper entries, seed list
with open(HERE + 'lv2021_new_records.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Record id', 'SNP', 'Chr', 'Position bp (printed)', 'Peak Mb RefSeq v1.0', 'Peak Mb RefSeq v2.1', 'P', 'MAF', 'R2(%) as printed', 'Environment code(s)', 'Cultivar assemblies placed'])
    for r, x in zip(new_lv, rows):
        a = r['asm']; w.writerow([r['id'], x[0], x[1], x[2], r['peak'], (a.get('RefSeq v2.1') or {}).get('peak'), x[3], x[4], x[5], ', '.join(e.rstrip('.') for e in x[6:] if e),
                                  sum(1 for k, v in a.items() if k not in ('RefSeq v1.0', 'RefSeq v2.1') and v.get('flag') in ('ok', 'inverted'))])
with open(HERE + 'nigro2017_record_changes.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Record id', 'Marker', 'Class', 'Arm', 'Map position cM', '-log10(P)', 'R2 %', 'Change']); [w.writerow(list(u) + ['fields added']) for u in upd]
    for r, a in zip(new_ng, add_rows): w.writerow([r['id'], a[0], r['disease'], a[1], a[2], a[4], a[5], 'new record (PAL2 SNP, sub-threshold)'])
EXTRA = {
    'PA_' + SRC_LV: "Supplementary Table S3 (supplied by the owner, 30 Dec 2026): 166 significant SNPs for Lox activity added as MTA records (positions taken as RefSeq v1.0); 14 of the 29 Lpx candidate genes carry the trait Lox activity, the other 15 stay in Grain quality (family members found by annotation only)",
    'PA_' + SRC_NG: "Table 4 (supplied by the owner, 30 Dec 2026): the 21 marker records already held got -log10(P), R2, arm and map position; the PAL2 SNP IWB9073 (sub-threshold) added; the 14 gene-SNP records of Table 2 keep Grain quality (no trait per SNP in the table)"}
AB = W + 'seed_ab01.json'; papers = S.f[AB][0]['papers']
for pid, extra in EXTRA.items():
    src = pid[3:]; n = len({r['id'] for fn, r in S.src(src)} | {r['id'] for r in (new_lv + new_ng) if r['source'] == src})
    print(pid, 'entry found' if pid in papers else 'MISSING', '| records after import', n)
    assert pid in papers
    papers[pid]['notes'] = '%d records. owner\'s extraction (WheatBase_Extracted_Data); citation checked against Crossref. %s' % (n, extra)
idx = open(W + 'index.html', encoding='utf-8').read(); idx2 = idx
if '"seed_nw03.json"' not in idx2: idx2 = idx2.replace('"seed_nw02.json","seed_ad64.json"', '"seed_nw02.json","seed_nw03.json","seed_ad64.json"', 1); assert '"seed_nw03.json"' in idx2
if DRY: print('dry run: nothing written'); sys.exit()
if os.path.exists(NW): sys.exit('already applied (web/seed_nw03.json exists); restore the seed files with git before running again')
open(NW, 'w', encoding='utf-8').write(json.dumps(S.f[NW][0], ensure_ascii=False, separators=(',', ':')))
print('seed files rewritten:', S.write()); open(W + 'index.html', 'w', encoding='utf-8').write(idx2); print('written')
