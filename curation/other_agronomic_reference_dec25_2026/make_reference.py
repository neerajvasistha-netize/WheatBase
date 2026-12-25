"""Reference file for the records of a class whose trait is generic (25 Dec 2026): "Other agronomic traits" (default) or
"Spike and grain traits (trait not stated)".

The class holds records whose trait is not named in the atlas: most carry a placeholder ("Agronomic / complex trait"), a bare code (D, GW, KDR)
or no wording at all. This script lists, for every record and every paper, what the atlas stores, where the locus sits in the paper (table, PDF
page or supplementary file) and the DOI link, so the trait of each locus can be read from the paper and set to ONE named trait.

Reads a dump of the atlas page (st.reports, made as in curation/fastload_dec2026/README.md, bundles off). Writes next to this script:
  WheatBase_Other_agronomic_traits_<N>_reference.xlsx   sheets: README, By paper, Records, Wording summary
  WheatBase_Other_agronomic_traits_<N>_records.csv      the Records sheet as CSV
  WheatBase_Other_agronomic_traits_<N>_papers.bib       Zotero import (title, journal, year, DOI from the atlas citation)
  WheatBase_Other_agronomic_traits_<N>_DOIs.txt         one DOI per line (Zotero: Add Item by Identifier, paste the list)

Run:  python3 -I make_reference.py <dump dir> [class name] [file slug] [output dir]
      defaults: "Other agronomic traits", Other_agronomic_traits, the folder of this script
Python 3.13, openpyxl 3.1.5. No em dashes are written.
"""
import sys, os, re, csv, json, glob, collections, html
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

dump = sys.argv[1]
CLASS = sys.argv[2] if len(sys.argv) > 2 else 'Other agronomic traits'
SLUG = sys.argv[3] if len(sys.argv) > 3 else 'Other_agronomic_traits'
HERE = sys.argv[4] if len(sys.argv) > 4 else os.path.dirname(os.path.abspath(__file__))
os.makedirs(HERE, exist_ok=True)
def clean(s): return ('' if s is None else str(s)).replace('\u2014', ' - ')

recs = []
for fn in sorted(glob.glob(dump + '/part*.json')): recs += json.load(open(fn, encoding='utf-8'))
srcs = json.load(open(dump + '/sources.json', encoding='utf-8'))
oa = sorted((r for r in recs if r['disease'] == CLASS), key=lambda r: (r['source'], r['id']))
N = len(oa); tag = '%d' % N
DOI = re.compile(r'10\.\d{4,9}/[^\s"\'<>]+')

# Two sources of the same paper (Ayala et al. 2002, Euphytica 128:249-259, "Identification of QTLs for BYDV tolerance in bread wheat") carry no DOI in the
# atlas; the DOI is in the file name of one of them and was checked on dx.doi.org (25 Dec 2026).
OVERRIDE = {'EX_AYALA_ET_AL_2002_10_1023_A_1020883414410': '10.1023/A:1020883414410', 'EX_0812_IDENTIFICATION_OF_QTLS_FOR_BYDV_TOLERANCE_I': '10.1023/A:1020883414410'}
TITLE = {'10.1023/A:1020883414410': ('Identification of QTLs for BYDV tolerance in bread wheat', 'Euphytica', '2002')}
def doi_of(sid):
    if sid in OVERRIDE: return OVERRIDE[sid]
    s = srcs.get(sid, {})
    for text in (s.get('url') or '', s.get('citation') or ''):
        m = DOI.search(text)
        if m:
            d = m.group(0).rstrip('.,;)')
            if re.search(r'/(journal|txt)$|\.0$', d, re.I) or d.lower().endswith(('_txt',)): return None    # the atlas holds only a cut DOI
            return d
    return None

# ------------------------------------------------------------------ wording of the trait stored with a record
PLACE = re.compile(r'^(Agronomic / complex trait|Yield-related trait \(specific trait not stated|Spike & grain morphology)', re.I)   # placeholders of the two classes
def wording(r):
    t = r.get('trait')
    if t and t != 'None': return clean(t).strip()
    m = re.search(r'trait as reported: (.*)', r.get('evidence') or '')
    if m: return clean(m.group(1)).strip()
    m = re.search(r'\(trait as reported: ([^)]*)\)', r.get('note') or '')
    return clean(m.group(1)).strip() if m else ''

