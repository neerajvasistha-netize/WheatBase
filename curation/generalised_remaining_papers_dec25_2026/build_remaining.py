"""Final list of papers whose records are still in the five generalised classes (25 Dec 2026).
Usage: python3 -I build_remaining.py <dump dir of all records (part*.json)> <text dir> <refs dir> <out.xlsx>
Inputs: records dumped from the page (seed files), paper text extracted from the owner's Mac (txt/<SOURCE>.txt; Mac supplements appended as '### SUPP' blocks),
refs/info.pkl (source -> publisher, citation, DOI, link), refs/req_match.json (paper found on the Mac or not), macidx/supp_srcs_touched.json,
../generalised_resolve_dec25_2026/left_unchanged.csv (why each record could not be specified), citation_fixes.json (Crossref)."""
import sys, os, re, json, glob, csv, pickle, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
HERE = os.path.dirname(os.path.abspath(__file__))
DUMP, TXT, REFS, OUT = sys.argv[1:5]
WORK = os.path.dirname(REFS.rstrip('/'))
FIVE = ['Other agronomic traits', 'Yield components (trait not stated)', 'Grain quality', 'Spike and grain traits (trait not stated)', 'Grain number (unit not stated)']
rec = {}
for fn in sorted(glob.glob(DUMP + '/part*.json')):
    for r in json.load(open(fn)): rec[r['id']] = r
rem = [r for r in rec.values() if r['disease'] in FIVE and not r['id'].startswith('PA_')]
left = {r['Atlas id']: r['Why not specified'] for r in csv.DictReader(open(HERE + '/../generalised_resolve_dec25_2026/left_unchanged.csv', encoding='utf-8'))}
info = pickle.load(open(REFS + '/info.pkl', 'rb'))
fixes = json.load(open(HERE + '/citation_fixes.json', encoding='utf-8'))
for s, fx in fixes.items(): info[s].update({k: v for k, v in fx.items()}); info[s]['pubbasis'] = 'Crossref'
has = {}
for d in json.load(open(REFS + '/req_match.json')):
    for s in d['srcs']: has[s] = d['has']
touched = set(json.load(open(WORK + '/macidx/supp_srcs_touched.json')))
txt = {os.path.basename(f)[:-4] for f in glob.glob(TXT + '/*.txt')}

def pkey(s):
    if s.startswith('EX_10_4141_CJPS0820'): return 'file:10.4141_CJPS0820'
    I = info[s]; return ('doi:' + I['doi'].lower()) if I['doi'] and not s.startswith('EX_10_1006_JCRS') else 'src:' + s
OVERRIDE = {'SX_LIU2019SB': 'Grain number: the paper gives no unit (GN is calculated from grain yield and thousand-grain weight)'}      # its text is held under the sibling source DX_WB_B15_0705
def reason(r):
    if r['source'] in OVERRIDE: return OVERRIDE[r['source']]
    w = left.get(r['id'])
    if w is None: return 'Paper text not available here'
    l = w.lower()
    if 'gene identifier' in l: return 'Gene (candidate gene) record: trait not stated per gene'
    if 'no locus-table caption' in l: return 'No locus-table caption found in the paper text'
    if 'abbreviation, not a locus' in l: return 'Locus name is an abbreviation, not matched to a table row'
    if 'trait column' in l: return 'Trait column uses abbreviations the paper does not define'
    if 'group of traits' in l or 'several traits' in l: return 'Table caption names a group of traits; trait per row not readable'
    if 'caption names no known trait' in l: return 'Table caption names no trait the atlas knows'
    return 'Other: ' + w[:60]
