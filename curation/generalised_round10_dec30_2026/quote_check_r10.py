"""Round 10: checks that the trait named in each decision of r10_curated.D is printed in the text of the source paper
(the full name, in any hyphen/space/case form, or its abbreviation as a separate word; meta-QTL trait names are taken before the comma).
Text files: pdftotext -layout output of the downloaded PDFs (container caches listed in DIRS), matched by DOI or source id; EXTRA names files for sources whose id does not carry the DOI.
Usage: python3 -I quote_check_r10.py  -> quote_check_r10.csv"""
import re, os, sys, csv, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import r10_curated
DIRS = ['/home/claude/work/r10/t/', '/mnt/user-data/uploads/Downloads/.wb_tmp/r3_txt/', '/mnt/user-data/uploads/Downloads/WheatBase_Papers_download/_text_r5/txt/',
        '/mnt/user-data/uploads/Downloads/WheatBase_Papers_unresolved/_text/', '/home/claude/work/txt/']
EXTRA = {'EX_0548_GENETIC_MAPPING_OF_THE_GENE_AFFECTING_POLYP': ['EX_0548.txt'], 'EX_0969_DETECTION_OF_LOCI_CONTROLLING_SEED_DORMANCY': ['EX_0969.txt'],
         'EX_0975_QTL_ANALYSIS_OF_BREAD_MAKING_QUALITY_IN_WHE': ['EX_0975.txt'], 'EX_10_4141_CJPS0820_TXT': ['cjps0820.txt'],
         'EX_10_1007_S11032_012_9817_5': ['bogard2012.txt'], 'EX_10_1371_JOURNAL': ['tadesse.txt'], 'EX_10_1016_S1002_0160_21': ['jia.txt']}
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
def flat(p):
    t = open(p, encoding='utf-8', errors='replace').read()
    for c in '\u2010\u2011\u2012\u2013\u2014\u2212\u00ad': t = t.replace(c, '-')
    return re.sub(r'\s+', ' ', t)
def texts(src):
    key = norm(src); out = []
    for d in DIRS:
        for f in glob.glob(d + '*.txt'):
            b = norm(os.path.basename(f)[:-4])
            if b == key or b == norm(re.sub(r'^EX_', '', src)) or os.path.basename(f) in EXTRA.get(src, []) or (key.startswith('ex10') and b.endswith(key[2:]) and len(b) > 12): out.append(f)
    return sorted(set(out))
def patterns(label):
    lab = label.split(', meta-QTL')[0]
    m = re.match(r'(.*?)\s*\(([^)]+)\)(.*)$', lab); name, abbr = (m.group(1), m.group(2)) if m else (lab, '')
    if m and m.group(3).strip() and not m.group(3).lstrip().startswith(','): name = name + ' ' + m.group(3).strip()  # words after the bracket belong to the name
    words = [re.escape(w) for w in re.split(r'[\s\-/]+', name.strip()) if w]
    pats = [('name', re.compile(r'[\s\-/]*'.join(w for w in words) if False else r'[\s\-/]+'.join(words), re.I))]
    if abbr: pats.append(('abbreviation', re.compile(r'(?<![A-Za-z0-9])' + re.escape(abbr) + r'(?![A-Za-z0-9])')))
    return pats
rows = []; seen = set(); cache = {}
for rid, src, cls, label, how, *_ in r10_curated.D:
    if (src, label) in seen: continue
    seen.add((src, label))
    fs = texts(src)
    if not fs: rows.append((src, label, 'NO TEXT FILE', '')); continue
    allt = ' '.join(cache.setdefault(f, flat(f)) for f in fs)
    res = []; ok = False
    for kind, p in patterns(label):
        hit = bool(p.search(allt)); res.append(f'{kind}:{"yes" if hit else "no"}'); ok = ok or hit
    rows.append((src, label, 'FOUND' if ok else 'NOT FOUND', ' '.join(res) + ' | ' + ', '.join(os.path.basename(f) for f in fs)))
with open(HERE + '/quote_check_r10.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Source', 'Trait named in the decision', 'Result', 'Detail']); w.writerows(rows)
n = len(rows); print(f'{sum(r[2] == "FOUND" for r in rows)} of {n} found')
for r in rows:
    if r[2] != 'FOUND': print(r[2], r[0][:44], '|', r[1], '|', r[3][:100])
