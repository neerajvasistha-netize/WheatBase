import json, sys, collections
full = json.load(open('/home/claude/work/gq_full_records.json')); src = {x['source']: x for x in json.load(open('/home/claude/wheatnhr-atlas/curation/grain_quality_online_dec24_2026/gq_sources.json'))}
for a in sys.argv[1:]:
    sid = next(k for k in src if k.startswith(a))
    nm = collections.Counter((full[i]['name'] or '')[:26] for i in src[sid]['ids'])
    print(sid[:40], src[sid]['n'], '|', '; '.join('%s%s' % (k, '' if v == 1 else '*%d' % v) for k, v in list(nm.items())[:11]))