def status(w, r):
    if not w: return 'no wording stored'
    if PLACE.match(w): return 'generic placeholder'
    if r.get('trait_kind') == 'code' or (len(w) <= 8 and ' ' not in w): return 'abbreviation or code only'
    if re.search(r'\band\b|&|;|\+|,|/| vs\.? ', w) and not re.match(r'^[A-Za-z ]+: ', w): return 'wording names more than one trait or none: check'
    if re.fullmatch(r'(p[ -]?value|trait|traits|value|marker|qtl|name)', w, re.I) or len(w) > 70 or re.search(r'\b(appeared|only|associated with|table|annex|subpanel|constant)\b', w, re.I): return 'wording is a table label or text fragment: check'
    return 'wording stored: check it names one trait'

def location(note):
    m = re.search(r'Source: (.*?)(?:\. Extraction:|\. Awaiting|\. Curation note:|\. Trait |$)', note or '', re.S)
    return clean(m.group(1).strip().rstrip('.')) if m else ''
def num(v):
    try: return round(float(v), 3)
    except (TypeError, ValueError): return None

rows = []
for r in oa:
    sid = r['source']; w = wording(r); st_ = status(w, r); d = doi_of(sid)
    peak, start, end = num(r.get('peak')), num(r.get('start')), num(r.get('end'))
    fl = []
    if st_ != 'wording stored: check it names one trait': fl.append(st_)
    if not d: fl.append('DOI not known in full')
    if not (peak or start): fl.append('position: chromosome only')
    if r['cls'] == 'TG': fl.append('gene ID only (class TG)')
    rows.append({
        'Atlas record id': r['id'], 'Locus name as stored': clean(r['name']), 'Type': r['cls'], 'Chromosome': r['chr'],
        'Peak (Mb)': peak, 'Start (Mb)': start, 'End (Mb)': end, 'Assembly of position': r['ref'] if (peak or start) else '',
        'Marker': clean(r.get('marker')), 'PVE (%)': r.get('pve') or '', 'Statistic': clean(r.get('stat')), 'Position grade': r['grade'],
        'Trait wording stored with the record': w, 'Trait description status': st_,
        'Where in the paper': location(r.get('note')), 'Source id': sid,
        'Paper (as in the atlas)': clean(srcs.get(sid, {}).get('citation')), 'DOI': d or '', 'Link': ('https://doi.org/' + d) if d else '',
        'Flags': '; '.join(fl), 'Country': r.get('country') or '', 'Atlas note': clean(r.get('note')),
    })
cols = list(rows[0])

# ------------------------------------------------------------------ per paper
by = collections.defaultdict(list)
for x in rows: by[x['Source id']].append(x)
STAT = ['no wording stored', 'generic placeholder', 'abbreviation or code only', 'wording names more than one trait or none: check',
        'wording is a table label or text fragment: check', 'wording stored: check it names one trait']
kind = lambda s: 'owner PDF extraction (EX/DX)' if s.startswith(('EX_', 'DX_')) else 'supplementary file extraction (SX)' if s.startswith('SX_') else 'curated major-gene list (MG)' if s.startswith('MG_') else 'other'
def todo(sid, locs):
    if sid.startswith('SX_'): return 'Open the supplementary file named in "Where in the paper" and read the trait of each locus (trait column, sheet name or legend).'
    t = '; '.join(l for l, _ in locs.most_common(3))
    return ('Open the table(s) named here (%s) and the Methods trait list of the paper; tie each locus to one trait (one record per trait).' % t) if t else 'Open the paper and its trait list; tie each locus to one trait.'
