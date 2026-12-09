import openpyxl,json,re,collections,unicodedata,sys
XL,PS,OUT=sys.argv[1:4]
wb=openpyxl.load_workbook(XL,read_only=True)
def asc(s): return unicodedata.normalize('NFKD',str(s or '')).encode('ascii','ignore').decode()
def norm(s): return re.sub(r'[^a-z0-9 ]',' ',asc(s).lower())
def doi(txt):
    m=re.search(r'10\.\d{4,9}/[^\s"<>]+',txt or ''); return m.group(0).rstrip('.,;)').lower() if m else None
STOP=set('a an the of in and for on to with by from wheat triticum aestivum its at as genome wide using bread'.split())
def toks(s): return {w for w in norm(s).split() if len(w)>2 and w not in STOP}
E=[]
for sh in ['Abiotic_Stress_Papers','Yield_Other_Traits_Papers','General_Wheat_Papers','Biotic_Stress_Papers']:
    rows=list(wb[sh].iter_rows(values_only=True)); H=[str(h) for h in rows[0]]
    ix=lambda pre:[i for i,h in enumerate(H) if h.startswith(pre)][0]
    iref,idoi,icty,igen,ifn,itr=ix('Reference'),ix('DOI'),ix('Research Conducted'),ix('Genotype'),ix('Source Filename'),ix('Stress')
    for r in rows[1:]:
        ref=asc(r[iref]); m=re.match(r"\s*([A-Za-z' \-]+?),",ref); au=norm(m.group(1)).replace(' ','') if m else ''
        y=re.search(r'\b(19|20)\d{2}\b',ref); y=y.group(0) if y else ''
        mf=re.match(r"(?:\d+_)?([A-Za-z\-']+)[^0-9]*((?:19|20)\d{2})",asc(r[ifn]))
        tm=re.search(r'(?:19|20)\d{2}[a-z]?\.\s+(.+?)\.\s',ref)
        E.append(dict(sheet=sh,doi=doi(str(r[idoi])),au=au,y=y,fau=norm(mf.group(1)) if mf else '',fy=mf.group(2) if mf else '',tt=toks(tm.group(1)) if tm else set(),trait=norm(r[itr]),cty=r[icty],gen=r[igen]))
BYDOI={}
for e in E:
    if e['doi'] and (e['doi'] not in BYDOI or BYDOI[e['doi']]['sheet']=='Biotic_Stress_Papers'): BYDOI[e['doi']]=e
P=json.load(open(PS)); SRC=P['src']; NB=P['nb']
def keydoi(k):
    m=re.search(r'(pdis|phyto)[-_]?(\d{2})(\d{2})(\d{4})(re|r|sc|fi)\b',k.lower())
    if m: return f"10.1094/{m.group(1)}-{m.group(2)}-{m.group(3)}-{m.group(4)}-{m.group(5)}"
def auyr(k,s):
    for txt in (s.get('short',''),s.get('citation','')):
        m=re.match(r"\s*([A-Za-zÀ-ɏ' \-]+?)[ ,].*?\(?((?:19|20)\d{2})",asc(txt))
        if m: return norm(m.group(1)).replace(' ',''),m.group(2)
    m=re.match(r'(?:[A-Z]{1,4}_)?([A-Za-z]+?)((?:19|20)\d{2})',k)
    if m: return m.group(1).lower(),m.group(2)
    return None,None
out={};how=collections.Counter();hr=collections.Counter()
for k,info in NB.items():
    s=SRC.get(k,{}) or {}; d=doi(s.get('url','')) or doi(s.get('citation','')) or keydoi(k)
    e=BYDOI.get(d) if d else None; h='doi'
    if not e and s.get('citation'):
        ct=toks(s['citation']); y=re.search(r'\b(19|20)\d{2}\b',s['citation']); y=y.group(0) if y else None
        best=None
        for x in E:
            if y and x['y']!=y or not x['tt']: continue
            ov=len(x['tt']&ct)/len(x['tt'])
            if ov>=0.75 and (not best or ov>best[0]): best=(ov,x)
        if best: e=best[1]; h='title'
    if not e:
        au,y=auyr(k,s)
        if au and y:
            c=[x for x in E if (x['au']==au and x['y']==y) or (x['fau']==au and x['fy']==y)]
            if len(c)==1: e=c[0]; h='author+year(unique)'
    if e:
        o={}
        if e['cty'] and str(e['cty']).strip(): o['country']=str(e['cty']).strip()
        if e['gen'] and str(e['gen']).strip(): o['donor']=str(e['gen']).strip()
        if o: out[k]=o; how[h]+=1; hr[h]+=info['n']
print(how,hr,'records',sum(hr.values()),'of',sum(i['n'] for i in NB.values()))
json.dump(out,open(OUT,'w'),ensure_ascii=False)
