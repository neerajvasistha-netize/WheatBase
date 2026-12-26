"""Card per source for the records that are still in a general class: paper title, abstract start, the table captions above the lines that hold the records, and a sample row.
Usage: python3 -I card2.py CLASS_PREFIX [SRC ...]   (reads left_unchanged.csv of this folder and the record dump /home/claude/work/d8/dump)"""
import sys, os, re, csv, glob, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.abspath(HERE + '/../trait_specific_dec24_2026')
sys.path.insert(0, ENG); os.chdir(ENG)
import lines, join
recs = {}
for fn in sorted(glob.glob('/home/claude/work/d8/dump/part*.json')):
    for r in json.load(open(fn)): recs[r['id']] = r
left = list(csv.reader(open(HERE + '/left_unchanged_r3.csv', encoding='utf-8')))[1:]
CAP = re.compile(r'^\s*(Supplementary\s+)?(Table|TABLE|Tab\.)\s*S?\d+[.:]?', re.I)
def title_of(sid):
    p = '/home/claude/work/txt/' + sid + '.txt'
    h = open(p, errors='replace').readline(); h2 = ''
    with open(p, errors='replace') as f:
        f.readline(); h2 = f.readline()
    return h2.strip()[:190]
def abstract(sid, n=330):
    t = re.sub(r'\s+', ' ', open('/home/claude/work/txt/' + sid + '.txt', errors='replace').read(120000))
    m = re.search(r'(Abstract|ABSTRACT|Summary|SUMMARY)', t)
    i = m.start() if m else 0
    return t[i:i + n]
def captions(sid, rs, k=3):
    LL = lines.lines_of(sid); ix = lines.index(sid); capc = collections.Counter(); sample = {}
    for r in rs:
        ks = [x for x in join.keys_of(r)] + [x.strip() for x in (r.get('name'), r.get('marker')) if x and len(x.strip()) >= 4]
        nl = lines.hits(sid, ks, ix)
        for n in nl[:3]:
            kind, bn, i, t = LL[n]
            if not lines.table_like(kind, t): continue
            cap = None
            for j in range(n, max(-1, n - 140), -1):
                if CAP.match(LL[j][3]) or LL[j][3].startswith('--- '):
                    cap = (LL[j][3].strip() + ' ' + ' '.join(LL[x][3].strip() for x in range(j + 1, min(j + 3, len(LL)))))[:150]; break
            capc[cap or '(no caption above)'] += 1
            sample.setdefault(cap or '(no caption above)', re.sub(r'\s{2,}', ' | ', t.strip())[:90])
            break
    return capc.most_common(k), sample
def run(clsprefix, only):
    by = collections.defaultdict(list)
    for rid, loc, src, cls, why in left:
        if cls.startswith(clsprefix) and rid in recs: by[src].append(recs[rid])
    order = sorted(by, key=lambda s: -len(by[s]))
    for s in order:
        if only and not any(s == o or o in s for o in only): continue
        rs = by[s]
        print('=' * 3, s, len(rs), 'rec |', title_of(s)); print('ABS:', abstract(s))
        cc, smp = captions(s, rs)
        for cap, n in cc: print(f'  [{n}] {cap}\n       e.g. {smp[cap]}')
        nm = collections.Counter(re.sub(r'\d+', '#', r.get('name') or '')[:20] for r in rs).most_common(4)
        print('  NAMES:', nm, '| e.g.', rs[0].get('name'), '|', (rs[0].get('note') or '')[:110])
if __name__ == '__main__': run(sys.argv[1], sys.argv[2:])