papers = []
for sid in sorted(by, key=lambda s: (-len(by[s]), s)):
    rs = by[sid]; s = srcs.get(sid, {})
    labels = collections.Counter(x['Trait wording stored with the record'] for x in rs if x['Trait wording stored with the record'])
    locs = collections.Counter(x['Where in the paper'] for x in rs if x['Where in the paper'])
    cs = collections.Counter(x['Trait description status'] for x in rs)
    d = rs[0]['DOI']
    p = {'Source id': sid, 'Records in class': len(rs), 'Paper (as in the atlas)': clean(s.get('citation')), 'Short citation': clean(s.get('short')),
         'DOI': d, 'Link': rs[0]['Link'], 'Origin of the records': kind(sid), 'Country': s.get('country') or ''}
    for k in STAT: p[k[:1].upper() + k[1:]] = cs.get(k, 0)
    p.update({'Where the loci sit in the paper': '; '.join(l for l, _ in locs.most_common(6)),
              'Trait wording stored with the records': '; '.join('%s (%d)' % (l, n) for l, n in labels.most_common(6)),
              'Example loci': '; '.join(x['Locus name as stored'] for x in rs[:4]), 'What to do': todo(sid, locs),
              'Flags': 'DOI not known in full' if not d else ''})
    papers.append(p)
assert sum(p['Records in class'] for p in papers) == N
bydoi = collections.defaultdict(list)
for p in papers:
    if p['DOI']: bydoi[p['DOI'].lower()].append(p['Source id'])
dup = {sid: [o for o in v if o != sid] for v in bydoi.values() if len(v) > 1 for sid in v}
for p in papers:
    if p['Source id'] in dup:
        f = 'same paper as source ' + ', '.join(dup[p['Source id']]) + ' (the paper appears as two sources: resolve them together)'
        p['Flags'] = '; '.join(filter(None, [p['Flags'], f]))
for x in rows:
    if x['Source id'] in dup: x['Flags'] = '; '.join(filter(None, [x['Flags'], 'paper appears as two sources']))

wsum = collections.defaultdict(lambda: [0, set(), ''])
for x in rows:
    w = x['Trait wording stored with the record'] or '(none)'; e = wsum[w]; e[0] += 1; e[1].add(x['Source id']); e[2] = x['Trait description status']
wording_rows = [{'Wording stored': w, 'Records': v[0], 'Papers': len(v[1]), 'Status': v[2]} for w, v in sorted(wsum.items(), key=lambda kv: (-kv[1][0], kv[0]))]

# ------------------------------------------------------------------ CSV
with open('%s/WheatBase_%s_%s_records.csv' % (HERE, SLUG, tag), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)

# ------------------------------------------------------------------ xlsx
wb = Workbook(); AR = 'Arial'
head_fill = PatternFill('solid', fgColor='1F4E5F'); head_font = Font(name=AR, bold=True, color='FFFFFF', size=10)
body = Font(name=AR, size=10); linkf = Font(name=AR, size=10, color='0563C1', underline='single')
def sheet(ws, data, widths, wrap=(), links=(), nums=(), freeze='C2'):
    keys = list(data[0]); ws.append(keys)
    for c in ws[1]: c.fill = head_fill; c.font = head_font; c.alignment = Alignment(wrap_text=True, vertical='center')
    for row in data: ws.append([row[k] for k in keys])
    for i, k in enumerate(keys, 1):
        ws.column_dimensions[get_column_letter(i)].width = widths.get(k, 14)
        for c in ws[get_column_letter(i)][1:]:
            c.font = body; c.alignment = Alignment(wrap_text=k in wrap, vertical='top')
            if k in links and c.value: c.hyperlink = c.value; c.font = linkf
            if k in nums and isinstance(c.value, float): c.number_format = '0.000'
    ws.freeze_panes = freeze; ws.auto_filter.ref = ws.dimensions; ws.row_dimensions[1].height = 34
ws0 = wb.active; ws0.title = 'README'
ws1 = wb.create_sheet('By paper'); ws2 = wb.create_sheet('Records'); ws3 = wb.create_sheet('Wording summary')
sheet(ws1, papers, {'Source id': 28, 'Records in class': 9, 'Paper (as in the atlas)': 70, 'Short citation': 20, 'DOI': 28, 'Link': 30, 'Origin of the records': 18,
                    'Country': 14, 'Where the loci sit in the paper': 36, 'Trait wording stored with the records': 44, 'Example loci': 34, 'What to do': 52, 'Flags': 20},
      wrap=('Paper (as in the atlas)', 'Where the loci sit in the paper', 'Trait wording stored with the records', 'Example loci', 'What to do', 'Origin of the records'), links=('Link',))
