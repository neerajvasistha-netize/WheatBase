"""Rahim, Kumar and Roy (2022) Plant Science 325:111452, doi 10.1016/j.plantsci.2022.111452 (atlas source DX_WB_B15_0724).
PDF supplied by the owner on 25 Dec 2026. Run from the repository root:
    python3 -I curation/rahim2022_starch_gelatinization_dec25_2026/add_rahim2022.py [--dry]
Inputs: table3_4_snp_trait_rows.csv and table5_6_gene_rows.csv (made by parse_tables.py from the PDF text).

1. 144 SNP-trait associations of Tables 3 (starch gelatinization, 31 rows) and 4 (amylose-lipid complex gelatinization, 113 rows) become new MTA records
   (web/seed_nw02.json), one per printed row. Position: the SNP name and the table give the base-pair position on the reference of Ensembl Plants release 47
   (IWGSC RefSeq v1.0), grade A; RefSeq v2.1 and the 13 cultivars by the lift-over of curation/pangenome_anchors_dec2026/relift.py.
2. The candidate-gene records of the same source (Tables 5 and 6, class TG): the 16 that were still in 'Grain quality' get the trait of the SNP row that names the gene
   (one record per trait); 12 first-column genes that the atlas lacked are added; genes already specified get the traits the paper adds. A trait is taken only when the
   trait column of Table 5/6 agrees with Tables 3/4 for the same SNP and year. TraesCS7B02G170900 stays in 'Grain quality' (the paper's Tables 4 and 6 disagree).
3. Two trait classes are added (Starch gelatinization onset temperature, Starch gelatinization temperature range).
"""
import json, re, os, sys, csv, copy, collections, gzip
DRY = '--dry' in sys.argv
ROOT = os.getcwd(); W = ROOT + '/web/'; HERE = ROOT + '/curation/rahim2022_starch_gelatinization_dec25_2026/'
sys.path.insert(0, ROOT + '/curation/pubs_dec23d'); import lib as PL
S = PL.Seeds(); R = PL.relift()
SRC = 'DX_WB_B15_0724'; CIT = 'Rahim et al. (2022)'; MARK = 'trait specified from the source paper (25 Dec 2026)'
CLS = {   # code: (class, wording of the paper, Methods 5.3)
 'SGTo': ('Starch gelatinization onset temperature', 'Starch gelatinization onset temperature'),
 'SGTp': ('Starch gelatinization peak temperature', 'Starch gelatinization peak temperature'),
 'SGTc': ('Starch gelatinization conclusion temperature', 'Starch gelatinization conclusive temperature'),
 'SGTe': ('Starch gelatinization enthalpy', 'Starch gelatinization enthalpy'),
 'SGTr': ('Starch gelatinization temperature range', 'Starch gelatinization range temperature (conclusive minus onset)'),
 'ALcGTo': ('Amylose–lipid complex gelatinization onset temperature', 'Amylose-lipid complex gelatinization onset temperature'),
 'ALcGTp': ('Amylose–lipid complex gelatinization peak temperature', 'Amylose-lipid complex gelatinization peak temperature'),
 'ALcGTc': ('Amylose–lipid complex gelatinization conclusion temperature', 'Amylose-lipid complex gelatinization conclusive temperature'),
 'ALcGTe': ('Amylose–lipid complex gelatinization enthalpy', 'Amylose-lipid complex gelatinization enthalpy'),
 'ALcGTr': ('Amylose–lipid complex gelatinization temperature range', 'Amylose-lipid complex gelatinization range temperature (conclusive minus onset)'),
}
NEWCLS = {'Starch gelatinization onset temperature': 'Quality', 'Starch gelatinization temperature range': 'Quality'}
CLS2CODE = {v[0]: k for k, v in CLS.items()}
LEN = json.load(open(ROOT + '/curation/position_range_fix_dec24_2026/chr_lengths.json'))
snp_rows = list(csv.DictReader(open(HERE + 'table3_4_snp_trait_rows.csv', encoding='utf-8')))
gene_rows = list(csv.DictReader(open(HERE + 'table5_6_gene_rows.csv', encoding='utf-8')))
assert len(snp_rows) == 144 and len(gene_rows) == 97
SITE_Q = 'The genotypes were multiplied at National Agri-Food Biotechnology (NABI) farm following standard agriculture practices.'
def locx(year):
    return {'n': 1, 'exact': True, 'aff': 'India', 'batch': 'loc-2026-12-25b', 'sites': [{
        'country': 'India', 'iso2': 'IN', 'locality': 'Mohali', 'admin': 'Punjab', 'years': year.replace('-', '–'), 'trial': 'field', 'conf': 'stated',
        'quote': SITE_Q, 'where': 'PDF p. 22', 'inst': 'National Agri-Food Biotechnology Institute (NABI)',
        'coord_note': 'The paper names the NABI farm; Mohali (SAS Nagar), Punjab is the institute address printed on page 1. The grain of the two seasons was analysed by DSC.'}]}
