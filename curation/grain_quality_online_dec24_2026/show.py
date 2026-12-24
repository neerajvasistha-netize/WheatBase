"""Print a compact view of one source: record names, markers, a note excerpt and the text availability."""
import json, sys, collections, os
full = json.load(open('/home/claude/work/gq_full_records.json')); src = {x['source']: x for x in json.load(open('/home/claude/wheatnhr-atlas/curation/grain_quality_online_dec24_2026/gq_sources.json'))}
for sid in sys.argv[1:]:
    x = src[sid]; f = '/home/claude/work/txt/%s.txt' % sid
    print('==', sid, x['n'], x['doi'], '| txt', os.path.getsize(f) if os.path.exists(f) else None)
    print('  ', x['citation'][:150])
    for i in x['ids'][:int(os.environ.get('N', 8))]:
        r = full[i]; print('  ', repr(r.get('name'))[:40], r.get('chr'), repr(r.get('marker'))[:30], '|', (r.get('note') or '')[:int(os.environ.get('W', 110))].replace('\n', ' '))