SUPP = re.compile(r'(?:Supplementa(?:ry|l)|Supporting|Additional)\s+(?:Table|Data|File|Dataset|Material|Information)s?\s*(?:S|No\.?\s*)?\d+[A-Za-z]?|\bTables?\s+S\d+[A-Za-z]?|\bAdditional\s+file\s+\d+', re.I)
QCTX = re.compile(r'QTL|MTA|marker[- ]trait|QTN|GWAS|association|loci|locus', re.I)
def supp_mentions(sids, used=()):
    seen = collections.OrderedDict(); qtl = False
    for s in sids:
        if s not in txt: continue
        t = open(TXT + '/' + s + '.txt', encoding='utf-8', errors='replace').read().split('\n### SUPP')[0]
        for m in SUPP.finditer(t):
            k = re.sub(r'\s+', ' ', m.group(0)).strip().title().replace('Supplemental', 'Supplementary')
            if re.search(r'(\d+[A-Za-z]?)\s*$', k) and re.search(r'(\d+[A-Za-z]?)\s*$', k).group(1).upper() in used: continue      # the records were extracted from this one
            ctx = t[max(0, m.start() - 160):m.end() + 160]
            q = bool(QCTX.search(ctx)); seen[k] = seen.get(k, False) or q; qtl = qtl or q
    items = [k + (' (QTL/MTA)' if q else '') for k, q in seen.items()]
    return items[:10], qtl
def src_supp(rs):
    """numbers of the supplementary tables the records themselves were extracted from (the paper's supplement was already used)"""
    out = set()
    for r in rs:
        m = re.search(r'Source: [^:]*?::\s*([^.]{1,50}?)\.\s', r.get('note') or '')
        if m and re.search(r'supplement|\bS\d|tbl|sheet', m.group(1), re.I):
            for d in re.findall(r'(\d+[A-Za-z]?)', m.group(1)): out.add(d.upper())
    return out
def tables(rs):
    c = collections.Counter()
    for r in rs:
        m = re.search(r'Source: [^:]*?::\s*([^.]{1,50}?)\.\s', r.get('note') or '')
        if m: c[m.group(1).strip()] += 1
    return '; '.join('%s (%d)' % (k, v) for k, v in c.most_common(6))

P = collections.OrderedDict()
for r in rem:
    p = P.setdefault(pkey(r['source']), {'recs': [], 'srcs': collections.OrderedDict()}); p['recs'].append(r); p['srcs'][r['source']] = 1
rows = []
for pk, p in P.items():
    sids = list(p['srcs']); I = info[sids[0]]
    for s in sids:                       # use the entry with a DOI when twin sources differ
        if info[s]['doi'] and not I['doi']: I = info[s]
    n = len(p['recs']); cls = collections.Counter(r['disease'] for r in p['recs']); why = collections.Counter(reason(r) for r in p['recs'])
    any_text = any(s in txt for s in sids); supp_read = any(s in touched for s in sids)
    if any_text: mac = 'Yes, read'
    elif any(has.get(s) for s in sids): mac = 'On the Mac, but its text could not be extracted here'
    else: mac = 'Not found on the Mac'
    used = src_supp(p['recs']); items, qtl = supp_mentions(sids, used)
    nongene = sum(v for k, v in why.items() if not k.startswith('Gene'))
    if not any_text: act = '1 Download the paper (and its supplementary QTL/MTA table)'
    elif nongene == 0: act = '4 Gene records only: trait not stated per gene (no download)'
    elif qtl and not supp_read: act = '2 Download the supplementary table(s) named in the paper'
    else: act = '3 Paper read: trait per locus not stated in a readable form (no download expected to help)'
    detail = ''
    if act.startswith('3'): detail = ('Mac supplementary file(s) were read and give no trait per locus' if supp_read else ('The records were extracted from supplementary table(s) %s, which give no trait per locus' % ', '.join(sorted(used)) if used else 'The paper names no supplementary QTL/MTA table'))
    if act.startswith('2'): detail = 'Supplementary items named in the paper: ' + '; '.join(items)
    note = []
    if any(s.startswith('EX_10_4141_CJPS0820') for s in sids): note.append('Two source ids (EX_10_4141_CJPS0820 and its _TXT copy) hold nearly the same loci (33 of 34 identical): probable duplicate records. Citation not confirmed: the atlas stores only the file name (Canadian Journal of Plant Science, 2008).')
    if any(s.startswith('EX_10_1006_JCRS') for s in sids): note.append('The DOI stored in the atlas is incomplete (10.1006/jcrs.2002); the loci were extracted from a file named 10.1139_gen-2016-001.pdf. The paper has to be identified before it can be downloaded.')
    if 'SX_LIU2019SB' in sids: note.append('The atlas holds this paper under two source ids; the text is read from DX_WB_B15_0705. Grain number (GN) is calculated in the paper from grain yield and thousand-grain weight and no unit is stated, so the class stays.')
    if len(sids) > 1 and not any(s.startswith('EX_10_4141') for s in sids): note.append('Several atlas source ids for this paper: ' + ', '.join(sids))
    if pk.startswith('doi:10.5937') or pk.startswith('doi:10.1023/a:1020883414410'): note.append('Two atlas source ids hold this paper; some loci are listed twice (probable duplicates).')
    rows.append({'act': act, 'pub': I['pub'], 'imprint': I['imprint'] or '', 'short': I['short'] or '', 'cit': (I['citation'] or '').replace('\u2014', ' - '), 'year': I['year'], 'journal': I['journal'] or '', 'doi': I['doi'] or '', 'link': I['link'] or '', 'basis': I['basis'],
                 'n': n, 'cls': '; '.join('%s: %d' % (c, v) for c, v in cls.most_common()), 'why': '; '.join('%s: %d' % (c, v) for c, v in why.most_common()), 'tabs': tables(p['recs']), 'mac': mac,
                 'suppread': 'Yes' if supp_read else 'No', 'detail': detail, 'note': ' '.join(note), 'srcs': ', '.join(sids), 'any_text': any_text, 'cls_c': cls, 'why_c': why})
