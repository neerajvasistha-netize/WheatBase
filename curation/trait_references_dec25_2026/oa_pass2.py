import json,re,time,urllib.parse,urllib.request,ssl,os,collections,difflib,concurrent.futures as cf
F='/home/claude/wheatnhr-atlas/web/fast/'
src=json.load(open(F+'sources.json'))
res=json.load(open('res_missing.json')); cr=json.load(open('cr_doi_all.json'))
ctx=ssl.create_default_context(cafile=os.path.expanduser('~/.ccr/ca-bundle.crt'))
def get(url,retries=3):
    req=urllib.request.Request(url,headers={'User-Agent':'WheatBase-curation/1.0'})
    err=None
    for a in range(retries):
        try:
            with urllib.request.urlopen(req,timeout=60,context=ctx) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (400,404): return {'status':e.code}
            err=e; time.sleep(2+3*a)
        except Exception as e: err=e; time.sleep(2+3*a)
    return {'error':str(err)}
def norm(s): return re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
def year_of(c):
    m=re.search(r'\((\d{4})[a-z]?\)',c) or re.search(r'\b(19[5-9]\d|20[0-3]\d)\b',c)
    y=int(m.group(1)) if m else None
    return y if y and 1950<=y<=2026 else None
def title_of(c):
    c=re.sub(r'\(from file name.*?\)|\(full citation.*?\)|\(reference details.*?\)|\(full reference.*?\)|\(title.*?truncated.*?\)','',c)
    m=re.search(r'\(\s*\d{4}[a-z]?\s*\)\.?\s*(.+)',c) or re.search(r'\b(?:19|20)\d\d\b\.?\s*(.+)',c)
    rest=(m.group(1) if m else c).strip()
    parts=re.split(r'(?<=[a-z0-9\)\]])\.\s+',rest)
    t=parts[0]
    if len(t)<25 and len(parts)>1: t=parts[0]+'. '+parts[1]
    return t[:220]
STOP=set('the of and in a an to for by on with from as at is are or its their from using between during under'.split())
def toks(s): return set(w for w in norm(s).split() if w not in STOP and len(w)>2)
un=[k for k,v in res.items() if v['how']=='unresolved']
def pass2(k):
    c=src[k]['citation']; t=title_of(c)
    if len(norm(t))<20: return k,None
    r=get('https://api.openalex.org/works?per-page=6&select=doi,display_name,publication_year,authorships&search='+urllib.parse.quote(t))
    if 'results' not in r: return k,None
    yr=year_of(c); nc=norm(c); nt0=norm(t); tk0=toks(t)
    trunc=('...' in c or '…' in c)
    best=None;bs=0
    for it in r['results']:
        nt=norm(it.get('display_name') or '')
        if not it.get('doi') or len(nt)<15: continue
        sim=difflib.SequenceMatcher(None,nt,nt0).ratio()
        tk=toks(it['display_name']); jac=len(tk&tk0)/max(1,len(tk|tk0))
        pref=trunc and nt.startswith(nt0[:25])
        iy=it.get('publication_year')
        ok_year=(yr is None) or (iy is None) or abs(iy-yr)<=1
        fams=[norm(a['author']['display_name']).split()[-1] for a in it.get('authorships',[])[:6] if norm(a['author']['display_name']).split()]
        ok_auth=any(f in nc for f in fams) if fams else True
        score=max(sim,jac)
        if (score>=0.8 or pref) and ok_year and ok_auth and score>bs: best=it;bs=score
    if best: return k,{'doi':best['doi'].replace('https://doi.org/','').lower(),'how':'DOI (found by title, year and author checked)','score':round(bs,2)}
    return k,None
n=0;found=0
with cf.ThreadPoolExecutor(4) as ex:
    for k,v in ex.map(pass2,un):
        n+=1
        if v: res[k]=v; found+=1
print('pass2 found',found,'of',len(un))
new=sorted(set(v['doi'] for v in res.values() if 'doi' in v and v['doi'] not in cr))
print('new DOIs',len(new))
for i in range(0,len(new),40):
    ch=[d for d in new[i:i+40] if ',' not in d]
    flt=','.join('doi:'+d for d in ch)
    r=get('https://api.crossref.org/works?rows=%d&select=DOI,publisher,container-title,title,issued,type&filter=%s'%(len(ch)+5,urllib.parse.quote(flt,safe=':,/')))
    for it in r.get('message',{}).get('items',[]): cr[it['DOI'].lower()]=it
json.dump(cr,open('cr_doi_all.json','w')); json.dump(res,open('res_missing2.json','w'))
print(collections.Counter(v['how'] for v in res.values()))
