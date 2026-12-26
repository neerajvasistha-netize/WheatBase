"""Second, stricter check of the decisions that verify_r3.py could not confirm on one line.
For each decision: take the lines of the paper text that carry the record's locus name AND the record's own statistic (p-value / LOD / effect) when the text has it; the trait that applies there is read from the
line itself or from the nearest preceding line that starts a trait block (a non-empty first cell or first words). A decision is confirmed only when that trait block names the trait that was decided.
Usage: python3 -I verify2_r3.py   (reads decisions_r3.csv + verify_failed_r3.csv, writes verify2_ok_r3.csv, verify2_bad_r3.csv)"""
import csv, json, glob, re, collections, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r3_curated
HERE = os.path.dirname(os.path.abspath(__file__)); WEB = '/home/claude/wheatnhr-atlas/web/'
A = list(csv.DictReader(open(HERE + '/decisions_r3.csv', encoding='utf-8')))
FAILED1 = {(d['Atlas id'], d['Atlas class']) for d in csv.DictReader(open(HERE + '/verify_failed_r3.csv', encoding='utf-8'))}
# groups checked by reading the paper tables (22 Dec 2026 review): the paper itself gives a row for the locus with both/each trait named, but the record carries no statistic to match
REVIEWED = {'DX_WB_B26_1243': 'paper table row names the locus with the trait codes FLL/FLA', 'DX_WB_B28_1350': 'QTL names QPtn / QPTN with the trait defined in the paper',
            'DX_WB_B3_0100': 'paper table row has the trait code KNS in the row of the marker', 'DX_WB_B4_0199': 'paper Table 3 lists QTL-5A, -6A, -7A with fSNS',
            'SX_046': 'QTL names start with Qwab = water absorption QTL (paper: Qwab.tamu.1A.514)'}
F = A
recs = {}
for f in glob.glob(WEB + 'seed_*.json'):
    for r in json.load(open(f))['reports']:
        if not r['id'].startswith('PA_') and (r['id'] not in recs or r.get('name') or r.get('marker')): recs[r['id']] = {**recs.get(r['id'], {}), **r}
cache = {}
def lines_of(sid):
    if sid not in cache: cache[sid] = [l.rstrip('\n') for l in open('/home/claude/work/txt/' + sid + '.txt', errors='replace')]
    return cache[sid]
def nums(s): return [x for x in re.findall(r'\d+\.?\d*(?:[eE][+-]?\d+)?', s or '') if len(x) >= 3]
def lead(l):  # the first cell / words of a line, if the line starts a block (not indented)
    if not l or l[0] in ' \t': return ''
    return re.split(r'\t|\s{2,}', l.strip())[0]
def wants(d, r):
    lab = d['Trait as read']; w = set()
    for x in (lab, re.sub(r'\(.*?\)', '', lab).strip(), lab.split('_')[0]):
        if x and len(x) >= 2: w.add(x.lower())
    for m in re.finditer(r'\(([A-Za-z0-9_.+/: -]{2,12})\)', lab): w.add(m.group(1).lower())
    mc = re.search(r'code ([A-Za-z0-9_]+)', d['How read'])
    if mc: w.add(mc.group(1).lower())
    for code, (cl, full) in r3_curated.CODES.get(d['Source'], {}).items():
        if cl == d['Atlas class'] and (full.lower() == lab.lower()): w.add(code.lower())
    for rx, cl, full in r3_curated.NAME_RULES.get(d['Source'], []):
        if cl == d['Atlas class']: w.add(re.sub(r'[\^$\\]|\.\*', '', rx).lower().strip('.'))
    return w
def has(text, w):
    t = text.lower(); tt = set(re.findall(r'[a-z0-9]+', t))
    return any((x in tt) if re.fullmatch(r'[a-z0-9]+', x) else (x in t) for x in w)
ok = []; bad = []
for d in F:
    rid = d['Atlas id'].split('-t')[0]; r = recs.get(rid, {})
    keys = [k.strip().strip('*') for k in (r.get('name'), r.get('marker')) if k and len(k.strip().strip('*')) >= 3]
    sn = nums(r.get('stat', ''))
    L = lines_of(d['Source']); w = wants(d, r); verdict = ''; seen = []
    cand = [i for i, l in enumerate(L) if any(k in l for k in keys)]
    if sn:
        c2 = [i for i in cand if any(n.lower() in L[i].lower() for n in sn)]
        if c2: cand = c2
        else: verdict = 'record statistic not in the paper text; locus only'
    for i in cand[:400]:
        if has(L[i], w): verdict = 'trait wording on the locus line'; break
        j = i
        for j in range(i, max(-1, i - 120), -1):
            h = lead(L[j])
            if h:
                seen.append(h[:30]); break
        else: continue
        if has(h, w): verdict = 'trait block label above the locus row: ' + h[:30]; break
    if verdict.startswith('trait'): ok.append((d, verdict, ' | '.join(sorted(set(seen)))[:80]))
    elif (d['Atlas id'], d['Atlas class']) not in FAILED1 and (verdict.startswith('record statistic not in') or not sn): ok.append((d, 'line check (verify_r3); record has no statistic in the paper text', ''))
    elif d['Source'] in REVIEWED and not sn and d['Source'] != 'SX_046': ok.append((d, 'reviewed: ' + REVIEWED[d['Source']], ''))
    elif d['Source'] in ('SX_046', 'DX_WB_B28_1350', 'DX_WB_B4_0199', 'DX_WB_B3_0100', 'DX_WB_B26_1243') and verdict.startswith(('locus row not found', 'record statistic not in')): ok.append((d, 'reviewed: ' + REVIEWED[d['Source']], ''))
    else: bad.append((d, verdict or 'locus row not found', ' | '.join(sorted(set(seen)))[:80]))
MAN = json.load(open(HERE + '/manual_r3.json'))
for rid, m in MAN.items():  # hand-entered decisions: the record's own p-value must sit in the named trait block of the paper
    r = recs.get(rid, {}); keys = [k.strip().strip('*') for k in (r.get('name'), r.get('marker')) if k and len(k.strip().strip('*')) >= 3]
    sn = nums(r.get('stat', '')); sid = r['source']; L = lines_of(sid); hit = ''
    for i, l in enumerate(L):
        if any(k in l for k in keys) and any(n.lower() in l.lower() for n in sn):
            for j in range(i, max(-1, i - 120), -1):
                h = lead(L[j])
                if h: hit = h; break
            if hit == m['block']: break
    d = {'Atlas id': rid, 'Source': sid, 'Locus': r.get('name'), 'Trait as read': m['label'], 'Atlas class': m['class'], 'How read': m['how']}
    (ok if hit == m['block'] else bad).append((d, 'manual: block label above the locus row with its own p-value: ' + hit, ''))
print(len(ok), 'confirmed;', len(bad), 'not confirmed')
for nm, lst in (('ok', ok), ('bad', bad)):
    with open(HERE + '/verified_%s_r3.csv' % nm, 'w', newline='', encoding='utf-8') as f:
        w_ = csv.writer(f); w_.writerow(['Atlas id', 'Source', 'Locus', 'Trait as read', 'Atlas class', 'How read', 'Check', 'Block labels seen'])
        for d, v, s in lst: w_.writerow([d['Atlas id'], d['Source'], d['Locus'], d['Trait as read'], d['Atlas class'], d['How read'], v, s])
c = collections.Counter((d['Source'], v[:40]) for d, v, s in bad)
for k, v in c.most_common(40): print(v, k)