rows = [r for r in rows if r['pub'] != 'Personal communication / unpublished']
order = ['Springer Nature', 'Wiley', 'Elsevier', 'Frontiers', 'MDPI', 'APS (American Phytopathological Society)', 'PLOS', 'Oxford University Press', 'Canadian Science Publishing']
po = lambda p: order.index(p) if p in order else (len(order) if p != 'Publisher not identified' else len(order) + 1)
rows.sort(key=lambda r: (r['act'], po(r['pub']), r['pub'], -r['n'], r['cit']))
# --- CSV of records
with open(HERE + '/records_still_general.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Locus', 'Atlas class', 'Source id', 'Paper', 'Why the trait is still general'])
    for r in sorted(rem, key=lambda r: (r['source'], r['id'])): w.writerow([r['id'], r['name'], r['disease'], r['source'], info[r['source']]['short'], reason(r)])
# --- workbook
AR = 'Arial'; hf = Font(name=AR, bold=True, color='FFFFFF', size=10); hfill = PatternFill('solid', fgColor='2F5D50'); bf = Font(name=AR, size=10); bb = Font(name=AR, size=10, bold=True); lf = Font(name=AR, size=10, color='0563C1', underline='single')
H = ['Publisher', 'Imprint / platform', 'Short reference', 'Full citation (as stored in the atlas, or as found in Crossref)', 'Year', 'Journal', 'DOI', 'Link', 'How the link was obtained', 'Records still general', 'Classes and records', 'Why the trait is still general', 'Locus table(s) the records came from', 'On the Mac?', 'Mac supplement read?', 'What is needed', 'Notes', 'Atlas source id(s)']
W = [24, 20, 20, 70, 7, 28, 26, 24, 34, 11, 44, 56, 30, 22, 12, 56, 50, 28]
def sheet(wb, title, rs, first=False):
    ws = wb.active if first else wb.create_sheet(); ws.title = title; ws.append(H)
    for c in ws[1]: c.font = hf; c.fill = hfill; c.alignment = Alignment(vertical='center', wrap_text=True)
    ws.row_dimensions[1].height = 48
    for r in rs: ws.append([r['pub'], r['imprint'], r['short'], r['cit'], r['year'], r['journal'], r['doi'], r['link'], r['basis'], r['n'], r['cls'], r['why'], r['tabs'], r['mac'], r['suppread'], (r['act'][2:] + ('. ' + r['detail'] if r['detail'] else '')), r['note'], r['srcs']])
    for row in ws.iter_rows(min_row=2):
        for c in row: c.font = bf
    for i in range(2, ws.max_row + 1):
        c = ws.cell(i, 8); u = c.value
        if u and str(u).startswith('http'):
            c.hyperlink = u; c.value = ('doi: ' + u.split('doi.org/')[1]) if 'doi.org' in u else ('search: Google Scholar' if 'scholar.google' in u else u[:60]); c.font = lf
    for i, w in enumerate(W, 1): ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = 'D2'; ws.auto_filter.ref = ws.dimensions
    return ws
