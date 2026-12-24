"""Find the lines of a paper's extracted text (PDF pages, sheets, docx tables) that mention a record's marker/name, with preceding context lines."""
import re, collections, pickle, sys
sys.path.insert(0, '.')
import join
_cache = {}
def lines_of(sid):
    if sid in _cache: return _cache[sid]
    L = []
    for b in join.parse(sid):
        for i, row in enumerate(b['rows']):
            L.append((b['kind'], b['name'][:50], i, '\t'.join(row) if b['kind'] != 'pdf' else row[0]))
    _cache[sid] = L
    return L
def index(sid):
    """token -> list of line numbers (global index into lines_of)"""
    ix = collections.defaultdict(list)
    for n, (k, bn, i, t) in enumerate(lines_of(sid)):
        for tok in set(re.findall(r'[A-Za-z0-9_.\-]{4,}', t)):
            ix[tok].append(n)
    return ix
def hits(sid, keys, ix=None):
    ix = ix or index(sid)
    out = []
    for k in keys:
        if k in ix:
            out += ix[k]
    return sorted(set(out))

NUM = re.compile(r'(?<![A-Za-z_])[-+]?\d+(?:[.,]\d+)?(?:[eE][-+]?\d+)?(?![A-Za-z_])')
def table_like(kind, text):
    return kind != 'pdf' or len(NUM.findall(text)) >= 3
def _nums(t):
    out = []
    for m in re.finditer(r'(?<![A-Za-z_])[-+]?\d+(?:[.,]\d+)?(?:[eE][-+]?\d+)?(?![A-Za-z_])', t):
        try: out.append(float(m.group(0).replace(',', '.')))
        except ValueError: pass
    return out
def _score(rec, t):
    """how many of the record's own numbers (PVE, p-value, LOD) occur in a table line"""
    ns = _nums(t); sc = 0
    vals = []
    try: vals.append(('pve', float(str(rec.get('pve')).strip('%'))))
    except (TypeError, ValueError): pass
    m = re.search(r'[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?', str(rec.get('stat') or '').replace('P ', '').replace('p ', ''))
    if m:
        try: vals.append(('p', float(m.group(0))))
        except ValueError: pass
    for kind, v in vals:
        for x in ns:
            if kind == 'pve' and v and abs(x - v) < 0.006 * max(1, abs(v) / 10): sc += 1; break
            if kind == 'p' and v and v < 0.05 and abs(x - v) <= abs(v) * 0.011: sc += 1; break
    return sc
def code_hits(sid, rec, codes, use=('name', 'marker', 'note'), ix=None, carry=True):
    """codes: set of abbreviations. -> Counter of code -> number of table-like lines mentioning the record's keys that contain the code token.
    Rows are narrowed to those that also hold the record's own PVE / p-value when that tells rows apart; a code printed only on the first row of a block is carried down."""
    import join
    ix = ix or index(sid); LL = lines_of(sid)
    ks = []
    if 'name' in use and rec.get('name'): ks.append(rec['name'].strip())
    if 'marker' in use and rec.get('marker'): ks.append(rec['marker'].strip())
    if 'note' in use: ks += [k for k in join.keys_of(rec) if k not in ks]
    ks = [k for k in ks if len(k) >= 4]
    per = []
    for n in hits(sid, ks, ix):
        kind, bn, i, t = LL[n]
        if not table_like(kind, t): continue
        found = []
        for tok in set(re.split(r'[^A-Za-z0-9*]+', t)):
            if tok in codes: found.append(tok)
            elif len(tok) > 2 and tok[0] in 'Qq' and tok[1:] in codes: found.append(tok[1:])
            elif len(tok) > 2 and tok[-1].islower() and tok[:-1] in codes and tok[:-1].isupper(): found.append(tok[:-1])
        if not found and carry:
            k = n - 1; steps = 0
            while k >= 0 and steps < 60:
                kd, bn2, i2, t2 = LL[k]
                if kd != kind or bn2 != bn: break
                ts = t2.strip()
                if re.match(r'(TABLE|Table|Fig|FIGURE|Figure|Supplementary)\b', ts): break
                if ts:
                    steps += 1
                    first = re.split(r'[^A-Za-z0-9*]+', ts)[0]
                    f2 = first[:-1] if len(first) > 2 and first[-1].islower() and first[:-1].isupper() else first
                    if table_like(kd, t2) and (first in codes or f2 in codes):
                        found.append(first if first in codes else f2); break
                k -= 1
        per.append((n, t, found, _score(rec, t)))
    if per:
        top = max(p[3] for p in per)
        if top > 0 and any(p[3] < top for p in per): per = [p for p in per if p[3] == top]
    c = collections.Counter()
    for n, t, found, sc in per:
        for f in found: c[f] += 1
    return c

