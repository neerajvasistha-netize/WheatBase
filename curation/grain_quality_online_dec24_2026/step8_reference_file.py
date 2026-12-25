"""Reference file for the Grain quality records that are still unresolved (25 Dec 2026).

Reads a dump of the atlas page (st.reports, made with /curation/fastload_dec2026/README.md, bundles off), picks the records of
class Grain quality, and writes, next to this script:
  WheatBase_unresolved_<N>_reference.xlsx   sheets: README, By paper, Records, Not on page
  WheatBase_unresolved_<N>_records.csv      the Records sheet as CSV
  WheatBase_unresolved_<N>_papers.bib       Zotero import, only the papers of these records

Inputs (all in this repository except the dump):
  <dump dir>/part*.json, sources.json       page dump (argument 1)
  unresolved_by_source.csv                  reason each source is unresolved (step 7)
  suspect_records.csv                       records that are extraction artefacts (step 7)
  ../trait_specific_dec24_2026/download_list.csv, bib_crossref_cache.json, WheatBase_papers_to_download.bib, bib_unresolved.csv, make_bib.py

Run:  python3 -I step8_reference_file.py <dump dir> <web dir>
Python 3.13, openpyxl 3.1.5.
"""
import sys, os, re, csv, json, glob, ast, collections, html
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TS = os.path.join(HERE, '..', 'trait_specific_dec24_2026')
dump, web = sys.argv[1], sys.argv[2]


def clean(s):
    """No em dashes in anything written here."""
    return ('' if s is None else str(s)).replace('\u2014', ' - ')


# ------------------------------------------------------------------ inputs
recs = []
for fn in sorted(glob.glob(dump + '/part*.json')):
    recs += json.load(open(fn, encoding='utf-8'))
gq = [r for r in recs if r['disease'] == 'Grain quality']
srcs = json.load(open(dump + '/sources.json', encoding='utf-8'))
un = {x['Source id']: x for x in csv.DictReader(open(HERE + '/unresolved_by_source.csv', encoding='utf-8'))}
sus = {x['Record id']: x for x in csv.DictReader(open(HERE + '/suspect_records.csv', encoding='utf-8'))}
dl = {x['Source ID']: x for x in csv.DictReader(open(TS + '/download_list.csv', encoding='utf-8'))}
cache = json.load(open(TS + '/bib_crossref_cache.json', encoding='utf-8'))
hints = {x['Source ID']: x['What is known'] for x in csv.DictReader(open(TS + '/bib_unresolved.csv', encoding='utf-8'))}

# DOI overrides used when the bib was made (file name of the paper, or a title search)
mk = open(TS + '/make_bib.py', encoding='utf-8').read()
def grab(name):
    m = re.search(name + r' = (\{.*?\n\})', mk, re.S)
    return ast.literal_eval(m.group(1))
EXTRA = {**grab('FROM_FILE_NAME'), **grab('FROM_TITLE_SEARCH')}
DOI = re.compile(r'10\.\d{4,9}/[^\s"\'<>]+')

def doi_of(sid):
    if sid in EXTRA: return EXTRA[sid]
    m = DOI.search(dl[sid]['Link'] or '')
    d = m.group(0).rstrip('.,;)') if m else None
    return None if d and re.search(r'(/journal|/1984-|\(\d+)$', d) else d     # the atlas holds only a cut DOI: treated as unknown

N = len(gq)      # 807 on 25 Dec 2026 before the Rahim et al. (2022) update, 792 after it (15 gene records got their traits from the paper)
assert set(r['source'] for r in gq) == set(un), 'sources differ from unresolved_by_source.csv'

# the two records of seed files that the page does not show
seed_only = []
shown = {r['id'] for r in recs}
for fn in sorted(glob.glob(web + '/seed_*.json')):
    try: d = json.load(open(fn, encoding='utf-8'))
    except Exception: continue
    if not isinstance(d, dict): continue
    for r in d.get('reports', []):
        if r.get('disease') == 'Grain quality' and r.get('source') and r['id'] not in shown and not r['id'].startswith('PA_'):
            seed_only.append((os.path.basename(fn), r))

