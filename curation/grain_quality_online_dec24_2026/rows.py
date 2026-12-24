"""rows.py SOURCE [maxrec] : for each record of a source print its id/name and the first table lines of the paper text that contain the name or marker (for reading by hand)."""
import json, re, sys
full = json.load(open('/home/claude/work/gq_full_records.json')); src = {x['source']: x for x in json.load(open('gq_sources.json'))}
sid = [s for s in src if s.startswith(sys.argv[1])][0]; mx = int(sys.argv[2]) if len(sys.argv) > 2 else 30
txt = open('/home/claude/work/txt/%s.txt' % sid, errors='replace').read().split('\n')
for i in src[sid]['ids'][:mx]:
    r = full[i]; keys = [k for k in {(r['name'] or '').strip(' ,*'), (r['marker'] or '').strip(' ,*')} if len(k) >= 3]
    hits = [re.sub(r'\s{2,}', ' | ', l.strip())[:150] for l in txt if any(k in l for k in keys)][:2]
    print(i, r['name'], r['chr'], '=>', hits)
