"""Join atlas records to rows of the paper's own tables (supplementary sheets, docx tables) found in the extracted text of each source,
and read the trait of that row (a Trait/Phenotype column, or the section label above it). Produces candidate wordings, never class decisions."""
import re, os, collections
TXT = '/home/claude/work/txt/'
TRAITHDR = re.compile(r'^(trait|traits|phenotype|phenotypes|character|characters|characteristic|trait name|trait/environment|trait \(abbreviation\)|trait abbreviation|trait_name|attribute|parameter|quality trait|quality traits)$', re.I)
def parse(sid):
    """-> list of blocks: {'kind': 'sheet'|'table'|'pdf', 'name': str, 'rows': [[cells]]}"""
    p = TXT + sid + '.txt'
    if not os.path.exists(p): return []
    blocks = []; cur = None; pdf = None
    for line in open(p, errors='replace'):
        line = line.rstrip('\n')
        if line.startswith('### '):
            pdf = {'kind': 'pdf', 'name': line[4:300], 'rows': []}; blocks.append(pdf); cur = None
        elif line.startswith('--- SHEET '):
            cur = {'kind': 'sheet', 'name': line[10:], 'rows': []}; blocks.append(cur); pdf = None
        elif line.startswith('--- TABLE '):
            cur = {'kind': 'table', 'name': line[10:], 'rows': []}; blocks.append(cur); pdf = None
        elif line.startswith('--- zip member') or line.startswith('--- '):
            cur = None
        elif cur is not None:
            cur['rows'].append(line.split('\t'))
        elif pdf is not None:
            pdf['rows'].append([line])
    return blocks
def keys_of(r):
    ks = []
    for x in (r.get('name'), r.get('marker')):
        if x: ks.append(x.strip())
    n = r.get('note') or ''
    for m in re.finditer(r'(?:Peak marker|SNP|Marker|Flanking markers?)[:\s]+([^.;]+)', n):
        for t in re.split(r'\s+-\s+|,|/|\s{2,}| and ', m.group(1)): ks.append(t.strip())
    out = []
    for k in ks:
        k = k.strip(' ()')
        if len(k) >= 4 and not re.fullmatch(r'[1-7][ABD][SL]?(\.\d+)?', k) and k not in out: out.append(k)
    return out
def hdr_index(rows, i):
    """header row = nearest row above i (within 60 rows) with a trait-like header cell; returns (hdr_row_idx, col)"""
    for j in range(i, max(-1, i - 80), -1):
        for c, cell in enumerate(rows[j]):
            if TRAITHDR.match(cell.strip()): return j, c
    return None, None
def trait_of_row(blk, i):
    rows = blk['rows']
    j, c = hdr_index(rows, i)
    if j is not None and c is not None:
        # value in column c on row i; blank -> forward fill upward until the header
        for k in range(i, j, -1):
            if c < len(rows[k]) and rows[k][c].strip(): return rows[k][c].strip(), f'{blk["kind"]} {blk["name"][:40]} col "{rows[j][c].strip()}"'
    # section style: first cell non-empty on a row whose other cells are empty, above the row
    for k in range(i, max(-1, i - 80), -1):
        cells = [x.strip() for x in rows[k]]
        if cells and cells[0] and not any(cells[1:]) and len(cells[0]) < 80: return cells[0], f'{blk["kind"]} {blk["name"][:40]} section row'
        if cells and not cells[0] and any(cells): continue
    # first column forward fill (trait in the first column, blank on continuation rows)
    for k in range(i, max(-1, i - 80), -1):
        if rows[k] and rows[k][0].strip(): return rows[k][0].strip(), f'{blk["kind"]} {blk["name"][:40]} first column'
    return None, None
def lookup(blocks, keys):
    """-> list of (trait wording, provenance, row text) for table rows holding any key as an exact cell"""
    out = []
    for blk in blocks:
        if blk['kind'] == 'pdf': continue
        for i, row in enumerate(blk['rows']):
            cells = [x.strip() for x in row]
            if any(k in cells for k in keys):
                t, prov = trait_of_row(blk, i)
                if t: out.append((t, prov, '\t'.join(cells)[:160]))
    return out
