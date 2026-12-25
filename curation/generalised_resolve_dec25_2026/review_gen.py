"""Show the evidence (table caption, or title and abstract start) behind each caption / single-trait-paper decision. Usage: review_gen.py decisions.csv [min_records]"""
import sys, os, csv, glob, json, collections, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gen_engine as G
recs = {}
for fn in sorted(glob.glob('/home/claude/work/d8/dump/part*.json')):
    for r in json.load(open(fn)): recs[r['id']] = r
rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8')))
cap = [r for r in rows if r['How read'] in ('table caption', 'single-trait paper (title and abstract)')]
by = collections.OrderedDict()
for r in cap: by.setdefault((r['Source'], r['Atlas class'], r['How read'][:5]), []).append(r)
for (s, cl, h), v in by.items():
    r0 = recs.get(v[0]['Atlas id'].split('-t')[0])
    print(f'== {s} | {cl} | {h} | {len(v)} rec | e.g. {v[0]["Locus"]}')
    if not r0: print('   (record missing)'); continue
    if h == 'table':
        caps = [c for c in G.captions_for(r0) if G.LOCUS.search(c)]
        for c in dict.fromkeys(caps): print('   CAP:', c[:200])
    else:
        head, ab = G.paper_head(s); print('   TITLE:', head[:170]); print('   ABS:', ab[:300])