def pstat(p):
    v = float(p)
    return 'P < 1e-05 (printed 0.00000)' if v == 0 else 'P %g' % v

# ------------------------------------------------------------------ 1. SNP records
new_snp = []
for i, x in enumerate(snp_rows, 1):
    cl, word = CLS[x['trait_code']]; ch = x['chr']; bp = int(x['pos_bp']); mb = round(bp / 1e6, 6)
    assert bp / 1e6 <= LEN['refseq_v1.0'][ch] / 1e6 + 0.0005, x
    tb = 'Table %s' % x['table']; fam = 'starch gelatinization' if x['table'] == '3' else 'amylose-lipid complex (ALc) gelatinization'
    r = {'id': 'DX-RAHIM22-%03d' % i, 'name': x['snp'], 'cls': 'MTA', 'disease': cl, 'chr': ch, 'start': None, 'end': None, 'peak': None, 'ref': 'RefSeq v1.0',
         'marker': x['snp'], 'pve': str(x['r2_pct']), 'stat': pstat(x['p']), 'source': SRC, 'grade': 'A',
         'curation': '%s of the paper, read from the PDF supplied by the owner (25 Dec 2026); position as reported (bp, reference of Ensembl Plants release 47 = IWGSC RefSeq v1.0) | %s' % (tb, MARK),
         'evidence': 'trait as reported: %s (%s); %s' % (x['trait_as_printed'], word, tb),
         'note': ('SNP-trait association for %s reported by %s, %s, evaluation %s. SNP %s at %s bp on chromosome %s (IWGSC RefSeq v1.0, Ensembl Plants release 47, as reported). '
                  'General linear model with the population-structure Q matrix; P value %s (as printed), R2 %s %%, FDR-adjusted P %s. '
                  'Trait %s: %s (DSC). 186 Indian bread wheat genotypes, 3,691 ddRAD-GBS SNPs. Source: %s.') % (
                  fam, CIT, tb, x['year'], x['snp'], format(bp, ','), ch, x['p'], x['r2_pct'], x['fdr_p'], x['trait_code'], word, tb),
         'country': 'India', 'locx': locx(x['year']), 'species': 'Triticum aestivum (bread wheat)', 'trait': word, 'trait_kind': 'named'}
    PL.put_v1(r, ch, mb)
    new_snp.append(r)
print('SNP records', len(new_snp), collections.Counter(r['disease'] for r in new_snp).most_common(3),
      '| v2.1 lifted', sum(1 for r in new_snp if (r['asm'].get('RefSeq v2.1') or {}).get('peak') is not None),
      '| cultivar flags', dict(collections.Counter(v.get('flag') for r in new_snp for k, v in r['asm'].items() if k not in ('RefSeq v1.0', 'RefSeq v2.1')).most_common(4)))