sheet(ws2, rows, {'Atlas record id': 14, 'Locus name as stored': 26, 'Type': 6, 'Chromosome': 8, 'Peak (Mb)': 10, 'Start (Mb)': 10, 'End (Mb)': 10, 'Assembly of position': 12,
                  'Marker': 26, 'PVE (%)': 8, 'Statistic': 12, 'Position grade': 9, 'Trait wording stored with the record': 34, 'Trait description status': 30,
                  'Where in the paper': 30, 'Source id': 28, 'Paper (as in the atlas)': 50, 'DOI': 26, 'Link': 28, 'Flags': 36, 'Country': 14, 'Atlas note': 70},
      wrap=('Trait wording stored with the record', 'Where in the paper', 'Flags', 'Trait description status'), links=('Link',), nums=('Peak (Mb)', 'Start (Mb)', 'End (Mb)'))
sheet(ws3, wording_rows, {'Wording stored': 60, 'Records': 10, 'Papers': 10, 'Status': 44}, wrap=('Wording stored',), freeze='A2')
n_rec, n_pap = len(rows), len(papers)
def cnt(k): return f'=COUNTIF(Records!N2:N{n_rec + 1},"{k}")'
lines = [('WheatBase: reference file for the records in class ' + CLASS, 'title'),
         ('Made 25 Dec 2026 from the atlas as it stands after the Rahim et al. (2022) update (commit in the repository log).', None), ('', None),
         ('The class', 'h'),
         ('Records (sheet Records)', f'=COUNTA(Records!A2:A{n_rec + 1})'),
         ('Papers (sheet By paper)', f"=COUNTA('By paper'!A2:A{n_pap + 1})"),
         ('Papers with a DOI link', f"=COUNTIF('By paper'!E2:E{n_pap + 1},\"10.*\")"),
         ('', None), ('How the trait is described now (column Trait description status)', 'h')]
lines += [(k[0].upper() + k[1:], cnt(k)) for k in STAT]
lines += [('', None), ('How to use', 'h'),
          ('Sheet By paper: one row per paper, largest first, with the DOI link, where its loci sit (table and PDF page, or supplementary file), the wording stored now and what to read in the paper.', None),
          ('Sheet Records: one row per locus with position, marker, PVE, the stored trait wording, its status and the full atlas note. Filter column N to work through one kind of gap at a time.', None),
          ('Sheet Wording summary: every distinct wording stored in the class with its record and paper counts. "Agronomic / complex trait" is a placeholder from the extraction, not a trait.', None),
          ('Goal: each locus gets ONE named trait as the paper states it (no umbrella label); a locus reported for several traits becomes one record per trait.', None),
          ('Position columns are in Mb on the assembly named in the next column. Type TG means a gene-model ID only.', None),
          ('The DOI list file can be pasted into Zotero (Add Item by Identifier); the .bib file carries the same papers with title and journal read from the atlas citation (no author field: the atlas often lists the first author only).', None),
          ('', None), ('Sources of the data', 'h'),
          ('Records, positions, citations and DOI links: the atlas page (WheatBase) as loaded from its seed files; no paper was re-read to make this file.', None),
          ('Two sources of one paper (Ayala et al. 2002, Euphytica 128:249-259) had no DOI in the atlas; the DOI 10.1023/A:1020883414410 was taken from the file name of one source and checked on dx.doi.org. Both sources hold the same loci (26 records each in the atlas, 15 each in this class), so they look like a duplicate import. Three other papers also appear as two sources (a PDF-table source and a supplementary or second extraction); all four are flagged.', None),
          ('Built with Python 3.13 and openpyxl 3.1.5.', None)]
r_ = 1
for text, k in lines:
    c = ws0.cell(r_, 1, clean(text))
    if k == 'title': c.font = Font(name=AR, bold=True, size=14)
    elif k == 'h': c.font = Font(name=AR, bold=True, size=11, color='1F4E5F')
    else:
        c.font = body
        if k is not None: v = ws0.cell(r_, 2, k); v.font = Font(name=AR, bold=True, size=10); v.alignment = Alignment(horizontal='right')
    c.alignment = Alignment(wrap_text=True, vertical='top'); r_ += 1