# ------------------------------------------------------------------ per record
def num(v):
    try: return round(float(v), 3)
    except (TypeError, ValueError): return None

def location(note):
    m = re.search(r'Source: (.*?)(?:\. Extraction:|\. Awaiting|\. Curation note:|$)', note or '', re.S)
    return clean(m.group(1).strip().rstrip('.')) if m else ''

def trait_wording(r):
    t = r.get('trait')
    if t and t != 'None': return clean(t)
    m = re.search(r'trait as reported: (.*)', r.get('evidence') or '')
    return clean(m.group(1).strip()) if m else ''

def flags(r, sid):
    f = []
    if r['id'] in sus: f.append('locus name is a fragment of text (extraction artefact)')
    why = un[sid]['Why unresolved']
    if why.startswith('the source file and the paper do not match'): f.append('source file and paper do not match')
    if not doi_of(sid): f.append('DOI not known in full')
    if r.get('trait_kind') == 'named' and not r['source'].startswith(('MG_', 'SX_')): f.append('trait text stored with the record is a text fragment')
    if not (num(r.get('peak')) or num(r.get('start'))): f.append('position: chromosome only')
    elif re.search(r'TraesCS[1-7][ABD]0[123]G\d{6,7}', (r.get('name') or '') + ' ' + (r.get('marker') or '')): f.append('placed at the gene named by the record')
    return '; '.join(f)

rows = []
for r in sorted(gq, key=lambda r: (r['source'], r['id'])):
    sid = r['source']; d = dl[sid]
    peak, start, end = num(r.get('peak')), num(r.get('start')), num(r.get('end'))
    rows.append({
        'Atlas record id': r['id'], 'Locus name as stored': clean(r['name']), 'Type': r['cls'], 'Chromosome': r['chr'],
        'Peak (Mb)': peak, 'Start (Mb)': start, 'End (Mb)': end, 'Assembly of position': r['ref'] if (peak or start) else '',
        'Marker': clean(r.get('marker')), 'PVE (%)': r.get('pve') or '', 'Statistic': clean(r.get('stat')), 'Position grade': r['grade'],
        'Trait wording stored with the record': trait_wording(r),
        'Where in the paper': location(r.get('note')),
        'Source id': sid, 'Paper (as in the atlas)': clean(srcs.get(sid, {}).get('citation') or d['Paper']),
        'DOI': doi_of(sid) or '', 'Link': ('https://doi.org/' + doi_of(sid)) if doi_of(sid) else '',
        'Why unresolved': un[sid]['Why unresolved'], 'What would resolve it': clean(d['What to download']),
        'Paper file found on your Mac': d['Paper file found on your Mac'],
        'Flags': flags(r, sid), 'Country': r.get('country') or '', 'Atlas note': clean(r.get('note')),
    })
cols = list(rows[0])

# ------------------------------------------------------------------ per paper
bysrc = collections.defaultdict(list)
for x, r in zip(rows, sorted(gq, key=lambda r: (r['source'], r['id']))): bysrc[r['source']].append((x, r))
papers = []
for sid in sorted(bysrc, key=lambda s: (-len(bysrc[s]), s)):
    rs = bysrc[sid]; d = dl[sid]; doi = doi_of(sid); cr = cache.get((doi or '').lower(), {})
    labels = collections.Counter(x['Trait wording stored with the record'] for x, _ in rs if x['Trait wording stored with the record'])
    locs = collections.Counter(x['Where in the paper'] for x, _ in rs if x['Where in the paper'])
    papers.append({
        'Source id': sid, 'Grain quality records left': len(rs),
        'First author (Crossref)': (cr.get('authors') or '').split(';')[0].strip() if cr else '', 'Year': cr.get('year') or '',
        'Title (Crossref)': clean(' '.join(filter(None, [cr.get('title'), cr.get('subtitle')]))) if cr else '',
        'Journal': clean(cr.get('journal')) if cr else '', 'DOI': doi or '',
        'Link': ('https://doi.org/' + doi) if doi and cr else '',
        'Paper (as in the atlas)': clean(srcs.get(sid, {}).get('citation') or d['Paper']),
        'Loci of this paper in the atlas (all classes)': int(d['Loci of the paper in the atlas'] or 0),
        'Paper file found on your Mac': d['Paper file found on your Mac'],
        'Why unresolved': un[sid]['Why unresolved'], 'What would resolve it': clean(d['What to download']),
        'Note': clean(d['Note'] or hints.get(sid, '')),
        'Table or file location of the loci': '; '.join(l for l, _ in locs.most_common(6)),
        'Trait wording stored with the records': '; '.join('%s (%d)' % (l, n) for l, n in labels.most_common(4)),
        'Example loci': '; '.join(x['Locus name as stored'] for x, _ in rs[:4]),
        'Flags': '; '.join(sorted({f for x, _ in rs for f in x['Flags'].split('; ') if f and f not in ('position: chromosome only', 'placed at the gene named by the record')})),
    })
