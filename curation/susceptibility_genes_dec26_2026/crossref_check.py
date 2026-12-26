"""Crossref check of the five papers behind the first Susceptibility related genes records (26 Dec 2026). Writes crossref_meta.json.
Tool: Python urllib, Crossref REST API (api.crossref.org/works/<doi>), accessed 26 Dec 2026."""
import re,json,urllib.error,urllib.request,urllib.parse,time,os
HERE=os.path.dirname(os.path.abspath(__file__))
DOIS={"Wang2014":"10.1038/nbt.2969","AcevedoGarcia2017":"10.1111/pbi.12631","Li2022":"10.1038/s41586-022-04395-9","He2023":"10.1111/pbi.13956","Huai2020":"10.1186/s12870-020-2248-2"}
out={}
def clean(t):
    t=re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",t)).strip()
    t=re.sub(r"\(\s+","(",t); t=re.sub(r"\s+\)",")",t); t=re.sub(r"\s+([,.:;])",r"\1",t)
    return t
for k,d in DOIS.items():
    req=urllib.request.Request("https://api.crossref.org/works/"+urllib.parse.quote(d),headers={"User-Agent":"WheatBase-curation/1.0"})
    try:
        for _try in range(6):
            try: m=json.load(urllib.request.urlopen(req,timeout=40))['message']; break
            except urllib.error.HTTPError as e:
                if e.code!=429 or _try==5: raise
                time.sleep(6+4*_try)
        au=[(a.get('family') or a.get('name') or '',(a.get('given') or '')) for a in m.get('author',[])]
        yr=((m.get('published-print') or m.get('issued') or {}).get('date-parts') or [[None]])[0][0]
        out[k]={"doi":d,"title":clean((m.get('title') or [''])[0]),"authors":au,"journal":(m.get('container-title') or [''])[0],"volume":m.get('volume'),"issue":m.get('issue'),"page":m.get('page') or m.get('article-number'),
                "year":yr,"type":m.get('type'),"updated_by":[(u.get('type'),u.get('DOI')) for u in m.get('update-to',[])+m.get('updated-by',[])] if (m.get('updated-by') or m.get('update-to')) else []}
        print(k,'OK',yr,out[k]['journal'],out[k]['volume'],out[k]['page'],'|',out[k]['title'][:90],'|',au[0] if au else None,len(au),out[k]['updated_by'])
    except Exception as e:
        out[k]={"doi":d,"error":str(e)}; print(k,'ERR',e)
    time.sleep(1.5)
json.dump(out,open(os.path.join(HERE,'crossref_meta.json'),'w'),indent=1,ensure_ascii=False)
