"""Reference lists for the audit groups that need a check against the papers (24 Dec 2026).
Reads the audit CSVs next to this script, the seed files (web/seed_*.json) and the page bundles (web/fast/),
and writes WheatBase_Flagged_Records_Reference_List.xlsx: for each group a list of papers (citation, DOI,
number of flagged records) and the flagged records themselves.
Nothing here changes the data.   python3 -I curation/audit_dec2026/reference_lists.py
Needs: openpyxl. Run audit_report.py first (it writes the CSVs this script reads)."""
import json, glob, os, csv, re, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, '..', '..', 'web') + '/'
OUT = os.path.join(HERE, 'WheatBase_Flagged_Records_Reference_List.xlsx')

# chromosome lengths in Mb as used by the page (index.html: CHR = RefSeq v1.0, ALEN['RefSeq v2.1'] = RefSeq v2.1)
L10 = {"1A": 594.1, "1B": 689.9, "1D": 495.5, "2A": 780.8, "2B": 801.3, "2D": 651.9, "3A": 750.8, "3B": 830.8, "3D": 615.6, "4A": 744.6, "4B": 673.6, "4D": 509.9, "5A": 709.8, "5B": 713.1, "5D": 566.1, "6A": 618.1, "6B": 720.9, "6D": 473.6, "7A": 736.7, "7B": 750.6, "7D": 638.7}
L21 = {"1A": 598.6, "1B": 700.4, "1D": 498.6, "2A": 787.2, "2B": 812.7, "2D": 656.4, "3A": 754.0, "3B": 851.9, "3D": 619.5, "4A": 754.2, "4B": 673.7, "4D": 514.9, "5A": 713.3, "5B": 714.8, "5D": 569.9, "6A": 622.6, "6B": 731.1, "6D": 495.3, "7A": 744.5, "7B": 764.1, "7D": 642.8}

def num(v):
    try:
        return float(v)
    except Exception:
        return None

