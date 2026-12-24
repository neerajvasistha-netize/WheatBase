"""gen_sechead.py SOURCE : propose a trait for each record of a table-section paper (trait named on a heading line above the table rows that list the record's marker/interval).
The n-th record with the same name (in id order) is matched to the n-th table row containing that name. Prints the proposal for checking by hand; with --write the
ids are appended to rules_gq_gen.py as a byid rule (provenance: table section of the paper)."""
import json, re, sys, os
sys.path.insert(0, '../trait_specific_dec24_2026')
import alias
full = json.load(open('/home/claude/work/gq_full_records.json')); src = {x['source']: x for x in json.load(open('gq_sources.json'))}
sid = [s for s in src if s.startswith(sys.argv[1])][0]
HEADS = json.load(open('sechead_heads.json')).get(sid, {})   # {heading text: [class, label]}; '_inline': true when the trait code starts the first row of its block
lines = open('/home/claude/work/txt/%s.txt' % sid, errors='replace').read().split('\n')
heads = []  # (line index, class, label)
for k, l in enumerate(lines):
    t = re.sub(r'\s+', ' ', l.strip().strip('|').strip())
    for h, v in HEADS.items():
        if h == '_inline': continue
        if t.lower() == h.lower() or t.lower().startswith(h.lower() + ' |'): heads.append((k, v[0], v[1]))
        elif HEADS.get('_inline') and re.match(r'^' + re.escape(h) + r' \S+ \d[A-D][SL]? ', t): heads.append((k, v[0], v[1]))
first = heads[0][0] if heads else 0
seen = {}; out = {}; rep = []
for i in sorted(src[sid]['ids']):
    r = full[i]; key = (r['name'] or '').strip(' ,*'); 
    if len(key) < 3: continue
    n = seen.get(key, 0); seen[key] = n + 1
    hit = [k for k, l in enumerate(lines) if k >= first and key in l]
    nrec = sum(1 for j in src[sid]['ids'] if (full[j]['name'] or '').strip(' ,*') == key)
    if len(hit) != nrec: rep.append((i, key, 'AMBIGUOUS COUNT %d rows / %d records' % (len(hit), nrec))); continue
    if n >= len(hit): rep.append((i, key, 'NO HIT')); continue
    if re.match(r'^\d[A-D][SL]?$', key):  # a bare chromosome or arm name is ambiguous unless it occurs once in the table and once in the atlas
        if len(hit) != 1 or sum(1 for j in src[sid]['ids'] if (full[j]['name'] or '').strip(' ,*') == key) != 1:
            rep.append((i, key, 'AMBIGUOUS ARM NAME')); continue
    k = hit[n]; h = [x for x in heads if x[0] <= k]
    if not h: rep.append((i, key, 'NO HEAD')); continue
    out[i] = (h[-1][1], h[-1][2]); rep.append((i, key, h[-1][2], re.sub(r'\s{2,}', ' | ', lines[k].strip())[:90]))
for x in rep: print(*x)
if '--write' in sys.argv:
    with open('../trait_specific_dec24_2026/rules_gq_gen.py', 'a') as f:
        f.write("GEN[%r] = %r\n" % (sid, out))
    print('written', len(out))