# ------------------------------------------------------------------ 2. genes
snp_tr = collections.defaultdict(set)
for x in snp_rows: snp_tr[(x['snp'], x['year'])].add(x['trait_code'])
gene_tr = collections.OrderedDict(); dropped = []
for g in gene_rows:
    gene = g['gene_1']
    if not gene.startswith('TraesCS'): continue
    for c in g['traits'].split():
        if c in snp_tr[(g['snp'], g['year'])]: gene_tr.setdefault(gene, collections.OrderedDict()).setdefault(c, []).append('%s (%s)' % (g['snp'], g['year']))
        else: dropped.append((gene, c, g['snp'], g['year'], 'Table %s trait column names %s, but Table %s lists no %s for %s in %s' % (g['table'], c, '3' if g['table'] == '5' else '4', c, g['snp'], g['year'])))
NW = W + 'seed_nw02.json'; S.f[NW] = ({'reports': [], 'sources': {}}, (False, (',', ':')))
byname = collections.defaultdict(list)
for fn, r in S.src(SRC):
    if r.get('cls') == 'TG': byname[r['name']].append((fn, r))
c_ref = json.load(gzip.open(ROOT + '/curation/liftover_tools/_ref_cache.json.gz', 'rt'))['ref']
log = []; added = []
def set_trait(r, code, k, allcodes, basis, was):
    cl, word = CLS[code]
    r['_disease_was'] = r.get('_disease_was') or was; r['disease'] = cl; r['trait'] = word; r['trait_kind'] = 'named'
    r['evidence'] = 'trait as reported: %s (%s); %s' % (code, word, basis)
    txt = ' Trait specified 25 Dec 2026 from the source paper: %s (%s), the trait column of the Table 5/6 row(s) that name this gene (%s).' % (word, code, '; '.join(gene_tr[r['name']][code]))
    if k > 1: txt += ' The paper lists this gene for %d traits (%s); one record per trait.' % (k, ', '.join(CLS[c][1] for c in allcodes))
    r['note'] = (r.get('note') or '').rstrip() + txt
    if MARK not in (r.get('curation') or ''): r['curation'] = (r.get('curation') or '') + ' | ' + MARK
def clone(base, new_id):
    n = PL.fresh(base, new_id); n.pop('_disease_was', None)
    n['note'] = re.split(r' Trait (?:corrected|specified)', n.get('note') or '')[0]     # the sibling's own trait sentence is not carried over
    n['curation'] = ' | '.join(x for x in (n.get('curation') or '').split(' | ') if not x.lower().startswith(('trait corrected', 'trait specified')))
    n['evidence'] = ''; return n
BASIS = 'trait column of the paper\'s Table 5 or 6 row for the SNP flanking the gene, checked against Tables 3 and 4'
n_set = n_split = 0
for gene, tr in gene_tr.items():
    codes = list(tr)
    if gene in byname:
        cur = byname[gene]; fn0, base = cur[0]; orig = copy.deepcopy(base); have_codes = {CLS2CODE.get(r['disease']) for _, r in cur}
        if base['disease'] == 'Grain quality':
            set_trait(base, codes[0], len(codes), codes, BASIS, 'Grain quality'); n_set += 1; use = codes[1:]; log.append((base['id'], gene, 'Grain quality -> ' + CLS[codes[0]][0]))
        else:
            use = [c for c in codes if c not in have_codes]
        for c in use:
            m = 2; nid = '%s-t%d' % (base['id'], m)
            while nid in S.idx: m += 1; nid = '%s-t%d' % (base['id'], m)
            n = clone(orig, nid); n['disease'] = ''; set_trait(n, c, len(codes), codes, BASIS, orig.get('_disease_was') or orig['disease'])
            S.add(fn0, n); n_split += 1; added.append((nid, gene, CLS[c][0])); log.append((nid, gene, 'new record for ' + CLS[c][0]))
    else:
        # gene the atlas lacked: placed at the gene model (RefSeq v1.0 from the v1.1 gene cache, lifted to v2.1 and the cultivars)
        ch, mid = c_ref[gene]; assert ch == re.match(r'TraesCS([1-7][ABD])', gene).group(1), gene
        for j, c in enumerate(codes):
            rows = [x for x in gene_rows if x['gene_1'] == gene and c in x['traits'].split()]
            snps = '; '.join(sorted({'%s (%s)' % (x['snp'], x['year']) for x in rows})); tabs = sorted({x['table'] for x in rows})
            nid = 'DX-RAHIM22-G%02d' % (len(added) + 1)
            r = {'id': nid, 'name': gene, 'cls': 'TG', 'disease': '', 'chr': ch, 'start': None, 'end': None, 'peak': None, 'ref': 'RefSeq v1.0', 'marker': gene, 'pve': '', 'stat': '',
                 'source': SRC, 'grade': 'B',
                 'curation': 'Table %s of the paper, read from the PDF supplied by the owner (25 Dec 2026); placed at the position of gene model %s (gene model position, Dec 2026)' % (' and '.join(tabs), gene),
                 'evidence': '', 'note': ('Gene (predicted candidate gene) reported by %s in Table %s as the gene at SNP %s; marker/gene position from the IWGSC RefSeq v1.0 / v1.1 annotation (%s). Source: Table %s.') % (CIT, ' and '.join(tabs), snps, gene, ' and '.join(tabs)),
                 'country': 'India', 'locx': locx(rows[0]['year']), 'species': 'Triticum aestivum (bread wheat)'}
            PL.put_v1(r, ch, round(mid, 6)); r['asm'].get('RefSeq v1.0', {})['flag'] = 'as_reported'
            set_trait(r, c, len(codes), codes, BASIS, None); r.pop('_disease_was', None)
            added.append((nid, gene, CLS[c][0])); S.add(NW, r)
            log.append((nid, gene, 'new gene record ' + CLS[c][0]))
