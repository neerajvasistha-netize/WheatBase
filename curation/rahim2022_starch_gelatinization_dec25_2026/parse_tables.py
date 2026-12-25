"""Read Tables 3 to 6 of Rahim, Kumar and Roy (2022), Plant Science 325:111452, doi 10.1016/j.plantsci.2022.111452 (source DX_WB_B15_0724)
from the text layer of the PDF supplied by the owner (25 Dec 2026) and write two CSV files next to this script:
  table3_4_snp_trait_rows.csv   one row per printed row of Tables 3 and 4 (SNP, chromosome, position in bp, p, R2, FDR p, trait, year)
  table5_6_gene_rows.csv        one row per SNP row of Tables 5 and 6 (SNP, first gene, second gene, traits)
Run:  pdftotext -layout paper.pdf paper.txt ; python3 -I parse_tables.py paper.txt
pdftotext 24.02.0 (poppler), Python 3.13. The PDF itself is not committed."""
import re, csv, sys, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
L = open(sys.argv[1], encoding='utf-8').read().split('\n')
CODE = {'sgto': 'SGTo', 'sgtp': 'SGTp', 'sgtc': 'SGTc', 'sgtr': 'SGTr', 'sgte': 'SGTe', 'alcgto': 'ALcGTo', 'alcgtp': 'ALcGTp', 'alcgtc': 'ALcGTc',
        'alcgtr': 'ALcGTr', 'alcgte': 'ALcGTe', 'algtc': 'ALcGTc', 'algto': 'ALcGTo'}      # the paper prints SGtp, ALCGTo, ALGTc and so on; read as the codes defined in its Methods 5.3
def code(t): return CODE[re.sub(r'[^A-Za-z]', '', t).lower()]
# ---------------------------------------------------------------- Tables 3 and 4
snp = re.compile(r'^\s*(S[1-7][ABD]_\d+)\s+([1-7]\s?[ABD])\s+([\d,]+)\s+([\d.]+)\s+(\d+)\s+([\d.]+)\s+(\S+)\s*$')
tab = yr = None; out = []
for i, l in enumerate(L):
    for t in (3, 4, 5, 6):
        if re.match(r'\s*Table %d\s*$' % t, l): tab = t
    m = re.search(r'Year:\s*(\d{4}-\d{4})', l)
    if m: yr = m.group(1)
    m = snp.match(l)
    if m and tab in (3, 4):
        s, ch, pos, p, r2, fdr, tr = m.groups(); ch = ch.replace(' ', ''); pos = int(pos.replace(',', ''))
        nm = re.match(r'S([1-7][ABD])_(\d+)$', s); assert nm.group(1) == ch and int(nm.group(2)) == pos, (s, ch, pos)
        out.append({'table': tab, 'year': yr, 'snp': s, 'chr': ch, 'pos_bp': pos, 'p': p, 'r2_pct': int(r2), 'fdr_p': fdr, 'trait_as_printed': tr, 'trait_code': code(tr), 'pdf_text_line': i + 1})
with open(HERE + '/table3_4_snp_trait_rows.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print('Tables 3 and 4 rows', len(out), collections.Counter((r['table'], r['year']) for r in out))
# ---------------------------------------------------------------- Tables 5 and 6
start = [i for i, l in enumerate(L) if re.match(r'\s*Table 5\s*$', l)][0]
end = [i for i, l in enumerate(L) if re.search(r'^\s*Fig\. 12\.', l)][0]
rows = []; tab = yr = None
for i in range(start, end):
    l = L[i]
    for t in (5, 6):
        if re.match(r'\s*Table %d\s*$' % t, l): tab = t
    m = re.search(r'Year:\s*(\d{4}-\d{4})', l)
    if m: yr = m.group(1)
    m = re.match(r'^\s*(S[1-7][ABD]_\d+)\s+([1-7]\s?[ABD])\s+([\d,]+)\s+(\S+)\s', l)
    if m:
        toks = re.findall(r'(TraesCS[1-7][ABD]0\dG\d+|ENSRNA\d+|#N/A)', l)
        rows.append({'table': tab, 'year': yr, 'snp': m.group(1), 'chr': m.group(2).replace(' ', ''), 'pos_bp': int(m.group(3).replace(',', '')),
                     'gene_1': toks[0], 'gene_2': toks[1] if len(toks) > 1 else '', 'line': i + 1})
TR = re.compile(r'\b((?:SGT|SGt|ALcGT|ALCGT|ALGT|AlcGT)[A-Za-z])\b')
bounds = [r['line'] - 1 for r in rows] + [end]
for k, r in enumerate(rows):
    r['traits'] = ' '.join(dict.fromkeys(code(t) for t in TR.findall('\n'.join(L[bounds[k]:bounds[k + 1]])))); assert r['traits'], r
with open(HERE + '/table5_6_gene_rows.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print('Tables 5 and 6 rows', len(rows), collections.Counter(r['table'] for r in rows))