def numeric_row_hits(sid, rec, codes):
    """for records whose name is no usable key: table rows that hold the record's own PVE and p-value (both), with the block's trait code carried down"""
    LL = lines_of(sid); c = collections.Counter(); n_lines = 0
    for n, (kind, bn, i, t) in enumerate(LL):
        if not table_like(kind, t): continue
        if _score(rec, t) < 2: continue
        n_lines += 1
        found = [tok for tok in re.split(r'[^A-Za-z0-9*]+', t) if tok in codes]
        if not found:
            k = n - 1; steps = 0
            while k >= 0 and steps < 60:
                kd, bn2, i2, t2 = LL[k]
                if kd != kind or bn2 != bn: break
                ts = t2.strip()
                if re.match(r'(TABLE|Table|Fig|FIGURE|Figure|Supplementary)\b', ts): break
                if ts:
                    steps += 1
                    first = re.split(r'[^A-Za-z0-9*]+', ts)[0]
                    if table_like(kd, t2) and first in codes: found.append(first); break
                k -= 1
        for f in set(found): c[f] += 1
    return c, n_lines

def lead_wordings(sid, rec, use=('name', 'marker')):
    """text that precedes the record's key on table-like lines (the trait name when rows start with it) -> list of (line no, text)"""
    LL = lines_of(sid); ix = index(sid)
    ks = []
    if 'name' in use and rec.get('name'): ks.append(rec['name'].strip())
    if 'marker' in use and rec.get('marker') and rec['marker'] not in ks: ks.append(rec['marker'].strip())
    ks = [k for k in ks if len(k) >= 4]
    out = []
    for n in hits(sid, ks, ix):
        kind, bn, i, t = LL[n]
        if not table_like(kind, t): continue
        pos = min([t.find(k) for k in ks if k in t] or [-1])
        if pos <= 0: continue
        pre = t[:pos]
        pre = re.sub(r'\s{2,}', '  ', pre.replace('\t', '  ')).strip()
        # trait text = the first cell of the row (before a run of two or more spaces) or the whole prefix when it is one cell
        cells = [x for x in re.split(r'\s{2,}', pre) if x.strip()]
        if cells: out.append((n, cells[0].strip(), pre))
        else:
            # continuation row: the trait cell is blank, so take the nearest row above that starts with text
            k = n - 1; steps = 0
            while k >= 0 and steps < 25:
                kd, bn2, i2, t2 = LL[k]
                if kd != kind or bn2 != bn: break
                ts = t2.strip()
                if re.match(r'(TABLE|Table|Fig|FIGURE|Figure|Supplementary)\b', ts): break
                if ts:
                    steps += 1
                    st = re.sub(r'\s{2,}', '  ', t2.replace('\t', '  ')).strip()
                    c2 = [x for x in re.split(r'\s{2,}', st) if x.strip()]
                    if c2 and table_like(kd, t2) and not re.search(r'\d', c2[0]):
                        # the first cell must sit at the same left margin as this continuation row's text is NOT required; the lead text is the row's first cell
                        if len(t2) - len(t2.lstrip()) <= len(t) - len(t.lstrip()):
                            out.append((n, c2[0].strip(), st)); break
                k -= 1
    return out
