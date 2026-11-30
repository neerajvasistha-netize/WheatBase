exec(open('m2.py').read())
S='/tmp/claude-0/-home-claude/00583e43-a309-532b-9f1b-7957bcf4ea95/scratchpad/'
A={r['id']:r for r in json.load(open(S+'cmap/all_now.json'))['reports']}
R=json.load(open(S+'lod/qtl_nolod.json'))
def sur(ref): return an(re.split(r'[ ,]',ref.strip())[0])
def lodnums(c):
    c=re.sub(r'\([^)]*\)','',c.replace('−','-'))
    c=re.sub(r'\d+(?:\.\d+)?\s*%','',c)
    return [float(x) for x in re.findall(r'(?<![\d.A-Za-z_])\d{1,3}(?:\.\d+)?(?![\d.A-Za-z%])',c)]
def nums(s): return [float(x) for x in re.findall(r'(?<![\d.])\d{1,3}(?:\.\d+)?(?![\d.])',s.replace('−','-'))]
LODH=lambda h: bool(re.search(r'\bLOD',h,re.I)) and not re.search(r'interval|support|threshold|drop|CI\b',h,re.I)
def mk(rid):
    a=A.get(rid,{});out=set()
    for m in re.split(r'[\s/,;–—]+|-(?=[A-Za-z])',str(a.get('marker') or '')):
        m=nz(m)
        if len(m)>=5 and not m.isdigit(): out.add(m); 
        if m.startswith('x') and len(m)>=6: out.add(m[1:])
    return out
def rowtext(r): return ' | '.join(x for x in r if x)
RNG=[rng(i) for i in range(len(B))]
rowsidx=[(i,r,rowtext(r),nz(rowtext(r))) for i,b in enumerate(B) for r in b['data']]
res={};why=collections.Counter()
for rec in R:
    if 'association' in rec['Basis']: continue
    rid=rec['Atlas ID'];s=sur(rec['Reference']);q=rec['QTL'];k=nz(q);chrm=rec['Chromosome'] or ''
    named=len(k)>=7 and not re.search(r'\(|^QTL_|QTL ',q)
    M=mk(rid);hits=[]
    for i,r,t,nt in rowsidx:
        lo,hi=RNG[i]
        if not (lo[:5]<=s[:5]<=hi[:5]): continue
        strict=(lo[:5]==s[:5] or hi[:5]==s[:5])
        how=None
        cells=[nz(x) for x in r if x]
        if sum(1 for x in r if x)<4: continue
        if named and any(c==k or c==k+'1' and False for c in cells): how='name'
        elif strict and M and any(m in nt for m in M) and re.search(r'(?<![0-9])'+chrm+r'(?![0-9])',t): how='marker+chr'
        if not how: continue
        h=B[i]['eh'];vals=[]
        def ln(x):
            x=list(x)
            while x and not x[-1]: x.pop()
            return len(x)
        if ln(r)!=ln(h): continue
        for j,c in enumerate(r):
            if c and j<len(h) and LODH(h[j] or '') and re.fullmatch(r'[\d.\s–\-,;/~]+',c.replace('−','-')): vals+= [v for v in lodnums(c) if 0.5<=v<=200]
        hits.append({'blk':i,'how':how,'vals':vals,'row':t[:300],'hdr':' | '.join(x for x in h if x)[:300]})
    wl=[h for h in hits if h['vals']]
    if wl:
        # prefer name matches
        nm=[h for h in wl if h['how']=='name'] or wl
        v=max(x for h in nm for x in h['vals'])
        res[rid]={'lod':v,'all':sorted({x for h in nm for x in h['vals']}),'how':nm[0]['how'],'hits':nm[:4]};why['lod_found_'+nm[0]['how']]+=1
    elif hits: why['row_found_no_lod']+=1;res[rid]={'lod':None,'hits':hits[:3]}
    else: why['not_found']+=1
print(why);json.dump(res,open('lod_s2e.json','w'),indent=0)