def rd(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return list(csv.DictReader(f))

# ---- sources (citation, DOI) : page bundle has all of them, seed files are the fallback
SRC = json.load(open(W + 'fast/sources.json', encoding='utf-8'))
SEED = {}
for f in sorted(glob.glob(W + 'seed_*.json')):
    d = json.load(open(f, encoding='utf-8'))
    for k, v in (d.get('sources') or {}).items():
        SRC.setdefault(k, v)
    for r in d['reports']:
        SEED[(os.path.basename(f), r['id'])] = r

def cite(k):
    s = SRC.get(k) or {}
    return s.get('citation') or '(no citation in the atlas)', s.get('url') or '', s.get('short') or k

# ---- page bundles: which records the page shows, and the 1-50 kb group as the page holds it
cols = collections.defaultdict(list)
tab = None
import sys; sys.path.insert(0, W + '../curation/fastload_dec2026'); import fastio  # the bundles are packed (.json.gz.txt)
for f in fastio.files(W + 'fast', 'core0*.json'):
    d = fastio.load(f)
    if 'tab' in d:  # the lookup tables are stored in the first shard
        tab = d['tab']
    for k in ('id', 'name', 'cls', 'dis', 'chr', 'ref', 'src', 'start', 'end', 'peak', 'marker'):
        cols[k] += d[k]
ON_PAGE = set(cols['id'])

# ---- group A: stray single-word names
A = []
for r in rd('stray_word_names_review.csv'):
    A.append(dict(id=r['id'], src=r['source'], chr=r['chr'], name=r['name'], marker=r['marker'], cls=r['trait_class'], trait=r['trait_as_reported']))

# ---- group B: positions beyond the chromosome end, tested against the length of the record's own assembly
B = []
for r in rd('position_beyond_chromosome_end.csv'):
    rec = SEED.get((r['seed_file'], r['id'])) or {}
    ref = r['ref']
    tbl = L10 if ref in ('RefSeq v1.0', 'RefSeq v1.x') else L21
    B.append(dict(id=r['id'], src=r['source'], chr=r['chr'], name=r['name'], marker=rec.get('marker') or '', ref=ref,
                  field=r['field'], val=float(r['value_Mb']), length=tbl[r['chr']],
                  allfields={k: rec.get(k) for k in ('peak', 'start', 'end')}))

# ---- group C: negative PVE and start after end
C = []
for r in rd('negative_pve.csv'):
    rec = SEED.get((r['seed_file'], r['id'])) or {}
    C.append(dict(issue='Negative PVE', id=r['id'], src=r['source'], chr=rec.get('chr') or '', name=r['name'], ref=rec.get('ref') or '',
                  pve=r['pve'], start=rec.get('start'), end=rec.get('end')))
for r in rd('start_after_end.csv'):
    rec = SEED.get((r['seed_file'], r['id'])) or {}
    C.append(dict(issue='Start after end', id=r['id'], src=r['source'], chr=r['chr'], name=r['name'], ref=rec.get('ref') or '',
                  pve=rec.get('pve') or '', start=r['start'], end=r['end']))

# ---- group D: positions of 1 kb to 50 kb, read from the page bundles
D = []
for i, rid in enumerate(cols['id']):
    vals = {k: cols[k][i] for k in ('peak', 'start', 'end')}
    if any((x := num(v)) is not None and 0.001 <= x < 0.05 for v in vals.values()):
        D.append(dict(id=rid, src=tab['source'][cols['src'][i]], chr=tab['chr'][cols['chr'][i]], name=cols['name'][i], marker=cols['marker'][i] or '',
                      ref=tab['ref'][cols['ref'][i]], cls=tab['cls'][cols['cls'][i]], trait=tab['disease'][cols['dis'][i]], vals=vals))

# ---- workbook helpers
FONT = 'Arial'
HEAD = PatternFill('solid', start_color='1F4E78')
thin = Side(style='thin', color='BFBFBF')
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

def style_header(ws, row=1):
    for c in ws[row]:
        c.font = Font(name=FONT, bold=True, color='FFFFFF', size=10)
        c.fill = HEAD
        c.alignment = Alignment(wrap_text=True, vertical='center')
        c.border = BORDER

def finish(ws, widths, wrap_cols=(), last_row=None):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    last_row = last_row or ws.max_row
    for row in ws.iter_rows(min_row=2, max_row=last_row):
        for c in row:
            if c.font is None or not c.font.bold:
                c.font = Font(name=FONT, size=10, color=c.font.color if c.hyperlink else None, underline=c.font.underline if c.hyperlink else None)
            c.alignment = Alignment(wrap_text=(c.column in wrap_cols), vertical='top')
            c.border = BORDER
    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = f"A1:{get_column_letter(ws.max_column)}{last_row}"
    ws.row_dimensions[1].height = 32

def link(cell, url):
    if url:
        cell.value = url
        cell.hyperlink = url
        cell.font = Font(name=FONT, size=10, color='0563C1', underline='single')
    else:
        cell.value = 'no DOI or link in the atlas'

def examples(items, n=6):
    items = list(dict.fromkeys(items))
    return '; '.join(map(str, items[:n])) + (f'; and {len(items) - n} more' if len(items) > n else '')

wb = Workbook()
ws0 = wb.active
ws0.title = 'Summary'

def papers_sheet(code, recs_ws, by_src, extra_head, extra_fn, n_extra_formula=None):
    wp = wb.create_sheet(f'{code}_papers')
    head = ['No.', 'Reference', 'DOI / link', 'Source key', 'Flagged records'] + extra_head
    wp.append(head)
    style_header(wp)
    keys = sorted(by_src, key=lambda k: cite(k)[0].lower())
    for n, k in enumerate(keys, 1):
        c, u, s = cite(k)
        r = n + 1
        wp.append([n, c, None, k, f"=COUNTIF('{recs_ws.title}'!$B:$B,D{r})"] + extra_fn(k, by_src[k], r))
        link(wp.cell(row=r, column=3), u)
    return wp, len(keys)

# ============ A
A_rows = []
for r in sorted(A, key=lambda r: (cite(r['src'])[0].lower(), r['id'])):
    c, u, s = cite(r['src'])
    A_rows.append([r['id'], r['src'], s, None, r['chr'], r['name'], r['marker'], r['cls'], r['trait'], 'Yes' if r['id'] in ON_PAGE else 'No'])
wsA = wb.create_sheet('A_records')
wsA.append(['Record ID', 'Source key', 'Reference (short)', 'DOI / link', 'Chr', 'Name stored in atlas', 'Marker', 'Trait class', 'Trait as reported', 'Shown on the page'])
style_header(wsA)
for row, r in zip(A_rows, sorted(A, key=lambda r: (cite(r['src'])[0].lower(), r['id']))):
    wsA.append(row)
    link(wsA.cell(row=wsA.max_row, column=4), cite(r['src'])[1])
finish(wsA, [11, 24, 22, 38, 6, 16, 24, 28, 34, 10], wrap_cols=(9,))
byA = collections.defaultdict(list)
for r in A:
    byA[r['src']].append(r)
wpA, nA = papers_sheet('A', wsA, byA, ['Stray names found', 'Example record IDs'],
                       lambda k, rs, r: [examples([x['name'] for x in rs], 8), examples([x['id'] for x in rs], 5)])
finish(wpA, [5, 80, 38, 24, 9, 34, 36], wrap_cols=(2, 6, 7))

# ============ B
B_sorted = sorted(B, key=lambda r: (cite(r['src'])[0].lower(), r['id']))
wsB = wb.create_sheet('B_records')
wsB.append(['Record ID', 'Source key', 'Reference (short)', 'DOI / link', 'Chr', 'Name / marker stored in atlas', 'Assembly of the stored position', 'Field', 'Stored position (Mb)', 'Length of that chromosome in that assembly (Mb)', 'Overshoot (Mb)', 'Beyond the end of its own assembly', 'Shown on the page'])
style_header(wsB)
for r in B_sorted:
    n = wsB.max_row + 1
    wsB.append([r['id'], r['src'], cite(r['src'])[2], None, r['chr'], r['name'] or r['marker'], r['ref'], r['field'], r['val'], r['length'], f'=I{n}-J{n}', f'=IF(K{n}>1,"Yes","No")', 'Yes' if r['id'] in ON_PAGE else 'No'])
    link(wsB.cell(row=n, column=4), cite(r['src'])[1])
    wsB.cell(row=n, column=9).number_format = '0.00'
    wsB.cell(row=n, column=10).number_format = '0.0'
    wsB.cell(row=n, column=11).number_format = '0.00'
finish(wsB, [11, 24, 22, 38, 6, 30, 14, 8, 12, 16, 11, 14, 10], wrap_cols=(6, 10))
byB = collections.defaultdict(list)
for r in B:
    byB[r['src']].append(r)
wpB, nB = papers_sheet('B', wsB, byB, ['Beyond end of own assembly', 'Assemblies of the stored positions', 'Chromosomes', 'Largest overshoot (Mb)', 'Example record IDs'],
                       lambda k, rs, r: [f"=COUNTIFS('B_records'!$B:$B,D{r},'B_records'!$L:$L,\"Yes\")", examples([x['ref'] for x in rs]),
                                         examples(sorted({x['chr'] for x in rs})), round(max(x['val'] - x['length'] for x in rs), 2),
                                         examples([x['id'] for x in rs], 4)])
finish(wpB, [5, 80, 38, 24, 9, 14, 22, 20, 12, 30], wrap_cols=(2, 7, 8, 10))

# ============ C
C_sorted = sorted(C, key=lambda r: (r['issue'], cite(r['src'])[0].lower(), r['id']))
wsC = wb.create_sheet('C_records')
wsC.append(['Record ID', 'Source key', 'Reference (short)', 'DOI / link', 'Issue', 'Chr', 'Name stored in atlas', 'Assembly', 'PVE as stored', 'Start (Mb)', 'End (Mb)', 'Shown on the page'])
style_header(wsC)
for r in C_sorted:
    wsC.append([r['id'], r['src'], cite(r['src'])[2], None, r['issue'], r['chr'], r['name'], r['ref'], r['pve'], num(r['start']), num(r['end']), 'Yes' if r['id'] in ON_PAGE else 'No'])
    link(wsC.cell(row=wsC.max_row, column=4), cite(r['src'])[1])
finish(wsC, [11, 24, 22, 38, 16, 6, 40, 14, 12, 11, 11, 10], wrap_cols=(7,))
byC = collections.defaultdict(list)
for r in C:
    byC[r['src']].append(r)
wpC, nC = papers_sheet('C', wsC, byC, ['Issues', 'Example record IDs'],
                       lambda k, rs, r: [examples([f"{x['issue']} ({x['pve'] if x['issue'] == 'Negative PVE' else str(x['start']) + ' to ' + str(x['end']) + ' Mb'})" for x in rs], 9), examples([x['id'] for x in rs], 5)])
finish(wpC, [5, 80, 38, 24, 9, 60, 36], wrap_cols=(2, 6, 7))

# ============ D
D_sorted = sorted(D, key=lambda r: (cite(r['src'])[0].lower(), r['id']))
wsD = wb.create_sheet('D_records')
wsD.append(['Record ID', 'Source key', 'Reference (short)', 'DOI / link', 'Chr', 'Name stored in atlas', 'Marker', 'Class', 'Assembly of the stored position', 'Peak (Mb)', 'Start (Mb)', 'End (Mb)', 'Shown on the page'])
style_header(wsD)
for r in D_sorted:
    wsD.append([r['id'], r['src'], cite(r['src'])[2], None, r['chr'], r['name'], r['marker'], r['cls'], r['ref'], num(r['vals']['peak']), num(r['vals']['start']), num(r['vals']['end']), 'Yes'])
    link(wsD.cell(row=wsD.max_row, column=4), cite(r['src'])[1])
finish(wsD, [11, 24, 22, 38, 6, 36, 22, 8, 16, 11, 11, 11, 10], wrap_cols=(6, 7))
byD = collections.defaultdict(list)
for r in D:
    byD[r['src']].append(r)
def dvals(rs):
    out = []
    for x in rs:
        for k in ('peak', 'start', 'end'):
            v = num(x['vals'][k])
            if v is not None and 0.001 <= v < 0.05:
                out.append(f"{k} {v:g}")
    return examples(out, 6)
wpD, nD = papers_sheet('D', wsD, byD, ['Positions of 1 to 50 kb (Mb)', 'Assembly', 'Example record IDs'],
                       lambda k, rs, r: [dvals(rs), examples([x['ref'] for x in rs]), examples([x['id'] for x in rs], 5)])
finish(wpD, [5, 80, 38, 24, 9, 36, 22, 30], wrap_cols=(2, 6, 8))

# ============ Summary (formulas count from the sheets)
S = ws0
S['A1'] = 'WheatBase: records that need a check against the papers'
S['A1'].font = Font(name=FONT, bold=True, size=14)
S['A2'] = 'Reference lists for the four groups the Dec 2026 audit could not settle without the publications. Nothing in the atlas was changed for these groups.'
S['A2'].font = Font(name=FONT, size=10)
S.append([])
S.append(['Group', 'What was flagged', 'Records', 'Distinct papers', 'Papers sheet', 'Records sheet', 'What to check in the paper'])
style_header(S, 4)
rows = [
    ('A', 'Text-mined records whose name is a single English word such as "on", "from" or "locus"', "=COUNTA('A_records'!A:A)-1", f"=COUNTA('A_papers'!A:A)-1", 'A_papers', 'A_records',
     'Look up the true QTL, marker or locus name in the paper\'s table. If the row is not a real locus in the paper, it is extraction junk and can be removed.'),
    ('B', 'Stored position lies beyond the end of the chromosome (test: more than 1 Mb past the end of the chromosome in the record\'s own assembly)', "=COUNTA('B_records'!A:A)-1", f"=COUNTA('B_papers'!A:A)-1", 'B_papers', 'B_records',
     'Column L of B_records says whether the position is beyond the end of the chromosome in its own assembly. Check the position in the paper: wrong assembly, a bp value read as Mb, or a typing slip.'),
    ('C', 'Negative PVE values, and records with start after end', "=COUNTA('C_records'!A:A)-1", f"=COUNTA('C_papers'!A:A)-1", 'C_papers', 'C_records',
     'Negative PVE: usually an additive effect or a BLUP value read as PVE; check the PVE column of the paper\'s table. Start after end: swapped or misread interval ends.'),
    ('D', 'Position of 1 kb to 50 kb (peak, start or end below 0.05 Mb), probably unit slips', "=COUNTA('D_records'!A:A)-1", f"=COUNTA('D_papers'!A:A)-1", 'D_papers', 'D_records',
     'Check whether the paper gives these positions in Mb, kb or bp, or as a bin or marker index, and whether the assembly is the one stored.'),
]
for r in rows:
    S.append(list(r))
S.append([])
notes = [
    'Notes',
    'The "Flagged records" and "Beyond end of own assembly" columns on the papers sheets are live formulas over the records sheets, so they update if rows are deleted.',
    'Group B was first built with RefSeq v1.0 chromosome lengths for every record. Here each record is tested against the length of its own assembly (v1.0 lengths for RefSeq v1.0 and v1.x records, v2.1 lengths for RefSeq v2.1 and v2.0 records), so the count in column L is the number to check; the others are v1.0 versus v2.1 length differences.',
    'Column "Shown on the page": records that are in the page bundles. A few records exist only in the seed files and are not shown.',
    'Reference text and DOI links come from the atlas source list (web/fast/sources.json).',
]
for n in notes:
    S.append([n])
S['A' + str(S.max_row - len(notes) + 1)].font = Font(name=FONT, bold=True, size=10)
for row in S.iter_rows(min_row=5, max_row=8):
    for c in row:
        c.font = Font(name=FONT, size=10)
        c.alignment = Alignment(wrap_text=True, vertical='top')
        c.border = BORDER
for i, w in enumerate([8, 62, 10, 15, 14, 14, 80], 1):
    S.column_dimensions[get_column_letter(i)].width = w
for rr in range(5 + 4 + 1, S.max_row + 1):
    S.cell(row=rr, column=1).font = Font(name=FONT, size=10, bold=(rr == 5 + 4 + 1))
    S.merge_cells(start_row=rr, start_column=1, end_row=rr, end_column=7)
    S.cell(row=rr, column=1).alignment = Alignment(wrap_text=True, vertical='top')
    S.row_dimensions[rr].height = 30 if rr > 10 else 16

# sheet order: Summary, then each group's papers and records
order = ['Summary', 'A_papers', 'A_records', 'B_papers', 'B_records', 'C_papers', 'C_records', 'D_papers', 'D_records']
wb._sheets = [wb[n] for n in order]
wb.save(OUT)
print('saved', OUT)
print('records A,B,C,D:', len(A), len(B), len(C), len(D), ' papers:', nA, nB, nC, nD)
print('B beyond own assembly:', sum(1 for r in B if r['val'] - r['length'] > 1), 'of', len(B))
print('not on page: A', sum(r['id'] not in ON_PAGE for r in A), 'B', sum(r['id'] not in ON_PAGE for r in B), 'C', sum(r['id'] not in ON_PAGE for r in C))
print('sources without citation:', sorted({r['src'] for g in (A, B, C, D) for r in g if not (SRC.get(r['src']) or {}).get('citation')}))
print('sources without link:', len({r['src'] for g in (A, B, C, D) for r in g if not (SRC.get(r['src']) or {}).get('url')}))
