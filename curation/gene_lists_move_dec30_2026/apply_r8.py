"""30 Dec 2026, round 8: three gene lists that round 6 left in 'Grain quality' are not trait loci. They are moved to one class each:
  * Colasuonno et al. 2017, Table 2 (68 records): SNPs located in carotenoid biosynthetic and catabolic genes -> 'Carotenoid pathway gene' (section Pigmentation)
  * Jin et al. 2016, Supplementary Table S5 (67 records): SNP markers retrieved from starch metabolism genes -> 'Starch metabolism gene' (section Quality)
  * Zhou et al. 2021, Supplementary Table 10 (51 records): high-confidence genes of the GlutoPeak QTL cluster 1DS.1 -> 'Gene in GlutoPeak QTL cluster 1DS.1' (section Quality)
The record keeps its id, class of record (cls) and position; its note says what the row really is and what the table fields mean.
Needs table_match_r8.csv (match_tables_r8.py). Usage: python3 -I apply_r8.py [--apply]"""
import sys, os, re, csv, json, collections, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location('pubslib', HERE + '/../pubs_dec23d/lib.py'); _pl = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_pl)
Seeds, add_classes, WEB = _pl.Seeds, _pl.add_classes, _pl.WEB
APPLY = '--apply' in sys.argv
CO, JI, ZH = 'DX_WB_B22_1047', 'EX_10_3389_FPLS_2016_01032', 'EX_10_3389_FPLS_2020_611605'
CLS = {CO: 'Carotenoid pathway gene', JI: 'Starch metabolism gene', ZH: 'Gene in GlutoPeak QTL cluster 1DS.1'}
SEC = {CO: 'Pigmentation', JI: 'Quality', ZH: 'Quality'}
MARK = 'moved out of Grain quality: gene list, not a trait locus (30 Dec 2026)'
M = {r['id']: r for r in csv.DictReader(open(HERE + '/table_match_r8.csv', encoding='utf-8'))}
S = Seeds(); rep = collections.Counter(); dec = []
byiwb = collections.defaultdict(list)
for r in M.values():
    if r['source'] == CO: byiwb[r['snp_id']].append(r['id'])

def pos(v): return 'no position given (-)' if v in ('-', '') else f'{v} cM'
def t4txt(t):
    def one(p, r2):
        return 'not significant (ns)' if p == 'ns' else f'-log10(P) {p}' + (f', R2 {r2} %' if r2 else '')
    return f'yellow index {one(t["yi"], t["yi_r2"])}; yellow pigment content {one(t["ypc"], t["ypc_r2"])}'
def note_co(m):
    t = (f' Corrected 30 Dec 2026 from the source paper (Colasuonno et al. 2017, {m["table"]}): this row is a SNP located in the sequence of the carotenoid pathway gene {m["gene"]} (enzyme: {m["enzyme"]}), '
         'not a marker-trait association for grain quality. ')
    if m['table'] == 'Table 2':
        t += ('Table 2 lists the 75 SNPs found in the sequences of 19 carotenoid biosynthetic and catabolic genes, with their position on the durum and bread wheat maps and their allele frequency in the 233-genotype tetraploid collection. '
              f'Here the locus name is the {m["name_is"]}. SNP name: {m["snp"]}; Illumina 90K id: {m["snp_id"]}; alleles: {m["alleles"]}; chromosome arm: {m["chrom"]}; '
              f'durum map: {pos(m["durum"])}; bread wheat map: {pos(m["bread"])}; allele frequency in the whole collection: {m["freq_whole"]}; in the durum sub-population: {m["freq_durum"]}.')
    else:
        sib = [i for i in byiwb[m['snp_id']] if i != m['id']]
        t += ('Table 4 lists the carotenoid-gene SNPs that were regressed against yellow index and yellow pigment content; this SNP was not significant for either trait (ns), so the row is not a trait locus. '
              f'The same SNP ({m["snp"]}, {m["snp_id"]}, gene {m["gene"]}, chromosome arm {m["chrom"]}) is also listed in Table 2' + (f' (record {sib[0]}).' if sib else '.'))
        return t + ' Earlier class: Grain quality.'
    if m['t4']:
        t4 = json.loads(m['t4'])
        t += f' Table 4 tested this SNP against the two pigment traits: {t4txt(t4)}.'
        if m['t4_have']: t += f' The significant associations are recorded in the atlas under {m["t4_have"]}.'
    return t + ' Earlier class: Grain quality.'
