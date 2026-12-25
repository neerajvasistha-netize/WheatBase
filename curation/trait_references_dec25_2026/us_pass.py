import json,re,urllib.parse,urllib.request,ssl,os,time
F='/home/claude/wheatnhr-atlas/web/fast/'
src=json.load(open(F+'sources.json')); tab=json.load(open(F+'core01.json'))['tab']
res=json.load(open('res_missing2.json')); cr=json.load(open('cr_doi_all.json'))
ctx=ssl.create_default_context(cafile=os.path.expanduser('~/.ccr/ca-bundle.crt'))
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'WheatBase-curation/1.0'})
    try:
        with urllib.request.urlopen(req,timeout=40,context=ctx) as r: return json.load(r)
    except Exception as e: return {'err':str(e)[:50]}
def year_of(c):
    m=re.search(r'\((\d{4})[a-z]?\)',c) or re.search(r'\b(19[5-9]\d|20[0-3]\d)\b',c)
    return int(m.group(1)) if m else None
found=0
for k in tab['source']:
    if res.get(k,{}).get('how')!='unresolved' : continue
    c=src[k]['citation']
    m=re.search(r'(10\.\d{4,9})[_/]([A-Za-z0-9\-\.\(\)]+?)(?:\.txt|\.pdf)?(?:\s|$|\()',c+' ')
    if not m: continue
    d=m.group(1)+'/'+m.group(2)
    r=get('https://api.crossref.org/works/'+urllib.parse.quote(d,safe=''))
    if 'message' in r:
        it=r['message']; iy=(it.get('issued',{}).get('date-parts') or [[None]])[0][0]; yr=year_of(c)
        if yr is None or iy is None or abs(iy-yr)<=1:
            cr[it['DOI'].lower()]=it; res[k]={'doi':it['DOI'].lower(),'how':'DOI (written in the citation or file name)'}; found+=1; print('found',k,d)
json.dump(cr,open('cr_doi_all.json','w')); json.dump(res,open('res_missing2.json','w')); print('found',found)