ws0.column_dimensions['A'].width = 110; ws0.column_dimensions['B'].width = 12
wb.save('%s/WheatBase_%s_%s_reference.xlsx' % (HERE, SLUG, tag))

# ------------------------------------------------------------------ bib and DOI list
def tex(s): return html.unescape(clean(s)).replace('\\', '').replace('&', r'\&').replace('%', r'\%').replace('#', r'\#').replace('_', r'\_').replace('$', r'\$')
def parse(cit):
    m = re.match(r'^(?P<a>.+?)\s*\((?P<y>\d{4})[a-z]?\)\s*(?P<rest>.*)$', cit or '', re.S)
    if not m: return None
    rest = re.sub(r'\s*https?://\S+\s*$', '', m['rest']).strip()
    parts = re.split(r'(?<=[a-z0-9\)\?])\.\s+(?=[A-Z])', rest, maxsplit=1)
    title = parts[0].strip().rstrip('.'); jr = parts[1].strip().rstrip('.') if len(parts) > 1 else ''
    jr = re.sub(r'\s+\d[\d():,\-–. ]*$', '', jr).strip()
    names = [n.strip() for n in re.split(r',\s*|\s+and\s+', m['a'].replace('et al.', '').replace('et al', '')) if n.strip()]
    ok = names and all(len(n.split()) >= 2 and not re.fullmatch(r'[A-Z]{1,3}', n.split()[-1]) for n in names)
    return {'authors': ' and '.join(names) if ok else '', 'authors_raw': m['a'].strip(), 'year': m['y'], 'title': title, 'journal': jr}
out, nodoi, dois = [], [], []
groups = collections.OrderedDict()
for p in papers:
    if not p['DOI']: nodoi.append(p['Source id']); continue
    groups.setdefault(p['DOI'], []).append(p)
for d, ps in groups.items():
    dois.append(d); p = ps[0]; q = parse(srcs.get(p['Source id'], {}).get('citation')) or {}
    if d in TITLE: q = {'title': TITLE[d][0], 'journal': TITLE[d][1], 'year': TITLE[d][2]}
    key = re.sub(r'[^A-Za-z0-9]', '', p['Source id'])[:40]
    f = ['@article{%s,' % key]
    if q.get('title'): f.append('  title = {%s},' % tex(q['title']))
    if q.get('journal'): f.append('  journal = {%s},' % tex(q['journal']))
    if q.get('year'): f.append('  year = {%s},' % q['year'])
    f.append('  doi = {%s},' % d); f.append('  url = {https://doi.org/%s},' % d)
    f.append('  keywords = {WheatBase %s},' % tex(CLASS))
    f.append(('  note = {WheatBase source %s; %d records in class ' + tex(CLASS) + '; where in the paper: %s}') % (
        ', '.join(tex(x['Source id']) for x in ps), sum(x['Records in class'] for x in ps), tex(p['Where the loci sit in the paper'][:150] or 'not recorded')))
    f.append('}'); out.append('\n'.join(f) + '\n')
head = ('%% Encoding: UTF-8\n%% WheatBase: %d papers behind the %d records of class ' + CLASS + ' (25 Dec 2026).\n'
        '%% Title, journal and year are read from the atlas citation (authors are left out: the atlas often lists the first author only). Zotero: File > Import, then select all items and use "Find Available PDF".\n'
        '%% Not in this file (no DOI known in full): %s\n\n') % (len(out), n_rec, ', '.join(nodoi) or 'none')
open('%s/WheatBase_%s_%s_papers.bib' % (HERE, SLUG, tag), 'w', encoding='utf-8').write(clean(head + '\n'.join(out)))
open('%s/WheatBase_%s_%s_DOIs.txt' % (HERE, SLUG, tag), 'w', encoding='utf-8').write('\n'.join(dois) + '\n')
print('records', n_rec, '| papers', n_pap, '| bib', len(out), '| no DOI', nodoi)
print(collections.Counter(x['Trait description status'] for x in rows))