def note_ji(m):
    t = (f' Corrected 30 Dec 2026 from the source paper (Jin et al. 2016, Supplementary Table S5): this row is a SNP marker that corresponds to the gene {m["gene"]}' + (f' (isoform {m["isoform"]})' if m['isoform'] else '') +
         ', not a marker-trait association for grain and flour quality. Table S5 (columns Gene, Isoforms, Marker, Chromosome) lists SNP markers retrieved from functional genes associated with starch pasting properties: '
         'the authors used gene sequences summarised by Singh et al. (2015) as queries against the T3 marker database and then checked their genetic map for the same markers. ')
    t += f'The Chromosome column gives the chromosome arms of the gene ({m["chrom"]}); the chromosome shown in the atlas is that of the marker.'
    if m['name_is'].startswith('gene'): t += f' The locus name is the gene name (the extraction used the first row of the gene as the locus name); the marker is {m["snp"]}.'
    k = m['snp'].lower()
    if k == 'kukri_rep_c101946_496': t += ' In the text, this marker (isoamylase 2) mapped on 1AL at 2.45 cM from the LOD contour peak marker of QSB.caas.1AL.'
    if k == 'wsnp_ex_rep_c66900_65313836': t += ' In the text, this marker (isoamylase 3) mapped on 5AL at 9.50 cM from the LOD contour peak marker of QFV.caas.5AL.'
    return t + ' Earlier class: Grain quality.'
def note_zh(m):
    e = json.loads(m['expr'])
    t = (f' Corrected 30 Dec 2026 from the source paper (Zhou et al. 2021, Supplementary Table 10): this row is a high-confidence gene of the QTL cluster 1DS.1 (flanked by Whaas14778 and Whaas14846), not a locus for one GlutoPeak parameter. '
         'The paper reports 110 high-confidence genes in the cluster; Supplementary Table 10 lists expression values of 51 of them in roots, stem, leaf, spike and grain '
         f'(this gene: roots {float(e[0]):.2f}, stem {float(e[1]):.2f}, leaf {float(e[2]):.2f}, spike {float(e[3]):.2f}, grain {float(e[4]):.2f}; the unit is not stated in the table). '
         'The cluster carries QTL for six GlutoPeak parameters (PMT, AM, A1, A2, A3, A4; Table 2 of the paper), so the genes are not specific to one parameter.')
    if m['annot']: t += f' Supplementary Table 11 lists it among the seven genes highly expressed in grain (annotation: {m["annot"].lower()}).'
    if m['gene'] in ('TraesCS1D02G009900', 'TraesCS1D02G015100'): t += ' The paper designated this gene as a candidate gene for the cluster (one of two low-molecular-weight glutenin subunit genes highly expressed in grain).'
    if m['gene'] == 'TraesCS1D02G009900':
        t += ' A premature termination codon in this gene was detected between the parents Luozhen No. 1 and Zhengyumai 9987.'
    if m['was'].startswith('GlutoPeak peak maximum time'):
        t += ' The trait peak maximum time assigned to this record on 24 Dec 2026 (table row code PMT) is withdrawn: the paper does not tie the gene to one GlutoPeak parameter.'
    return t + ' Earlier class: Grain quality' + (' (then GlutoPeak peak maximum time (PMT), 24 Dec 2026).' if m['was'] != 'Grain quality' else '.')
NOTE = {CO: note_co, JI: note_ji, ZH: note_zh}
TABLE = {CO: lambda m: m['table'], JI: lambda m: 'Supplementary Table S5', ZH: lambda m: 'Supplementary Table 10'}
UMB_EV = {CO: '', JI: 'trait as reported: Grain & flour quality', ZH: 'trait as reported: Grain & flour quality'}