assert sum(p['Grain quality records left'] for p in papers) == N and len(papers) == len(bysrc)

# ------------------------------------------------------------------ CSV
with open(HERE + '/WheatBase_unresolved_%d_records.csv' % N, 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)

# ------------------------------------------------------------------ xlsx
wb = Workbook()
AR = 'Arial'
head_fill = PatternFill('solid', fgColor='1F4E5F'); head_font = Font(name=AR, bold=True, color='FFFFFF', size=10)
body = Font(name=AR, size=10); link = Font(name=AR, size=10, color='0563C1', underline='single')
thin = Side(style='thin', color='D9D9D9')

def sheet(ws, data, widths, wrap_cols=(), link_cols=(), nums=()):
    keys = list(data[0])
    ws.append(keys)
    for c in ws[1]: c.fill = head_fill; c.font = head_font; c.alignment = Alignment(wrap_text=True, vertical='center')
    for row in data: ws.append([row[k] for k in keys])
    for i, k in enumerate(keys, 1):
        ws.column_dimensions[get_column_letter(i)].width = widths.get(k, 14)
        for c in ws[get_column_letter(i)][1:]:
            c.font = body; c.alignment = Alignment(wrap_text=k in wrap_cols, vertical='top')
            if k in link_cols and c.value:
                c.hyperlink = c.value; c.font = link
            if k in nums and isinstance(c.value, float): c.number_format = '0.000'
    ws.freeze_panes = 'C2'; ws.auto_filter.ref = ws.dimensions; ws.row_dimensions[1].height = 32

ws0 = wb.active; ws0.title = 'README'
ws1 = wb.create_sheet('By paper'); ws2 = wb.create_sheet('Records'); ws3 = wb.create_sheet('Not on page')
sheet(ws1, papers, {'Source id': 26, 'Grain quality records left': 11, 'First author (Crossref)': 16, 'Year': 7, 'Title (Crossref)': 60, 'Journal': 26,
                    'DOI': 28, 'Link': 30, 'Paper (as in the atlas)': 60, 'Loci of this paper in the atlas (all classes)': 12, 'Paper file found on your Mac': 11,
                    'Why unresolved': 48, 'What would resolve it': 48, 'Note': 48, 'Table or file location of the loci': 36,
                    'Trait wording stored with the records': 40, 'Example loci': 36, 'Flags': 36},
      wrap_cols=('Title (Crossref)', 'Paper (as in the atlas)', 'Why unresolved', 'What would resolve it', 'Note', 'Table or file location of the loci',
                 'Trait wording stored with the records', 'Example loci', 'Flags'), link_cols=('Link',))
