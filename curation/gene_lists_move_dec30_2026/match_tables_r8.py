"""30 Dec 2026, round 8: matches the atlas records of three gene lists to the rows of their source tables and writes table_match_r8.csv.
  * Colasuonno et al. 2017 (DX_WB_B22_1047), Table 2 (SNPs of the carotenoid biosynthetic/catabolic genes) and Table 4 (regression of those SNPs)
  * Jin et al. 2016 (EX_10_3389_FPLS_2016_01032), Table S5 (SNP markers retrieved from starch metabolism genes)
  * Zhou et al. 2021 (EX_10_3389_FPLS_2020_611605), Supplementary Tables 10 and 11 (high-confidence genes of QTL cluster 1DS.1 and their expression)
Needs the extracted paper texts (default /home/claude/work/txt/<source>.txt, or the folder given as the first argument).
Usage: python3 -I match_tables_r8.py [textfolder]"""
import sys, os, re, csv, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
TXT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/txt'
_sp = importlib.util.spec_from_file_location('pubslib', HERE + '/../pubs_dec23d/lib.py'); _pl = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_pl)
Seeds = _pl.Seeds
S = Seeds()
CO, JI, ZH = 'DX_WB_B22_1047', 'EX_10_3389_FPLS_2016_01032', 'EX_10_3389_FPLS_2020_611605'
def lines(src): return open(f'{TXT}/{src}.txt', encoding='utf-8').read().split('\n')
def recs(src): return [r for fn, r in S.src(src) if 'disease' in r and not r['id'].startswith('PA_')]
out = []   # one dict per atlas record

# ---- Colasuonno 2017
L = lines(CO)
i = next(k for k, l in enumerate(L) if l.startswith('--- TABLE Table 2 '))
j = next(k for k in range(i + 1, len(L)) if L[k].startswith('--- TABLE'))
t2 = [l.split('\t') for l in L[i + 3:j] if l.strip() and not l.startswith('FOOTNOTE')]
t2 = [r + [''] * (10 - len(r)) for r in t2 if len(r) > 3 and r[2].strip() not in ('', '-')]
by_name = {r[2].strip().lower(): r for r in t2}; by_id = {r[3].strip().lower(): r for r in t2 if r[3].strip()}
i = next(k for k, l in enumerate(L) if l.startswith('--- TABLE Table 4 '))
j = next(k for k in range(i + 1, len(L)) if L[k].startswith('FOOTNOTE'))
t4 = {}; gene = ''
for l in L[i + 3:j]:
    p = l.split('\t') + [''] * 11
    if p[0].strip(): gene = p[0].strip()
    if not p[1].strip(): continue
    t4[p[1].strip().lower()] = dict(gene=gene, chrom=p[2].strip(), yi=p[5].strip(), yi_r2=p[7].strip(), ypc=p[8].strip(), ypc_r2=p[10].strip())
TRAITCLS = ('Yellow index', 'Yellow pigment content')
have = {}   # IWB id -> classes of the atlas records of this paper that carry it
for r in recs(CO):
    if r['disease'] in TRAITCLS:
        for t in re.findall(r'IW[AB]\w+', (r.get('name') or '') + ' ' + (r.get('marker') or '')): have.setdefault(t.lower(), set()).add(r['disease'])
for r in recs(CO):
    if r['disease'] != 'Grain quality': continue
    n = r['name'].strip().lower()
    h = by_name.get(n) or by_id.get(n)
    assert h is not None, r['id']
    src_tab = 'Table 4' if 'Source: PDF p.10, Table 4' in (r.get('note') or '') else 'Table 2'
    d = dict(id=r['id'], source=CO, group='carotenoid', gene=h[0].strip(), enzyme=h[1].strip(), snp=h[2].strip(), snp_id=h[3].strip(), alleles=h[4].strip(), chrom=h[5].strip(),
             durum=h[6].strip(), bread=h[7].strip(), freq_whole=h[8].strip(), freq_durum=h[9].strip(), table=src_tab,
             name_is='SNP name' if n == h[2].strip().lower() else 'Illumina 90K SNP id')
    k = h[3].strip().lower()
    if k in t4:
        t = t4[k]; d['t4'] = json.dumps(t, ensure_ascii=False); d['t4_have'] = '; '.join(sorted(have.get(k, [])))
    out.append(d)

# ---- Jin 2016
L = lines(JI)
i = next(k for k, l in enumerate(L) if l.startswith('Gene\tIsoforms\tMarker\tChromosome'))
t5 = []; gene = iso = ''
for l in L[i + 1:]:
    if l.startswith('### DOCX TEXT'): break
    p = l.split('\t')
    if len(p) < 4: continue
    g, isf, mk, ch = [x.strip() for x in p[:4]]
    if g: gene = g; iso = ''
    if isf: iso = isf
    t5.append(dict(gene=gene, iso=iso, marker=mk, chrom=ch, first=bool(g)))
by_mk = {t['marker'].lower(): t for t in t5 if t['marker']}; by_gene = {t['gene'].lower(): t for t in t5 if t['first']}
for r in recs(JI):
    if r['disease'] != 'Grain quality': continue
    n = r['name'].strip().lower()
    if n in by_mk: t = by_mk[n]; name_is = 'marker'
    else: t = by_gene[n]; name_is = 'gene'
    assert t['marker'].lower() in (r['marker'] or '').lower() or name_is == 'marker', r['id']
    out.append(dict(id=r['id'], source=JI, group='starch', gene=t['gene'], isoform=t['iso'], snp=t['marker'], chrom=t['chrom'], name_is='gene name (first marker of the gene row)' if name_is == 'gene' else 'marker', table='Table S5'))

# ---- Zhou 2021
L = lines(ZH)
i = next(k for k, l in enumerate(L) if l.startswith('Table S10. The expression values'))
s10 = {}
for l in L[i + 2:]:
    if l.startswith('--- SHEET'): break
    p = l.split('\t')
    if len(p) >= 6 and p[0].startswith('TraesCS'): s10[p[0].strip()] = [x.strip() for x in p[1:6]]
i = next(k for k, l in enumerate(L) if l.startswith('Table S11. Functional annotation'))
s11 = {}
for l in L[i + 2:]:
    if l.startswith('--- SHEET'): break
    p = l.split('\t')
    if len(p) >= 3 and p[1].startswith('TraesCS'): s11[p[1].strip()] = p[2].strip()
print('Table S10 genes:', len(s10), '| Table S11 genes:', len(s11))
for r in recs(ZH):
    n = r['name'].strip()
    if n in s10:
        assert r['disease'] in ('Grain quality', 'GlutoPeak peak maximum time (PMT)'), r['id']
        out.append(dict(id=r['id'], source=ZH, group='1ds', gene=n, expr=json.dumps(s10[n]), annot=s11.get(n, ''), table='Supplementary Table 10', was=r['disease']))
for k in ('id',): pass
cols = ['id', 'source', 'group', 'table', 'gene', 'enzyme', 'isoform', 'snp', 'snp_id', 'alleles', 'chrom', 'durum', 'bread', 'freq_whole', 'freq_durum', 'name_is', 't4', 't4_have', 'expr', 'annot', 'was']
with open(HERE + '/table_match_r8.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(out)
import collections
print(collections.Counter(o['group'] for o in out), '| with Table 4 results:', sum(1 for o in out if o.get('t4')), '| of Zhou rows with a Table S11 annotation:', sum(1 for o in out if o.get('annot')))
