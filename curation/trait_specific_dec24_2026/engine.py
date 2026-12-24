"""Assign one specific trait class per record from (1) its own clean wording, (2) per-source rules, (3) the QTL-name code, (4) trait codes in the paper's table rows."""
import sys, re, collections, pickle
sys.path.insert(0, '.')
import lib, alias, abbr, lines, join, atlas_dis as dis
try:
    import rules as R
except ImportError:
    R = None
RULES = getattr(R, 'RULES', {}) if R else {}
GENERIC_NAME = re.compile(r'^[qQ]\.?\s?([A-Za-z]{1,8}?)(?:[|/][A-Za-z]+)?(?:[.\-_ (]|\d)')
_ctx = {}
def ctx(sid):
    if sid in _ctx: return _ctx[sid]
    rule = RULES.get(sid, {})
    lex = {}
    for ab, v in abbr.harvest(sid).items():
        full = v[0][0]
        c = alias.lookup(full) or alias.lookup(re.sub(r'^(and|the|of|or)\s+', '', full))
        if c: lex[ab] = (c, full)
    for ab, v in rule.get('codes', {}).items():
        lex[ab] = (v[0], v[1] if len(v) > 1 else v[0]) if isinstance(v, tuple) else (v, v)
    for ab in rule.get('drop', ()): lex.pop(ab, None)
    ci = {k.lower(): v for k, v in lex.items()}
    c = dict(rule=rule, lex=lex, lexl=ci, ix=lines.index(sid) if rule.get('mode', 'both') != 'name' else None)
    _ctx[sid] = c
    return c
NOTEW = re.compile(r'\(trait as reported:\s*([^)]{1,80})\)')
def clean_wording(r):
    k = lib.kind(r)
    if k == 'text':
        cl = alias.lookup(lib.cand(r))
        if cl: return cl
    m = NOTEW.search(r.get('note') or '')
    if m and m.group(1).strip() not in lib.UMB:
        return alias.lookup(m.group(1))
    return None
def decode_name(c, r):
    nm = r.get('name') or ''
    m = GENERIC_NAME.match(nm)
    if not m: return None
    code = m.group(1)
    if code in c['lex']: return c['lex'][code]
    # codes like Gpc, Gw: case-insensitive match against the paper's lexicon
    if code.lower() in c['lexl']: return c['lexl'][code.lower()]
    return None
_blocks = {}
def join_trait(sid, r, loose=False):
    if sid not in _blocks: _blocks[sid] = join.parse(sid)
    ks = join.keys_of(r)
    cls = collections.OrderedDict(); unm = []
    for t, prov, row in join.lookup(_blocks[sid], ks):
        if 'col "' not in prov and not loose: continue
        cl = alias.lookup(t)
        if cl: cls.setdefault(cl, (t.replace('\xa0', ' '), prov))
        elif t and 'col "' in prov: unm.append(t.replace('\xa0', ' ').strip())
    if not cls and unm:
        return ('UNMAPPED', sorted(set(unm))[:3])
    if 1 <= len(cls) <= 4:
        return [(cl, t, prov) for cl, (t, prov) in cls.items()]
    return None
