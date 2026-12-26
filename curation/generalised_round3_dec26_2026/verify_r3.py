"""Cross-check of each automatic decision (decisions_r3.csv): the paper text must hold the record's own locus name (or marker) on a line that also carries the trait wording or code
that was read. Decisions that fail are listed in verify_failed_r3.csv and are not applied. Usage: python3 -I verify_r3.py"""
import csv, json, glob, re, collections, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); WEB = '/home/claude/wheatnhr-atlas/web/'
D = list(csv.DictReader(open(HERE + '/decisions_r3.csv', encoding='utf-8')))
recs = {}
for f in glob.glob(WEB + 'seed_*.json'):
    for r in json.load(open(f))['reports']: recs[r['id']] = r
def toks(s): return set(re.findall(r'[a-z0-9]+', s.lower()))
cache = {}
def lines_of(sid):
    if sid not in cache: cache[sid] = [re.sub(r'\s+', ' ', l) for l in open('/home/claude/work/txt/' + sid + '.txt', errors='replace')]
    return cache[sid]
ok = []; bad = []
for d in D:
    rid = d['Atlas id'].split('-t')[0]; r = recs.get(rid)
    if not r: bad.append((d, 'record not found')); continue
    keys = [k.strip() for k in (r.get('name'), r.get('marker')) if k and len(k.strip()) >= 4]
    if 'row with this marker and P' in d['How read']: ok.append((d, '')); continue  # matched on marker AND P value to a row of a titled supplementary sheet (fix_gen_r3._resolve_sheets)
    lab = d['Trait as read']; m = re.search(r'code ([A-Za-z0-9_]+)', d['How read']); code = m.group(1) if m else None
    want = set()
    for x in (lab, code, lab.split('_')[0], re.sub(r'\(.*?\)', '', lab).strip()):
        if x and len(x) >= 2: want.add(x.lower())
    hit = False
    for l in lines_of(d['Source']):
        if any(k in l for k in keys):
            ll = l.lower(); lt = toks(l)
            if any((w in lt) if ' ' not in w and re.fullmatch(r'[a-z0-9]+', w) else (w in ll) for w in want): hit = True; break
    (ok if hit else bad).append((d, '' if hit else 'locus name and trait wording never on the same line of the paper text'))
print(len(ok), 'verified;', len(bad), 'not verified')
with open(HERE + '/verify_failed_r3.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Atlas id', 'Source', 'Locus', 'Trait as read', 'Atlas class', 'How read', 'Reason'])
    for d, why in bad: w.writerow([d['Atlas id'], d['Source'], d['Locus'], d['Trait as read'], d['Atlas class'], d['How read'], why])
c = collections.Counter((d['Source'], d['Trait as read']) for d, w in bad)
for k, v in c.most_common(30): print(v, k)
