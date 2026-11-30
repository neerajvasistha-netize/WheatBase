import openpyxl,re,json,collections,unicodedata,os
S='/tmp/claude-0/-home-claude/00583e43-a309-532b-9f1b-7957bcf4ea95/scratchpad/'
ws=openpyxl.load_workbook('wb_user.xlsx',read_only=True)['Sheet2']
rows=[[None if (c is None or str(c).strip() in ('','None')) else str(c).strip() for c in r] for r in ws.iter_rows(values_only=True)]
def an(s): return unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode()
def nz(s): return re.sub(r'[^a-z0-9]','',an(s).lower())
P=json.load(open('attr.json'))['P']
AL=json.load(open(S+'cmap/all_now.json'));SRC=AL['sources']
cit_by_doi={str(v.get('url','')).lower().rstrip('/'):v.get('citation','') for v in SRC.values()}
for p in P: p['cit']=cit_by_doi.get(p['doi'].lower().rstrip('/'),''); p['year']=(re.search(r'\((\d{4})',p['ref']) or [None,''])[1]
C=re.compile(r"^(?:Reference[s]?:?\s*)?([A-Z][A-Za-z'\-]+(?:[ \-][A-Z][a-z]+)?)\s+[A-Z]{1,3}[A-Z]?\b[,.]?.{0,400}?\(?((?:19|20)\d\d)[a-z]?[;)]?")
import difflib
def W(t): return set(re.findall(r'[a-z]{4,}',an(t).lower()))
for p in P: p['W']=W(p['cit']); p['s4']=nz(an(p['cit'].split()[0] if p['cit'] else p['sur']))
def resolve_cit(c):
    t=re.sub(r'^References?:?\s*','',c.strip())
    m=re.match(r"([A-Z][A-Za-z'\u00C0-\u017F\-]+)",t);ym=re.search(r'\b((?:19|20)\d\d)\b',t)
    w=W(t)
    if m and ym:
        sur=nz(m.group(1));yr=int(ym.group(1));cand=[]
        for k,p in enumerate(P):
            ps=p['s4'] or p['sur']
            if not (ps[:4]==sur[:4] or difflib.SequenceMatcher(None,ps,sur).ratio()>=0.8): continue
            if not p['year'] or abs(int(p['year'])-yr)>1: continue
            cand.append((len(w&p['W'])+(3 if int(p['year'])==yr else 0),k))
        cand.sort(reverse=True)
        if cand and (len(cand)==1 or cand[0][0]>cand[1][0]): return cand[0][1]
    sc=sorted(((len(w&p['W']),k) for k,p in enumerate(P)),reverse=True)
    if sc and sc[0][0]>=6 and sc[0][0]>=sc[1][0]+3: return sc[0][1]
    return None
def resolve_pdf(c):
    c0=re.sub(r'\s*\(\d+\)','',c.replace('.pdf','')).strip()
    m=re.match(r'(f[a-z]{3,6})-(\d+)-(\d+)',c0)
    if m: c0=f'{m.group(1)}.{2009+int(m.group(2))}.{m.group(3)}'
    f=nz(c0)
    for k,p in enumerate(P):
        d=nz(p['doi'].split('doi.org/')[-1])
        if len(f)>=8 and (f in d or (len(d)>=10 and d in f)): return k
    m=re.match(r'.* - (\d{4}) - ([A-Za-z\-]+) - ',c0)
    yr,su=(m.group(1),m.group(2)) if m else (None,None)
    if not m:
        m=re.match(r'([a-z]+)(\d{4})',c0.lower())
        if m: su,yr=m.group(1),m.group(2)
    if yr:
        cand=[k for k,p in enumerate(P) if p['year'] and abs(int(p['year'])-int(yr))<=1 and p['sur'][:5]==nz(su)[:5]]
        if len(cand)==1: return cand[0]
    return None
refs=[]  # (row, paper or 'MULTI' or None, text)
i=0
while i<len(rows):
    cs=[x for x in rows[i] if x]
    if len(cs)==1:
        c=cs[0]
        if c.startswith('References for the table'):
            ks=[];j=i+1
            while j<len(rows) and j<i+16:
                cc=[x for x in rows[j] if x]
                if len(cc)==1 and C.match(cc[0]): k=resolve_cit(cc[0]); ks.append(k)
                j+=1
            refs.append((i,('MULTI',[k for k in ks if k is not None]),c));i+=1;continue
        if c.startswith('Reference') or (C.match(c) and len(c)>60 and not c.startswith(('Here','The ','In ','This','A ','Key'))) or (40<len(c)<300 and resolve_cit(c) is not None and not c.startswith('Here')):
            refs.append((i,resolve_cit(c),c))
        elif c.lower().endswith('.pdf'):
            refs.append((i,resolve_pdf(c),c))
    i+=1
print('reference rows',len(refs),'resolved',sum(1 for r in refs if r[1] is not None))
unres=[r[2][:100] for r in refs if r[1] is None]
print(len(unres));print('\n'.join(unres[:25]))
json.dump({'refs':refs},open('refs3.json','w'))

# ---- blocks with row indices ----
blocks=[];cur=[]
for i,r in enumerate(rows):
    if not any(r):
        if cur: blocks.append(cur);cur=[]
    else: cur.append(i)
if cur: blocks.append(cur)
refrow={r[0]:r[1] for r in refs}
refpos=sorted(refrow)
import bisect
def isheader(row):
    t=' '.join(x for x in row if x)
    return len(re.findall(r'\d+\.\d+',t))<=1 and bool(re.search(r'QTL|LOD|Marker|Chrom|Locus|Trait|Gene|Position|SNP',t,re.I)) and sum(1 for x in row if x)>=3
B=[];lasth=None
for bl in blocks:
    rr=[rows[i] for i in bl if i not in refrow]
    if not rr: continue
    if isheader(rr[0]): lasth=rr[0];eh=rr[0];data=rr[1:]
    elif sum(1 for x in rr[0] if x)<=1 and len(rr)>1 and isheader(rr[1]): lasth=rr[1];eh=rr[1];data=rr[2:]
    else: eh=lasth or [];data=rr
    # next reference
    j=bisect.bisect_left(refpos,bl[0]);paper=None;src=None
    while j<len(refpos) and j<bisect.bisect_left(refpos,bl[0])+3:
        v=refrow[refpos[j]]
        if v is not None: paper=v;src=refpos[j];break
        j+=1
    B.append({'rows':bl,'eh':eh,'data':data,'header':rr[0],'paper':paper,'refrow':src})
json.dump({'P':[{k:v for k,v in p.items() if k!='W'} for p in P],'B':B},open('attr3.json','w'))
print('blocks',len(B),'with paper',sum(1 for b in B if b['paper'] is not None and not isinstance(b['paper'],list)))
