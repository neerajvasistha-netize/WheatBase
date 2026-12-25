import sys, re, csv, json, glob, collections, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oa_engine as E
import alias, lines
left = {r[0] for r in list(csv.reader(open('left_unchanged.csv', encoding='utf-8')))[1:]}
recs = {}
for fn in sorted(glob.glob('/home/claude/work/d8/dump/part*.json')):
    for r in json.load(open(fn)): recs[r['id']] = r
CAP = re.compile(r'^\s*(Supplementary\s+)?(Table|TABLE|Tab\.)\s*S?\d+', re.I)
def phrases(cap):
    ws = re.findall(r"[A-Za-z][A-Za-z\-']*", cap)
    out = []
    for n in range(5, 0, -1):
        for i in range(len(ws) - n + 1):
            out.append(' '.join(ws[i:i + n]))
    return out
def cap_traits(sid, r):
    c = E.ctx(sid); ix = c['ix'] or lines.index(sid); LL = lines.lines_of(sid)
    ks = [k for k in (r.get('name'), r.get('marker')) if k and len(k) >= 4]
    res = collections.OrderedDict()
    for n in lines.hits(sid, ks, ix)[:3]:
        kind, bn, i, t = LL[n]
        for j in range(n, max(-1, n - 90), -1):
            if CAP.match(LL[j][3]) and LL[j][1] == bn:
                cap = LL[j][3]
                # caption may continue on next 2 lines
                cap = ' '.join(LL[k][3] for k in range(j, min(len(LL), j + 3)) if LL[k][1] == bn)
                cl = collections.OrderedDict()
                for ph in phrases(cap):
                    if len(ph) < 5: continue
                    a = alias.lookup(ph)
                    if a and a not in E.CONDITION: cl.setdefault(a, ph)
                if cl: res[cap[:110]] = cl
                break
    return res
if __name__ == '__main__':
    tot = collections.Counter(); ex = {}
    for rid in left:
        r = recs.get(rid)
        if not r: continue
        cts = cap_traits(r['source'], r)
        if not cts: tot['none'] += 1; continue
        allcl = collections.OrderedDict()
        for cap, cl in cts.items():
            for a, ph in cl.items(): allcl[a] = ph
        if len(allcl) == 1:
            tot['one'] += 1; ex.setdefault((r['source'], list(cts)[0], list(allcl)[0]), 0); ex[(r['source'], list(cts)[0], list(allcl)[0])] += 1
        else: tot['several'] += 1
    print(tot)
    for (s, cap, a), n in sorted(ex.items(), key=lambda x: -x[1])[:60]: print(n, s[:28], '|', cap[:80], '->', a)