for r in new_snp: S.add(NW, r)
unres = [(r['id'], r['name']) for fn, r in S.src(SRC) if r.get('disease') == 'Grain quality' and r.get('cls') == 'TG']
print('gene records: trait set on', n_set, '| extra records for further traits', n_split, '| new genes', len({a[1] for a in added if a[0].startswith('DX-RAHIM22-G')}), '(', sum(1 for a in added if a[0].startswith('DX-RAHIM22-G')), 'records )')
print('traits dropped because Tables 3/4 do not list them:', len(dropped)); print('still Grain quality:', unres)
with open(HERE + 'gene_record_changes.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Record id', 'Gene', 'Change']); w.writerows(log)
with open(HERE + 'traits_not_taken.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Gene', 'Trait printed in the gene table', 'SNP', 'Year', 'Why not taken']); w.writerows(dropped)
with open(HERE + 'rahim2022_snp_records.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Record id', 'SNP', 'Chr', 'Position bp (RefSeq v1.0)', 'Peak Mb v2.1', 'P', 'R2 %', 'FDR P', 'Trait code', 'Class', 'Year', 'Table', 'Cultivar assemblies placed'])
    for r, x in zip(new_snp, snp_rows):
        a = r['asm']; w.writerow([r['id'], x['snp'], x['chr'], x['pos_bp'], (a.get('RefSeq v2.1') or {}).get('peak'), x['p'], x['r2_pct'], x['fdr_p'], x['trait_code'], r['disease'], x['year'], x['table'],
                                  sum(1 for k, v in a.items() if k not in ('RefSeq v1.0', 'RefSeq v2.1') and v.get('flag') in ('ok', 'inverted'))])

# ------------------------------------------------------------------ 3. classes, seed list
idx = open(W + 'index.html', encoding='utf-8').read()
idx2, add_cls = PL.add_classes(idx, NEWCLS); print('classes added', add_cls)
if '"seed_nw02.json"' not in idx2: idx2 = idx2.replace('"seed_fix01.json","seed_nw01.json","seed_ad64.json"', '"seed_fix01.json","seed_nw01.json","seed_nw02.json","seed_ad64.json"', 1); assert '"seed_nw02.json"' in idx2
if DRY: print('dry run: nothing written'); sys.exit()
if os.path.exists(NW): sys.exit('already applied (web/seed_nw02.json exists); restore the seed files with git before running again')
open(NW, 'w', encoding='utf-8').write(json.dumps(S.f[NW][0], ensure_ascii=False, separators=(',', ':')))
S.write(); open(W + 'index.html', 'w', encoding='utf-8').write(idx2); print('written')
