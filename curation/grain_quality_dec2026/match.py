"""Match atlas records of the 128 grain-quality sources to rows of WheatBase_Traits_References.xlsx (sheet Loci; one row per locus).
Key: source + locus name / peak marker / marker ID (normalised), then chromosome, then page and table from the record note."""
import re, collections, gzip, csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
def nk(s): return re.sub(r'[\s_\-–−.]+', '', str(s or '')).lower()
def chrk(s):
    m = re.match(r'^\s*(\d[ABD]|U|Un)', str(s or ''), re.I); return m.group(1).upper() if m else ''
def pt(note):
    m = re.search(r'Source: (PDF p\.[^.]*?, (?:Table|Fig\.?|Figure|Supplementary)[^.]*?)\.(?:\s|$)', note or '') or re.search(r'Source: (PDF p\.\d+[^.]*)\.', note or '')
    return re.sub(r'\s+', ' ', m.group(1)).strip().lower() if m else ''
def load_rows():
    rows = list(csv.DictReader(gzip.open(HERE + '/loci_traits.csv.gz', 'rt', encoding='utf-8')))
    for i, r in enumerate(rows): r['_i'] = i; r['_pt'] = re.sub(r'\s+', ' ', r['Provenance Page Table']).strip().lower()
    return rows
def index(rows):
    ix = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        for f, tag in (('Locus Name', 'n'), ('Peak Marker', 'm'), ('Marker ID', 'i')):
            k = nk(r[f])
            if k: ix[r['Source ID']][k].append((tag, r))
    return ix
def match(rec, ix):
    """-> (status, [rows]); status: none | unique | tied (several rows, identical traits) | ambiguous"""
    cands = {}
    for key in (nk(rec['name']), nk(rec.get('marker'))):
        if not key: continue
        for tag, r in ix[rec['source']].get(key, []):
            cands[r['_i']] = r
    if not cands: return 'none', []
    c = list(cands.values())
    rc = chrk(rec['chr'])
    if rc:
        c2 = [r for r in c if chrk(r['Pub Chr']) == rc]
        if c2: c = c2
        else: return 'none', []        # name matches but only on another chromosome: not the same locus
    p = pt(rec['note'])
    if p and len(c) > 1:
        c2 = [r for r in c if r['_pt'] == p] or [r for r in c if r['_pt'].startswith(p) or p.startswith(r['_pt'])]
        if c2: c = c2
    if len(c) > 1:
        c2 = [r for r in c if nk(r['Locus Name']) == nk(rec['name'])]
        if c2: c = c2
    if len(c) == 1: return 'unique', c
    if len({(r['Trait name'], r['Assignment basis']) for r in c}) == 1: return 'tied', c
    return 'ambiguous', c