def resolve(r):
    """-> (list of (class, label, how), reason_if_empty)"""
    sid = r['source']; c = ctx(sid); rule = c['rule']
    if rule.get('skip'): return [], rule['skip']
    # 0a. rules that give the trait by record id (id order follows the paper's table sections, checked against the marker names) or by record name
    rid = r.get('id') or ''
    if rid in rule.get('byid', {}):
        d = rule['byid'][rid]; return [(d[0], d[1] if len(d) > 1 else d[0], 'table section of the paper')], ''
    for lo, hi, *v in rule.get('idrange', []):
        if rid[:3] == lo[:3] and lo <= rid <= hi:
            return [(v[0], v[1] if len(v) > 1 else v[0], 'table section of the paper')], ''
    mm = rule.get('markermap', {})
    if (r.get('name') or '') in mm:
        d = mm[r['name']]
        if isinstance(d, list): return [(x[0], x[1] if len(x) > 1 else x[0], 'trait code used as the QTL name in the paper') for x in d], ''
        return [(d[0], d[1] if len(d) > 1 else d[0], 'trait code used as the QTL name in the paper')], ''
    for rx, lst in rule.get('notemulti', []):
        if re.search(rx, r.get('note') or ''):
            return [(x[0], x[1] if len(x) > 1 else x[0], 'record note (several traits named by the paper)') for x in lst], ''
    if rule.get('multi'):
        return [(x[0], x[1] if len(x) > 1 else x[0], 'record note (several traits named by the paper)') for x in rule['multi']], ''
    # 0. the record's wording is a code defined in this paper
    w0 = (lib.cand(r) or '').strip()
    if w0 and w0 in c['lex'] and not rule.get('ignore_wording'):
        cl, full = c['lex'][w0]; return [(cl, full, 'record wording (paper code ' + w0 + ')')], ''
    # 1. own wording
    if not rule.get('ignore_wording'):
        cl = clean_wording(r)
        if cl:
            m = NOTEW.search(r.get('note') or '')
            return [(cl, lib.cand(r) or (m.group(1).strip() if m else cl), 'record wording')], ''
    # 1b. wording that carries a code inside it (e.g. BLINK.E_Y1_LP): rule 'wordcode' regex with group 1 = code, looked up in the rule's codes
    if rule.get('wordcode'):
        w = lib.cand(r) or ''
        out = []
        for part in re.split(r',\s*', w):
            mm = re.match(rule['wordcode'], part.strip())
            if mm and mm.group(1) in c['lex']:
                cl, full = c['lex'][mm.group(1)]
                if cl not in [o[0] for o in out]: out.append((cl, full, 'record wording code ' + mm.group(1)))
        if out and (len(out) == 1 or rule.get('split')): return out, ''
    # 2. rules
    if 'default' in rule:
        d = rule['default']; return [(d[0], d[1] if len(d) > 1 else d[0], 'single-trait paper')], ''
    for rx, *v in rule.get('name', []):
        if re.search(rx, r.get('name') or ''): return [(v[0], v[1] if len(v) > 1 else v[0], 'record name')], ''
    for rx, *v in rule.get('note', []):
        mm = re.search(rx, r.get('note') or '')
        if mm:
            if v[0] == 'GROUP1':
                cl = alias.lookup(mm.group(1))
                if cl: return [(cl, mm.group(1).strip(), 'record note')], ''
                continue
            return [(v[0], v[1] if len(v) > 1 else v[0], 'record note')], ''
    mode = rule.get('mode', 'both')
    # 3. QTL-name code
    if mode in ('both', 'name'):
        d = decode_name(c, r)
        if d: return [(d[0], d[1], 'QTL name code')], ''
    # 3b. a Trait column of the paper's own sheet/docx table, joined on the marker or QTL name
    if rule.get('join', True) and mode != 'name':
        jh = join_trait(sid, r, rule.get('join_loose', False))
        if isinstance(jh, tuple):
            lx = [(c['lex'][t.strip()][0], c['lex'][t.strip()][1], 'column code') for t in jh[1] if t.strip() in c['lex']]
            if lx: return [(cl, lab, 'table column: ' + how) for cl, lab, how in lx], ''
            return [], 'trait column wording not in alias: ' + ' | '.join(jh[1])
        if jh: return [(cl, t, 'table column: ' + prov) for cl, t, prov in jh], ''
    # 4. table rows
    if mode in ('both', 'line'):
        codes = set(c['lex'])
        h = lines.code_hits(sid, r, codes, use=('name',), ix=c['ix']) or lines.code_hits(sid, r, codes, use=('name', 'marker', 'note'), ix=c['ix'])
        cls = collections.OrderedDict()
        for k, n in h.most_common():
            cls.setdefault(c['lex'][k][0], (c['lex'][k][1], k, n))
        if len(cls) == 1:
            (cl, (full, k, n)), = cls.items(); return [(cl, full, 'table row code ' + k)], ''
        if 1 < len(cls) <= rule.get('maxsplit', 5) and rule.get('split'):
            return [(cl, full, 'table row code ' + k) for cl, (full, k, n) in cls.items()], ''
        if len(cls) > 1: return [], 'several traits in table rows: ' + ', '.join(cls)
    # 4a. the row starts with the trait name in words (Giraldo-type tables)
    if rule.get('lead', True):
        cl = collections.OrderedDict()
        for n, w, pre in lines.lead_wordings(sid, r):
            for cand in (w, pre):
                if len(cand) < 3: continue
                a = alias.lookup(cand)
                if a: cl.setdefault(a, cand); break
        if len(cl) == 1:
            (a, w), = cl.items(); return [(a, w, 'table row wording')], ''
    # 4b. records whose name is not a usable key: rows holding the record's own PVE and p-value
    if rule.get('numrow'):
        h2, nl = lines.numeric_row_hits(sid, r, set(c['lex']))
        cls = collections.OrderedDict()
        for k, n in h2.most_common(): cls.setdefault(c['lex'][k][0], (c['lex'][k][1], k, n))
        if len(cls) == 1 and nl >= 1:
            (cl, (full, k, n)), = cls.items(); return [(cl, full, 'table row (PVE and p-value) code ' + k)], ''
    return [], 'no trait found in paper text'
