"""Compact brief per source (title, abstract start, sample locus names) for reading when writing per-source rules."""
import json, os, re, sys
src=json.load(open('gq_sources.json')); ep=json.load(open('epmc_cache.json')); oa=json.load(open('openalex_cache.json'))
full=json.load(open('/home/claude/work/gq_full_records.json'))
pa={}
import glob
for f in glob.glob('/home/claude/wheatnhr-atlas/web/seed_*.json'):
    d=json.load(open(f,encoding='utf-8')); rr=d['reports'] if isinstance(d,dict) else d
    for r in rr:
        if r['id'].startswith('PA_'): pa[r['id'][3:]]=r.get('title') or ''
txt='/home/claude/work/txt/'
left={}
for line in open('/home/claude/work/try_all.txt'):
    m=re.match(r'== (\S+) (\d+) recs',line)
    if m: cur=m.group(1); left[cur]=0
    m=re.match(r'\s+- (\d+) ',line)
    if m: left[cur]+=int(m.group(1))
out=[]
for s in sorted(src,key=lambda x:-x['n']):
    sid=s['source']
    if not left.get(sid): continue
    d=s['doi']; e=(ep.get(d) or {}) if d else {}; o=(oa.get(d) or {}) if d else {}
    title=e.get('title') or o.get('title') or pa.get(sid) or s.get('citation') or ''
    ab=(e.get('abstract') or o.get('abstract') or '')
    ab=re.sub(r'<[^>]+>','',ab)[:int(sys.argv[1]) if len(sys.argv)>1 else 330]
    names=[ (full[i]['name'] or '')[:22] for i in s['ids'][:7]]
    has=os.path.exists(txt+sid+'.txt') and os.path.getsize(txt+sid+'.txt')>2000
    pm=e.get('pmcid') or ''
    out.append(f"## {sid} | {left[sid]}/{s['n']} left | {d or 'noDOI'} | {pm} {'xml' if pm and os.path.exists('/home/claude/work/epmc/%s.xml'%pm) else ''} | MacTxt={'Y' if has else 'N'}\n T: {title[:150]}\n A: {ab}\n N: {names}")
open('/home/claude/work/briefs.txt','w').write('\n'.join(out)); print(len(out),'briefs',sum(len(x) for x in out))
