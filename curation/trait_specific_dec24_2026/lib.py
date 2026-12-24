"""Shared helpers for the 24 Dec 2026 'no generalised trait' pass (Glaucousness and cuticular wax, Spike and grain traits (trait not stated), Grain quality)."""
import json, glob, re, os, collections
WEB = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'web')) + '/'
TARGET = ["Glaucousness and cuticular wax", "Spike and grain traits (trait not stated)", "Grain quality"]
UMB = {'Spike & grain morphology', 'Grain & flour quality', 'Mineral / heavy metal trait'}   # umbrella labels of the extraction workbooks
def load_all():
    """-> list of (file, record), dict of source metadata"""
    out, meta = [], {}
    for f in sorted(glob.glob(WEB + 'seed_*.json')):
        d = json.load(open(f, encoding='utf-8'))
        rr = d['reports'] if isinstance(d, dict) else d
        if isinstance(d, dict): meta.update(d.get('sources', {}))
        for r in rr: out.append((os.path.basename(f), r))
    return out, meta
def cand(r):
    """trait wording the record itself carries (None if none)"""
    if r.get('trait'): return r['trait']
    m = re.match(r'trait as reported: ([^;]+)', r.get('evidence') or '')
    return m.group(1).strip() if m else None
def kind(r):
    c = cand(r)
    return 'none' if c is None else ('umbrella' if c in UMB else 'text')
