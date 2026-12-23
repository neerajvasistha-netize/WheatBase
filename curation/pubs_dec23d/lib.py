"""Shared helpers for the 23 Dec 2026 trait-name corrections (see README.md)."""
import os, json, glob, re, copy, collections, hashlib, colorsys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); WEB = ROOT + '/web/'
def _fmt(d, t):
    for ea in (False, True):
        for sep in (None, (',', ':')):
            if json.dumps(d, ensure_ascii=ea, **({'separators': sep} if sep else {})) == t.rstrip('\n'): return ea, sep
    raise AssertionError('cannot round-trip')
class Seeds:
    """every seed file, with the exact JSON formatting used to write it back"""
    def __init__(self):
        self.f = {}; self.idx = collections.defaultdict(list)
        for fn in sorted(glob.glob(WEB + 'seed_*.json')):
            t = open(fn, encoding='utf-8').read(); d = json.loads(t)
            if not isinstance(d.get('reports'), list): continue
            self.f[fn] = (d, _fmt(d, t))
            for r in d['reports']: self.idx[r['id']].append((fn, r))
    def src(self, source): return [(fn, r) for fn, (d, _) in self.f.items() for r in d['reports'] if r.get('source') == source]
    def copies(self, rid): return self.idx[rid]
    def full(self, rid): return [(fn, r) for fn, r in self.idx[rid] if 'disease' in r]  # the complete record(s); seed_exasm*.json hold only asm/country/locx/species overlays
    def add(self, fn, rec): self.f[fn][0]['reports'].append(rec); self.idx[rec['id']].append((fn, rec))
    def remove(self, rid):
        for fn, r in self.idx.pop(rid, []):
            d = self.f[fn][0]; d['reports'] = [x for x in d['reports'] if x is not r]
    def write(self, only=None):
        n = 0
        for fn, (d, (ea, sep)) in self.f.items():
            new = json.dumps(d, ensure_ascii=ea, **({'separators': sep} if sep else {}))
            if new != open(fn, encoding='utf-8').read().rstrip('\n'): open(fn, 'w', encoding='utf-8').write(new); n += 1
        return n
def colour_fn(ix):
    a = ix.index('const DIS=['); b = ix.index('];', a)
    used = set(re.findall(r'"(#[0-9a-fA-F]{6})"', ix[a:b])); have = set(re.findall(r'\["([^"]+)","#', ix[a:b]))
    def colour(name):
        h = int(hashlib.md5(name.encode()).hexdigest(), 16)
        for k in range(400):
            hue = ((h >> 3) + k * 37) % 360 / 360
            c = '#%02x%02x%02x' % tuple(int(255 * v) for v in colorsys.hls_to_rgb(hue, 0.42 + ((h >> 11) % 5) * 0.03, 0.55))
            if c not in used: used.add(c); return c
    return a, b, have, colour
def add_classes(ix, classes):
    """classes: {name: section}; returns new index.html text"""
    a, b, have, colour = colour_fn(ix)
    add = ''.join(',["%s","%s","%s"]' % (c, colour(c), s) for c, s in classes.items() if c not in have)
    return ix[:b] + add + ix[b:], [c for c in classes if c not in have]
def fresh(r, new_id, **ch):
    n = copy.deepcopy(r); n['id'] = new_id; n.update(ch); return n
_R = None
def relift():
    global _R
    if _R is None:
        import sys
        P = ROOT + '/curation/pangenome_anchors_dec2026'; sys.path.insert(0, P); cwd = os.getcwd(); os.chdir(P)
        import relift as R; os.chdir(cwd); _R = R
    return _R
def put_v1(r, ch, s, e=None):
    """place a record on RefSeq v1.0 (Mb), lift to v2.1 and the 13 cultivars (as in curation/papers_dec23_2026/build.py)"""
    R = relift(); iv = e is not None and e != s; r['chr'] = ch; r['ref'] = 'RefSeq v1.0'
    if iv: r['start'], r['end'], r['peak'] = s, e, None
    else: r['start'], r['end'], r['peak'] = None, None, s
    res = R.L.lift(ch, s, e if iv else s, R.anc, R.v21); o = {'chr': res.get('chr'), 'flag': res['flag']}
    if 'start' in res: o.update({'start': res['start'], 'end': res['end']} if iv else {'peak': res['start']})
    r['asm'] = {'RefSeq v1.0': {'chr': ch, 'flag': 'as_reported', **({'start': s, 'end': e} if iv else {'peak': s})}, 'RefSeq v2.1': o}
    R.fix(r)
def unplace(r):
    r['start'] = r['end'] = r['peak'] = None; r['asm'] = {}
def set_paper_note(S, pid, extra, **fields):
    """paper-list entry PA_<source> (stored among the 'reports' of seed_ab01.json): notes = record count after the correction + what was corrected"""
    src = pid[3:]; n = len({r['id'] for fn, r in S.src(src)})
    for fn, r in S.idx[pid]:
        r['notes'] = f'{n} records. {extra}'; r.update(fields); return True
    raise AssertionError('no paper entry ' + pid)