wb = Workbook()
A = {k: [r for r in rows if r['act'].startswith(k)] for k in '1234'}
sheet(wb, 'Download the paper', A['1'], first=True)
sheet(wb, 'Download supplementary', A['2'])
sheet(wb, 'Read, no download helps', A['3'])
sheet(wb, 'Gene records only', A['4'])
s = wb.create_sheet('Summary', 0)
tot = collections.Counter(r['disease'] for r in rem)
s.append(['Records and papers still general after searching the Mac (25 Dec 2026)']); s['A1'].font = Font(name=AR, bold=True, size=12)
s.append(['Records in the five generalised classes at the start: 8,066; given their real trait from the papers: 1,670 (1,515 + 155); still general: %d, in %d papers.' % (len(rem), len(rows))])
s.append([])
hdr = ['What is needed', 'Papers', 'Records still general'] + [c for c in FIVE]
s.append(hdr)
for c in s[4]: c.font = hf; c.fill = hfill; c.alignment = Alignment(wrap_text=True, vertical='center')
names = {'1': 'Download the paper (not on the Mac, or its text could not be extracted)', '2': 'Download the supplementary table(s) named in the paper', '3': 'Paper read; trait per locus not stated in a readable form (no download expected to help)', '4': 'Gene (candidate gene) records only; trait not stated per gene'}
for k in '1234':
    cc = collections.Counter()
    for r in A[k]: cc.update(r['cls_c'])
    s.append([names[k], len(A[k]), sum(r['n'] for r in A[k])] + [cc[c] for c in FIVE])
s.append(['All papers', len(rows), len(rem)] + [tot[c] for c in FIVE])
for c in s[s.max_row]: c.font = bb
s.append([]); s.append(['Papers to download, by publisher (first two sheets)'])
s.cell(s.max_row, 1).font = bb
s.append(['Publisher', 'Paper (sheet 1)', 'Supplementary (sheet 2)', 'Records those papers would settle'])
for c in s[s.max_row]: c.font = hf; c.fill = hfill; c.alignment = Alignment(wrap_text=True)
pubs = collections.OrderedDict()
for r in A['1'] + A['2']:
    d = pubs.setdefault(r['pub'], [0, 0, 0]); d[0 if r['act'].startswith('1') else 1] += 1; d[2] += r['n']
for p, d in sorted(pubs.items(), key=lambda x: (po(x[0]), -x[1][2])): s.append([p, d[0], d[1], d[2]])
s.append([]); s.append(['Why records are still general (all remaining records)']); s.cell(s.max_row, 1).font = bb
s.append(['Reason', 'Records']); 
for c in s[s.max_row]: c.font = hf; c.fill = hfill
for k, v in collections.Counter(re.sub(r'^Other: .*', 'Other', reason(r)) for r in rem).most_common(): s.append([k, v])
for row in s.iter_rows(min_row=2):
    for c in row:
        if c.font == Font() or (c.font.name != AR): c.font = bf
s.column_dimensions['A'].width = 78
for col in 'BCDEFGH': s.column_dimensions[col].width = 18
s.row_dimensions[4].height = 48
wb.save(OUT)
print('saved', OUT, 'papers', len(rows), {k: (len(v), sum(r['n'] for r in v)) for k, v in A.items()}, 'records', len(rem))
