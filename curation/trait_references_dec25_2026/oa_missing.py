import json,re,time,urllib.parse,urllib.request,ssl,os,collections,difflib,threading,concurrent.futures as cf
F='/home/claude/wheatnhr-atlas/web/fast/'
src=json.load(open(F+'sources.json')); tab=json.load(open(F+'core01.json'))['tab']
cr=json.load(open('cr_doi.json'))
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
        except Exception as e:
            err=e; time.sleep(2+3*a)
    return {'error':str(err)}
def norm(s): return re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
def year_of(c):
    m=re.search(r'\((\d{4})[a-z]?\)',c) or re.search(r'\b(19[5-9]\d|20[0-3]\d)\b',c)
    return int(m.group(1)) if m else None
DOIRE=re.compile(r'10\.\d{4,9}/[^\s"<>]+')
def cur_doi(k):
    u=src[k].get('url') or ''
    m=re.match(r'https?://(?:dx\.)?doi\.org/(.+)$',u)
    return urllib.parse.unquote(m.group(1)).strip().rstrip('.,;)') if m else None
# reuse individual lookups already cached
ind={}
for line in open('cache_missing.jsonl'):
    o=json.loads(line)
    if o['k'].startswith('I'): ind[o['k'][1:]]=o['r']
todo=[];res={}
for k in tab['source']:
    d=cur_doi(k)
    if d is not None and d.lower() in cr: continue
    if d is not None and k in ind and 'message' in ind[k]:
        cr[d.lower()]=ind[k]['message']; res[k]={'doi':d.lower(),'how':'DOI (atlas link)'}; continue
    todo.append(k)
print('to resolve',len(todo))
def title_of(c):
    c=re.sub(r'\(from file name.*?\)','',c)
    m=re.search(r'\(\s*\d{4}[a-z]?\s*\)\.?\s*(.+)',c)
    rest=(m.group(1) if m else c).strip()
    # take first sentence-like chunk of useful length
    parts=re.split(r'(?<=[a-z0-9\)\]])\.\s+',rest)
    t=parts[0]
    if len(t)<25 and len(parts)>1: t=parts[0]+'. '+parts[1]
    return t[:220]
def resolve(k):
    c=src[k]['citation']
    if re.search(r'personal communication|pers\. comm|unpublished',c,re.I) and not DOIRE.search(c):
        return k,{'how':'no publication (personal communication / unpublished)'}
    m=DOIRE.search(c)
    if m:
        d=m.group(0).rstrip('.,;)')
        r=get('https://api.crossref.org/works/'+urllib.parse.quote(d,safe=''),2)
        if 'message' in r: return k,{'doi':d.lower(),'how':'DOI (written in the citation)','meta':r['message']}
    t=title_of(c)
    url='https://api.openalex.org/works?per-page=5&select=doi,display_name,publication_year,authorships&search='+urllib.parse.quote(t)
    r=get(url)
    if 'results' not in r: return k,{'how':'unresolved','err':str(r)[:60]}
    yr=year_of(c); nc=norm(c)
    for it in r['results']:
        nt=norm(it.get('display_name') or '')
        if len(nt)<15 or not it.get('doi'): continue
        iy=it.get('publication_year')
        fam=''
        if it.get('authorships'):
            nm=norm(it['authorships'][0]['author']['display_name']).split()
            fam=nm[-1] if nm else ''
        inc=nt in nc or difflib.SequenceMatcher(None,nt,nc).find_longest_match(0,len(nt),0,len(nc)).size>=0.9*len(nt)
        ok_year=(yr is None) or (iy is None) or abs(iy-yr)<=1
        ok_auth=(not fam) or fam in nc
        if inc and ok_year and ok_auth:
            return k,{'doi':it['doi'].replace('https://doi.org/','').lower(),'how':'DOI (found by title, year and first author checked)'}
    return k,{'how':'unresolved'}
t0=time.time(); n=0
with cf.ThreadPoolExecutor(4) as ex:
    for k,v in ex.map(resolve,todo):
        res[k]=v; n+=1
        if n%100==0: print(n,'%.0fs'%(time.time()-t0),flush=True)
# Crossref metadata for newly found DOIs
new=sorted(set(v['doi'] for v in res.values() if 'doi' in v and v['doi'] not in cr))
print('new DOIs for Crossref metadata',len(new))
for i in range(0,len(new),40):
    ch=[d for d in new[i:i+40] if ',' not in d]
    flt=','.join('doi:'+d for d in ch)
    r=get('https://api.crossref.org/works?rows=%d&select=DOI,publisher,container-title,title,issued,type&filter=%s'%(len(ch)+5,urllib.parse.quote(flt,safe=':,/')))
    for it in r.get('message',{}).get('items',[]): cr[it['DOI'].lower()]=it
for k,v in res.items():
    if 'doi' in v: v['has_meta']=v['doi'] in cr
json.dump(cr,open('cr_doi_all.json','w'))
json.dump({k:{a:b for a,b in v.items() if a!='meta'} for k,v in res.items()},open('res_missing.json','w'))
print(collections.Counter(v['how'] for v in res.values()))
print('found DOIs without Crossref metadata',sum(1 for v in res.values() if v.get('doi') and not v.get('has_meta')))
