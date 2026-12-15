"""Place records from the owner's SSR sequence list (Wheat_SSR_RefMap_110101.csv).

The file gives one or two sequences per marker. Where two are present they are the primer pair, so an
occurrence of each on opposite strands 50-1500 bp apart is a genuine in-silico PCR product; a marker with a
single sequence can only be anchored by an exact match. Both are accepted only when they resolve to one
locus on the chromosome the record itself states.
"""
import json,glob,re,collections
norm=lambda s: re.sub(r'^([a-z]+)0*(\d+)$',r'\1\2',re.sub(r'[^a-z0-9]','',str(s).lower()).lstrip('x'))
seqs=json.load(open('seqs.json'))
hits=collections.defaultdict(list)
for f in sorted(glob.glob('a_*.json')):
    for m,ch,s,e,strand in json.load(open(f)): hits[m].append((ch,s,e,strand))
print('markers with at least one exact match:',len(hits),'of',len(seqs))
loci={}   # marker -> list of (chr, Mb, kind)
for m,hs in hits.items():
    pair=len(seqs[m])>1
    byc=collections.defaultdict(list)
    for ch,s,e,st in hs: byc[ch].append((s,e,st))
    out=[]
    for ch,v in byc.items():
        if pair:
            plus=[x for x in v if x[2]=='+'];minus=[x for x in v if x[2]=='-']
            for a in plus:
                for b in minus:
                    if 50<=b[1]-a[0]<=1500: out.append((ch,round((a[0]+b[1])/2/1e6,4),'product'))
        if not out:
            for s,e,st in v: out.append((ch,round((s+e)/2/1e6,4),'anchor'))
    # collapse occurrences within 1 Mb on the same chromosome
    coll=[];seen=set()
    for ch,mb,kind in sorted(out):
        if any(c==ch and abs(p-mb)<1 for c,p,_ in coll): continue
        coll.append((ch,mb,kind))
    loci[m]=coll
prod=[m for m,v in loci.items() if any(k=='product' for _,_,k in v)]
print('markers resolved as a primer-pair product:',len(prod),'| single-sequence anchors:',len(loci)-len(prod))
json.dump({m:v for m,v in loci.items()},open('anchor_loci.json','w'))
recs={}
for f in sorted(glob.glob('/home/claude/work/d1/dump/part*.json')):
    for r in json.load(open(f)): recs[r['id']]=r
unpl=[r for r in recs.values() if not str(r['id']).startswith('PA_') and r.get('chr')
      and r.get('start') is None and r.get('peak') is None and r.get('marker')]
out=[];stat=collections.Counter()
for r in unpl:
    for m in [x.strip() for x in re.split(r'[;,/]| and ',str(r['marker'])) if x.strip()]:
        k=norm(m)
        if k not in loci: continue
        here=[x for x in loci[k] if x[0]==r['chr']]
        if not here: stat['matches only another chromosome']+=1;continue
        if len(here)>1: stat['several loci on the record chromosome']+=1;continue
        ch,mb,kind=here[0]
        rr=dict(r);rr['peak']=mb;rr.pop('start',None);rr.pop('end',None)
        rr['ref']='RefSeq v1.0';rr['grade']='B' if kind=='product' else 'C'
        rr['curation']=('in-silico PCR on IWGSC RefSeq v1.0, Dec 2026' if kind=='product'
                        else 'marker sequence mapped to IWGSC RefSeq v1.0, Dec 2026')
        note=(f"Position added December 2026 by {'in-silico PCR' if kind=='product' else 'exact mapping of the published marker sequence'}: "
              f"{m} resolves to a single locus on {r['chr']} at {mb:g} Mb of IWGSC RefSeq v1.0"
              f"{' (both primers, product within 1.5 kb)' if kind=='product' else ' (one published sequence, unique on this chromosome)'}"
              f"; sequence from the GrainGenes wheat SSR reference map list. The source paper gave no physical position.")
        rr['note']=((rr.get('note') or '').rstrip()+' '+note).strip()
        rr['asm']={}
        out.append(rr);stat['placed '+kind]+=1;break
print(stat.most_common());print('records placed:',len(out))
json.dump(out,open('anchor_records.json','w'))
