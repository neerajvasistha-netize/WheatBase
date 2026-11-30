import json,re,unicodedata,collections,difflib,bisect
S='/tmp/claude-0/-home-claude/00583e43-a309-532b-9f1b-7957bcf4ea95/scratchpad/'
d=json.load(open('attr3.json'));B=d['B']   # blocks with rows (no token overrides)
import openpyxl
ws=openpyxl.load_workbook('wb_user.xlsx',read_only=True)['Sheet2']
rows=[[None if (c is None or str(c).strip() in ('','None')) else str(c).strip() for c in r] for r in ws.iter_rows(values_only=True)]
RM=json.load(open('refrows_rm_final.json'))
refs=[(i-1,None,[x for x in rows[i-1] if x][0]) for i in RM]
AL=json.load(open(S+'cmap/all_now.json'));SRC=AL['sources']
def an(s): return unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode()
def nz(s): return re.sub(r'[^a-z0-9]','',an(s).lower())
def W(t): return set(re.findall(r'[a-z]{4,}',an(t).lower()))
byurl=collections.defaultdict(list)
for k,s in SRC.items(): byurl[nz(str(s.get('url','')).split('doi.org/')[-1])].append(k)
SW={k:W(s.get('citation','')) for k,s in SRC.items()}
def first_sur(t):
    t=re.sub(r'^References?( for)?:?\s*','',t.strip());m=re.match(r"([A-Za-z'À-ſ\-]+)",t);return nz(m.group(1)) if m else ''
def year(t):
    m=re.search(r'\((?:19|20)\d\d',t) or re.search(r'\b(?:19|20)\d\d\b',t);return int(re.search(r'\d{4}',m.group()).group()) if m else None
def match_src(t):
    m=re.search(r'10\.\d{4,9}/[^\s,;]+',t)
    if m:
        k=byurl.get(nz(m.group().rstrip('.)')))
        if k: return k[0],'doi'
    sur,yr,w=first_sur(t),year(t),W(t)
    best=[]
    for k,s in SRC.items():
        c=s.get('citation','')
        if not c: continue
        cs=nz(re.match(r"([A-Za-z'À-ſ\-]+)",an(c)).group(1)) if re.match(r"[A-Za-z]",an(c)) else ''
        if not (cs[:4]==sur[:4] or difflib.SequenceMatcher(None,cs,sur).ratio()>=0.8): continue
        cy=year(c)
        if yr and cy and abs(cy-yr)>1: continue
        ov=len(w&SW[k])
        if ov>=5: best.append((ov,k))
    best.sort(reverse=True)
    if best and (len(best)==1 or best[0][0]>=best[1][0]+2): return best[0][1],'citation'
    return None,None
ref_at={}
for r,_,t in refs: ref_at[r]=t
pos=sorted(ref_at)
NEW={};assign=[];stat=collections.Counter()
def is_citation_line(t): return not t.lower().endswith('.pdf') and not t.startswith('References for the table')
for b in B:
    j=bisect.bisect_left(pos,b['rows'][0]);texts=[]
    while j<len(pos) and len(texts)<4:
        t=ref_at[pos[j]];texts.append(t)
        # stop after first citation-like reference (Reference:/citation); filenames may follow
        if is_citation_line(t) and not t.startswith('Reference for') and len(re.sub(r'^References?:?\s*','',t).strip())>=25: break
        j+=1
    cit=next((t for t in texts if is_citation_line(t) and not t.startswith('Reference for') and len(re.sub(r'^References?:?\s*','',t).strip())>=25),None)
    if cit and (not year(cit) or len(re.sub(r'^References?:?\s*','',cit).strip())<25): cit=None
    if not cit:
        k=None
        for t in texts:
            if t.lower().endswith('.pdf'):
                c0=re.sub(r'\s*\(\d+\)','',t[:-4]).strip()
                m=re.match(r'(f[a-z]{3,6})-(\d+)-(\d+)',c0)
                if m: c0=f'{m.group(1)}.{2009+int(m.group(2))}.{m.group(3)}'
                f=nz(c0)
                if len(f)>=8:
                    for u,ks in byurl.items():
                        if u and (f in u or (len(u)>=10 and u in f)): k=ks[0];break
            if k: break
        if k: assign.append(k);stat['pdf file name']+=1;continue
        assign.append(None);stat['no reference line']+=1;continue
    k,how=match_src(cit)
    if not k:
        key='SH_'+nz(cit)[:24]
        if key not in NEW:
            sur=re.match(r"([A-Z][A-Za-z'À-ſ\-]+)",re.sub(r'^References?:?\s*','',cit));yr=year(cit)
            dm=re.search(r'10\.\d{4,9}/[^\s,;]+',cit)
            NEW[key]={'citation':re.sub(r'^References?:?\s*','',cit).strip(),'url':('https://doi.org/'+dm.group().rstrip('.)')) if dm else '','short':f"{sur.group(1) if sur else 'Unknown'} et al. ({yr})"}
        k=key;how='new source from the reference line'
    assign.append(k);stat[how]+=1
print(stat,'new sources',len(NEW))
json.dump({'B':B,'assign':assign,'NEW':NEW},open('attr4.json','w'))
