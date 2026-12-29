"""Table 3 of Hu et al. (2021) Agronomy 11:227 (doi 10.3390/agronomy11020227), read from the text layer of the owner-supplied PDF.
Usage: python3 -I extract_table3.py <paper text file> > hu2021_table3.tsv   (the paper text is the pdf text of source EX_10_3390_AGRONOMY11020227)
Each table row is one QTL detection in one trial; a blank QTL cell means "same QTL as the row above" (merged cell), so continuation rows inherit the name.
The text layer holds the table twice (two page layouts); identical rows are kept once. Physical regions are in Mbp on IWGSC RefSeq v1.0 (footnote d of the table)."""
import re, sys
t = open(sys.argv[1], errors='replace').read().replace('\r', '')
pat = re.compile(r'^\s*(qCIE-[LabL]-\w+-\d+)?\s*(\d[ABD])\s+(\d[ABD]_\w+)\s+(\d[ABD]_\w+)\s+(.*)$')
rows = []; seen = set(); cur = None
for l in t.split('\n'):
    m = pat.match(l)
    if not m: continue
    k = (m[1], m[2], m[3], m[4], re.sub(r'\s+', ' ', m[5]))
    if k in seen: continue
    seen.add(k)
    if m[1]: cur = m[1]
    q = cur; rest = k[4].split()
    assert len(rest) == 7, rest
    pop_cm, cons_cm, phys, trial, lod, pve, add = rest
    a, b = [float(x) for x in re.split('[–-]', phys)]
    assert q.split('-')[2] == m[2], (q, m[2])          # QTL name carries its chromosome
    assert trial.split('_')[0] in ('Sp7A', 'G7A')
    print('\t'.join([q.split('-')[1], q, m[2], m[3], m[4], pop_cm, cons_cm, str(min(a, b)), str(max(a, b)), trial, lod, pve, add]))