# The page decides how a position was obtained by searching a record's note and curation text (physBasis in index.html): these words make it 'interpolated'
# and drop the record from Meta-GWAS. The correction notes must never contain them (found in the first round 8 run, where 'consensus maps' did).
BASIS = re.compile(r'interpolated on|interpolated positions|IntegratedMQTLmap|consensus genetic map|consensus maps', re.I)
for _m in M.values():
    _n = NOTE[_m['source']](_m) + ' ' + MARK
    assert not BASIS.search(_n), (_m['id'], BASIS.search(_n).group(0))
plan = []
for src in (CO, JI, ZH):
    for fn, r in S.src(src):
        if 'disease' not in r or r['id'].startswith('PA_'): continue
        rid = r['id']
        if rid not in M: rep['not in the table match (left as it is) ' + src[-8:] + ' ' + r['disease']] += 1; continue
        if MARK in (r.get('curation') or ''): rep['already moved (skipped)'] += 1; continue
        ok = r['disease'] == 'Grain quality' or (src == ZH and M[rid]['was'] == r['disease'] and r['disease'].startswith('GlutoPeak peak maximum time'))
        if not ok: rep['not in Grain quality (skipped): ' + r['disease']] += 1; continue
        plan.append((src, fn, r))
for src, fn, r in plan: rep['to move: ' + CLS[src]] += 1
ids = {r['id'] for _, _, r in plan}
print('\n'.join(f'{k}: {v}' for k, v in sorted(rep.items())), '\nrecords (ids):', len(ids), '| record copies:', len(plan))
# consistency of atlas chromosome with Table S5 / Table 2 chromosome arms
bad = []
for src, fn, r in plan:
    m = M[r['id']]
    if src in (CO, JI) and r.get('chr'):
        arms = [a.strip() for a in m['chrom'].split(',') if a.strip()]
        if arms and not any(a[:2] == r['chr'][:2] or a[:1] == r['chr'][:1] and r['chr'][1:2] == a[1:2] for a in arms): bad.append((r['id'], r['chr'], m['chrom']))
print('atlas chromosome not among the table chromosome arms:', bad[:12], len(bad))
print('paper entries:', {s: [(fn.split('/')[-1], r.get('disease')) for fn, r in S.idx.get('PA_' + s, [])] for s in CLS})
if '--show' in sys.argv:
    seen = set()
    for src, fn, r in plan:
        m = M[r['id']]; k = (src, m.get('t4_have'), bool(m.get('annot')), m.get('name_is'), m.get('table'), m.get('was'))
        if k in seen: continue
        seen.add(k); print('\n###', r['id'], r.get('name'), '|', CLS[src]); print(NOTE[src](m).strip())
if not APPLY: sys.exit('dry run: nothing written')

for src, fn, r in plan:
    m = M[r['id']]; cl = CLS[src]; was = r['disease']
    r['_disease_was'] = r.get('_disease_was') or 'Grain quality'
    r['disease'] = cl; r['trait'] = cl; r['trait_kind'] = 'named'
    ev = f'read from the source paper: {cl} ({TABLE[src](m)})'
    if src == ZH and was != 'Grain quality': ev = f'{UMB_EV[src]}; {ev}; the earlier assignment to peak maximum time (table row code PMT, 24 Dec 2026) is withdrawn'
    else: ev = (UMB_EV[src] + '; ' if UMB_EV[src] else '') + ev
    r['evidence'] = ev
    r['note'] = (r.get('note') or '').rstrip() + NOTE[src](m)
    r['curation'] = (r.get('curation') or '') + f' | {MARK}'
    dec.append((r['id'], src, r.get('name'), was, cl, SEC[src]))
ix = open(WEB + 'index.html', encoding='utf-8').read()
ix, added = add_classes(ix, {CLS[s]: SEC[s] for s in (CO, JI, ZH)})
open(WEB + 'index.html', 'w', encoding='utf-8').write(ix); print('classes added to DIS:', added)
print('seed files written:', S.write())
with open(HERE + '/decisions_r8.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Locus name as listed', 'Class before', 'Class now', 'Section']); w.writerows(dec)