sheet(ws2, rows, {'Atlas record id': 13, 'Locus name as stored': 26, 'Type': 6, 'Chromosome': 8, 'Peak (Mb)': 10, 'Start (Mb)': 10, 'End (Mb)': 10,
                  'Assembly of position': 12, 'Marker': 26, 'PVE (%)': 8, 'Statistic': 12, 'Position grade': 9, 'Trait wording stored with the record': 34,
                  'Where in the paper': 30, 'Source id': 26, 'Paper (as in the atlas)': 50, 'DOI': 26, 'Link': 28, 'Why unresolved': 40, 'What would resolve it': 40,
                  'Paper file found on your Mac': 11, 'Flags': 36, 'Country': 14, 'Atlas note': 70},
      wrap_cols=('Trait wording stored with the record', 'Where in the paper', 'Flags'), link_cols=('Link',), nums=('Peak (Mb)', 'Start (Mb)', 'End (Mb)'))
if seed_only:
    srows = []
    for fn, r in seed_only:
        sid = r['source']
        srows.append({'Atlas record id': r['id'], 'Seed file': fn, 'Locus name as stored': clean(r['name']), 'Type': r['cls'], 'Chromosome': r['chr'],
                      'Source id': sid, 'Paper (as in the atlas)': clean(srcs.get(sid, {}).get('citation', '')),
                      'Why it is not on the page': 'locus name is a fragment of text (extraction artefact); the page leaves it out', 'Atlas note': clean(r.get('note'))})
    sheet(ws3, srows, {'Atlas record id': 13, 'Seed file': 14, 'Locus name as stored': 20, 'Type': 6, 'Chromosome': 8, 'Source id': 32, 'Paper (as in the atlas)': 50,
                       'Why it is not on the page': 50, 'Atlas note': 70}, wrap_cols=('Why it is not on the page',))
else:
    ws3.append(['none'])

n_rec, n_pap = len(rows), len(papers)
lines = [
    ('WheatBase: reference file for the unresolved Grain quality records', 'title'),
    ('Made 25 Dec 2026 from the atlas as it stands after the Grain quality pass and the Rahim et al. (2022) update.', None),
    ('', None),
    ('Records still in class Grain quality', 'h'),
    ('Records (sheet Records)', f'=COUNTA(Records!A2:A{n_rec + 1})'),
    ('Papers (sheet By paper)', f'=COUNTA(\'By paper\'!A2:A{n_pap + 1})'),
    ('Records individually identified as text fragments (suspect list)', f'=COUNTIF(Records!V2:V{n_rec + 1},"*extraction artefact*")'),
    ('Records of papers whose file does not match the paper', f'=COUNTIF(Records!V2:V{n_rec + 1},"*do not match*")'),
    ('Records with a physical position (peak or start)', f'=SUMPRODUCT(--(((Records!E2:E{n_rec + 1}<>"")+(Records!F2:F{n_rec + 1}<>""))>0))'),
    ('Records of the page in seed files but not shown (sheet Not on page)', len(seed_only)),
    ('', None),
    ('Why each record is still generic', 'h'),
]
lines += [('Supplementary or closed-access table not available, or the table does not tie each locus to one trait', f'=COUNTIF(Records!S2:S{n_rec + 1},"the paper states the trait*")'),
          ('Records of papers whose locus names are fragments of text (extraction artefact)', f'=COUNTIF(Records!S2:S{n_rec + 1},"extraction artefact*")'),
          ('Source file and paper do not match (trait codes or marker names)', f'=COUNTIF(Records!S2:S{n_rec + 1},"the source file and the paper do not match*")'),
          ('', None), ('How to use', 'h'),
          ('Sheet By paper: one row per paper, with the DOI link, what would resolve it, where the loci sit in the paper and the trait wording the records carry now.', None),
          ('Sheet Records: one row per locus with its position, marker, PVE, the table or sheet of the paper it came from, and the full atlas note.', None),
          ('Position columns are in Mb on the assembly named in the next column. A record with no position is known to the chromosome only; records named by a gene ID carry the position of that gene (grade B since 25 Dec 2026).', None),
          ('Type TG means trait-linked gene: the record is a gene-model ID only (for example TraesCS1D02G009500), placed at that gene and kept apart from QTL, MTA, QTN and major-gene records.', None),
          ('The Zotero file WheatBase_unresolved_%d_papers.bib holds the papers of these records (File > Import, then Find Available PDF).' % N, None),
          ('Two papers have no usable DOI in the atlas (EX_10_1371_JOURNAL and EX_10_4141_CJPS0820_TXT); they are in By paper with what is known and are not in the .bib file.', None),
          ('', None), ('Sources of the data', 'h'),
          ('Records and positions: the atlas page (WheatBase) as loaded from its seed files. Citations and DOI: the atlas, checked against Crossref (see trait_specific_dec24_2026/bib_check.csv).', None),
          ('Built with Python 3.13 and openpyxl 3.1.5; DOI records read earlier with the Crossref REST API through the Claude Science literature helpers.', None)]
