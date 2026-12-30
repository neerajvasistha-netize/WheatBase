"""Curation note for a record placed by place_new.py."""
import re
TAG='map placement, 30 Dec 2026'
def one(how):
    m=re.match(r'^interpolated on the (\S+) ([\d.]+) cM, (.*)$',how)
    if m: return f'interpolated on the {m.group(1)}{"" if m.group(1).lower().endswith("map") else " map"} at {m.group(2)} cM, {m.group(3)}'
    if how.startswith('position table (') and how.endswith(')'): return 'position table: '+how[len('position table ('):-1]
    return how
def build(pts,alltoks):
    done=[p[0] for p in pts]
    s='; '.join(f'{p[0]} ({one(p[3])})' for p in pts[:4])
    if len(pts)>4: s+=f'; and {len(pts)-4} more'
    miss=[t for t in alltoks if t not in done]
    t=f'placed on RefSeq v1.0 from {s}'
    if miss: t+=f'; not positioned: {", ".join(miss[:3])}'+(' ...' if len(miss)>3 else '')
    return t+f' ({TAG})'
