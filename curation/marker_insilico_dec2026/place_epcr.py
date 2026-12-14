"""Place unplaced atlas records from genome-wide in-silico PCR products (out_<chr>.json).

A record naming marker M on chromosome C is placed when the primer pair amplifies on C:
the product midpoint becomes the peak. Several products on C within 10 Mb are treated as one locus
(the best-matching product is used); products further apart leave the record unplaced and are reported.
A product only on another chromosome never places a record - the atlas keeps the chromosome the source stated.
"""
import json,glob,re,collections,sys
norm=lambda s: re.sub(r'^([a-z]+)0*(\d+)$',r'\1\2',re.sub(r'[^a-z0-9]','',str(s).lower()).lstrip('x'))
prod=collections.defaultdict(list)
for f in sorted(glob.glob('out_*.json')):
    for m,ch,s,e,ln,mf,mr in json.load(open(f)):
        prod[norm(m)].append({'chr':ch,'start':s,'end':e,'len':ln,'mmF':mf,'mmR':mr,'marker':m})
print('markers with at least one product:',len(prod),'| products:',sum(len(v) for v in prod.values()))
recs={}
for f in sorted(glob.glob('/home/claude/work/d1/dump/part*.json')):
    for r in json.load(open(f)): recs[r['id']]=r
unpl=[r for r in recs.values() if not str(r['id']).startswith('PA_') and r.get('chr')
      and r.get('start') is None and r.get('peak') is None and r.get('marker')]
out=[];stat=collections.Counter();amb=[]
for r in unpl:
    best=None
    for m in [x.strip() for x in re.split(r'[;,/]| and ',str(r['marker'])) if x.strip()]:
        k=norm(m)
        here=[p for p in prod.get(k,[]) if p['chr']==r['chr']]
        if not here: continue
        here.sort(key=lambda p:(p['mmF']+p['mmR'],p['len']))
        span=max(p['start'] for p in here)-min(p['start'] for p in here)
        if len(here)>1 and span>10_000_000:
            stat['several products far apart on the chromosome']+=1;amb.append((r['id'],m,[(p['chr'],round(p['start']/1e6,2)) for p in here]));continue
        best=(m,here[0],len(here));break
    if not best: continue
    m,p,n=best
    mid=round((p['start']+p['end'])/2/1e6,4)
    rr=dict(r)
    rr['peak']=mid;rr.pop('start',None);rr.pop('end',None)
    rr['ref']='RefSeq v1.0';rr['grade']='B'
    rr['curation']='in-silico PCR on IWGSC RefSeq v1.0, Dec 2026'
    note=(f"Position added December 2026 by in-silico PCR: primers for {m} amplify a {p['len']} bp product at "
          f"{r['chr']} {p['start']/1e6:.4f}-{p['end']/1e6:.4f} Mb on IWGSC RefSeq v1.0"
          f"{' (mismatches outside the 3-prime anchor: %d forward, %d reverse)'%(p['mmF'],p['mmR']) if p['mmF']+p['mmR'] else ''}"
          f"{'; this is the only product on the chromosome' if n==1 else '; the best-matching of %d products within 10 Mb'%n}. "
          "The source paper gave no physical position.")
    rr['note']=((rr.get('note') or '').rstrip()+' '+note).strip()
    rr['asm']={}
    out.append(rr);stat['placed']+=1;stat['family '+(re.match(r'^[a-z]*',norm(m)).group(0) or '?')]+=1
print(stat.most_common(12))
json.dump(out,open('epcr_records.json','w'))
json.dump(amb[:200],open('epcr_ambiguous.json','w'))
print('records placed:',len(out))
