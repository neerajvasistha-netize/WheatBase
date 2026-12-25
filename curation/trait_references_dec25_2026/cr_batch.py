import json,re,time,urllib.parse,urllib.request,ssl,os,collections,concurrent.futures as cf
F='/home/claude/wheatnhr-atlas/web/fast/'
src=json.load(open(F+'sources.json')); tab=json.load(open(F+'core01.json'))['tab']
used=tab['source']
DOIRE=re.compile(r'10\.\d{4,9}/[^\s"<>]+')
def doi_of(k):
    s=src[k]; u=(s.get('url') or '')
    m=re.match(r'https?://(?:dx\.)?doi\.org/(.+)$',u)
    if m: return urllib.parse.unquote(m.group(1)).strip().rstrip('.,;)')
    return None
dois={}
for k in used:
    d=doi_of(k)
    if d: dois[k]=d
print('sources with DOI url',len(dois),'distinct DOIs',len(set(d.lower() for d in dois.values())))
ctx=ssl.create_default_context(cafile=os.path.expanduser('~/.ccr/ca-bundle.crt'))
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'WheatBase-curation/1.0'})
    for a in range(4):
        try:
            with urllib.request.urlopen(req,timeout=60,context=ctx) as r: return json.load(r)
        except Exception as e:
            err=e; time.sleep(2+3*a)
    return {'error':str(err)}
alld=sorted(set(d.lower() for d in dois.values()))
plain=[d for d in alld if ',' not in d]
odd=[d for d in alld if ',' in d]
chunks=[plain[i:i+40] for i in range(0,len(plain),40)]
out={}
def run(ch):
    flt=','.join('doi:'+d for d in ch)
    url='https://api.crossref.org/works?rows=%d&select=DOI,publisher,container-title,title,issued,type&filter=%s'%(len(ch)+5,urllib.parse.quote(flt,safe=':,/'))
    return get(url)
t0=time.time()
with cf.ThreadPoolExecutor(3) as ex:
    for res in ex.map(run,chunks):
        if 'error' in res: print('ERR',res['error'][:100]); continue
        for it in res['message']['items']: out[it['DOI'].lower()]=it
print('fetched',len(out),'of',len(plain),'in %.0fs'%(time.time()-t0))
for d in odd:
    r=get('https://api.crossref.org/works/'+urllib.parse.quote(d,safe='')+'?select=DOI,publisher,container-title,title,issued,type')
    if 'message' in r: out[d]=r['message']
json.dump(out,open('cr_doi.json','w'))
missing=[d for d in alld if d not in out]
print('not found in Crossref',len(missing),missing[:20])
c=collections.Counter(v.get('publisher','?') for v in out.values())
print(c.most_common(40))
