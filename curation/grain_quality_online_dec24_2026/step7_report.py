"""Writes unresolved_by_source.csv and suspect_records.csv for the Grain quality records that still have no specific trait.
Input: a dump of st.reports (list of part*.json) and sources.json from the dump folder. Usage: python3 -I step7_report.py <dump dir>"""
import sys, json, glob, csv, re, collections, os
D = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__))
rows = []
for f in sorted(glob.glob(D + '/part*.json')): rows += json.load(open(f))
srcs = json.load(open(D + '/sources.json')); papers = json.load(open(D + '/papers.json')) if os.path.exists(D + '/papers.json') else {}
left = [r for r in rows if r.get('disease') == 'Grain quality' and not str(r['id']).startswith('PA_')]
JUNK = re.compile(r'^(to|respectively|somes|on|Probe|total|Previously,|precisely|Region|involving|physical|QTLs|quality|tolerance|mosome|type|A|b|Marker|QTL\),|A,|\d{1,3}(,\d{3})+|\d+\.\d+)$')
MISMATCH = ('EX_10_1016_S1002_0160_21', 'EX_10_1371_JOURNAL', 'EX_10_6084_M9_FIGSHARE')
by = collections.defaultdict(list)
for r in left: by[r.get('source')].append(r)
with open(H + '/unresolved_by_source.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Source id', 'Citation', 'Records left', 'Example locus names', 'Why unresolved'])
    for s, rs in sorted(by.items(), key=lambda x: -len(x[1])):
        cit = (srcs.get(s) or {}).get('citation') or (srcs.get(s) or {}).get('title') or ''
        junk = sum(1 for r in rs if JUNK.match(str(r.get('name') or '').strip()))
        if any(s.startswith(m) for m in MISMATCH): why = 'the source file and the paper do not match (trait codes or marker set differ); not resolved without the right file'
        elif junk >= max(1, len(rs) // 2): why = 'extraction artefact: locus names are fragments of text or counts, not loci (see suspect_records.csv)'
        else: why = 'the paper states the trait only in a supplementary or closed-access table that was not available, or the table does not tie each locus to one trait'
        w.writerow([s, cit[:160], len(rs), '; '.join(sorted({str(r.get('name'))[:24] for r in rs})[:4]), why])
n = 0
with open(H + '/suspect_records.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Record id', 'Source id', 'Locus name as stored', 'Chromosome'])
    for r in left:
        if JUNK.match(str(r.get('name') or '').strip()): w.writerow([r['id'], r.get('source'), r.get('name'), r.get('chr')]); n += 1
print('Grain quality records left', len(left), 'sources', len(by), 'suspect', n)