r = 1
for text, kind in lines:
    ws0.cell(r, 1, clean(text))
    c = ws0.cell(r, 1)
    if kind == 'title': c.font = Font(name=AR, bold=True, size=14)
    elif kind == 'h': c.font = Font(name=AR, bold=True, size=11, color='1F4E5F')
    else:
        c.font = body
        if isinstance(kind, (int, str)) and kind is not None:
            v = ws0.cell(r, 2, kind); v.font = Font(name=AR, bold=True, size=10); v.alignment = Alignment(horizontal='right')
    c.alignment = Alignment(wrap_text=True, vertical='top')
    r += 1
ws0.column_dimensions['A'].width = 110; ws0.column_dimensions['B'].width = 12
wb.save(HERE + '/WheatBase_unresolved_%d_reference.xlsx' % N)

# ------------------------------------------------------------------ bib
def tex(s):
    s = html.unescape(clean(s))
    return s.replace('\\', '').replace('&', r'\&').replace('%', r'\%').replace('#', r'\#').replace('_', r'\_').replace('$', r'\$')

text = open(TS + '/WheatBase_papers_to_download.bib', encoding='utf-8').read()
blocks = re.split(r'\n(?=@)', text.split('\n\n', 1)[1].strip()) if False else re.findall(r'^@.*?\n\}\n', text, re.S | re.M)
out, covered = [], set()
for b in blocks:
    m = re.search(r'note = \{(.*)\}\n\}$', b.strip(), re.S)
    ids = [s.replace('\\_', '_') for s in re.findall(r'WheatBase source ([A-Za-z0-9_\\]+);', m.group(1))] if m else []
    ids = [s for s in ids if s in bysrc]
    if not ids: continue
    covered.update(ids)
    note = ' | '.join('WheatBase source %s; %d Grain quality records still unresolved; where in the paper: %s; to resolve: %s' % (
        s, len(bysrc[s]), '; '.join(sorted({x['Where in the paper'] for x, _ in bysrc[s] if x['Where in the paper']}))[:150] or 'not recorded',
        dl[s]['What to download']) for s in ids)
    b2 = re.sub(r'  note = \{.*\}\n\}$', '  note = {%s}\n}' % tex(note), b.strip(), flags=re.S)
    kw = re.search(r'keywords = \{(.*?)\}', b2).group(1)
    tags = ['WheatBase Grain quality unresolved'] + [t.strip() for t in kw.split(',') if t.strip() != 'WheatBase download']
    b2 = re.sub(r'keywords = \{.*?\}', 'keywords = {%s}' % ', '.join(tags), b2)
    out.append(b2 + '\n')
missing = sorted(set(bysrc) - covered)
head = ('%% Encoding: UTF-8\n%% WheatBase: %d papers behind the %d Grain quality records that are still generic (25 Dec 2026).\n'
        '%% Zotero: File > Import, then select all items and use "Find Available PDF".\n'
        '%% Not in this file (no DOI known in full): %s\n\n') % (len(out), n_rec, ', '.join(missing))
open(HERE + '/WheatBase_unresolved_%d_papers.bib' % N, 'w', encoding='utf-8').write(clean(head + '\n'.join(out)))
print('records', n_rec, '| papers', n_pap, '| bib entries', len(out), '| sources covered by bib', len(covered), '| missing', missing, '| not on page', len(seed_only))
