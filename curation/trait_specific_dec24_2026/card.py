"""Print a compact card for a source: title, abstract, record name shapes, wordings, sample notes. Usage: card.py SRC [SRC...] (prefix match)"""
import sys, re, collections, pickle, os, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
TXT = '/home/claude/work/txt/'
tg = pickle.load(open('/home/claude/work/tg.pkl', 'rb'))
bys = collections.defaultdict(list)
for f, r in tg: bys[r['source']].append(r)
def abstract(s, n=420):
    p = TXT + s + '.txt'
    if not os.path.exists(p): return '(no text on the Mac)'
    t = open(p, errors='replace').read(200000)
    t = re.sub(r'\s+', ' ', t)
    m = re.search(r'(Abstract|ABSTRACT|Summary|SUMMARY|Key message)', t)
    i = m.start() if m else 300
    return t[i:i + n]
def shape(n): return re.sub(r'\d+', '#', n or '')[:22]
def card(s):
    L = bys[s]
    print('=' * 3, s, len(L), 'rec')
    print('ABS:', abstract(s))
    print('WORD:', collections.Counter(lib.cand(r) for r in L).most_common(6))
    print('SHAPE:', collections.Counter(shape(r.get('name')) for r in L).most_common(8))
    print('CLS:', dict(collections.Counter(r['disease'][:14] for r in L)))
    seen = set()
    k = 0
    for r in L:
        key = shape(r.get('name'))
        if key in seen: continue
        seen.add(key); k += 1
        print('  *', r.get('name'), '|', (r.get('note') or '')[:150].replace('\n', ' '))
        if k >= 3: break
if __name__ == '__main__':
    allk = sorted(bys, key=lambda x: -len(bys[x]))
    for a in sys.argv[1:]:
        for s in allk:
            if s.startswith(a) or s.endswith(a) or a in s: card(s)
