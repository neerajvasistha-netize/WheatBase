exec(open('m3e.py').read().split("res={};why")[0])
U=json.load(open(S+'lod/unpos.json'))
MH=re.compile(r'marker|flank|SNP|linked|interval|closest|peak',re.I)
PH=re.compile(r'physical|\bbp\b|\bMb\b|position \(bp|RefSeq|CS v|IWGSC',re.I)
out={};why=collections.Counter()
for rec in U:
    rid=rec['Atlas ID'];s=sur(rec['Reference']);q=rec['Locus'];k=nz(q);chrm=rec['Chromosome'] or ''
    named=len(k)>=4 and not re.search(r'\(|^QTL_|QTL ',q)
    M=mk(rid);hits=[]
    for i,r,t,nt in rowsidx:
        lo,hi=RNG[i]
        if not (lo[:5]<=s[:5]<=hi[:5]): continue
        strict=(lo[:5]==s[:5] or hi[:5]==s[:5])
        cells=[nz(x) for x in r if x]
        if sum(1 for x in r if x)<3: continue
        how=None
        if named and any(c==k for c in cells) and (strict or len(k)>=8): how='name'
        elif strict and M and any(m in nt for m in M) and re.search(r'(?<![0-9])'+chrm+r'(?![0-9])',t): how='marker+chr'
        if not how: continue
        h=B[i]['eh'];mk_=[];ph=[]
        for j,c in enumerate(r):
            if not c or j>=len(h): continue
            hj=h[j] or ''
            if PH.search(hj): ph.append(hj+': '+c)
            elif MH.search(hj): mk_.append(c)
        hits.append({'blk':i,'how':how,'markers':mk_,'phys':ph,'row':t[:300],'hdr':' | '.join(x for x in h if x)[:300]})
    if hits: out[rid]=hits;why[hits[0]['how']]+=1
    else: why['none']+=1
print(why);json.dump(out,open('pos_s2.json','w'),indent=0)
