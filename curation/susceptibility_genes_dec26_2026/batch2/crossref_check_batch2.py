"""Crossref metadata for the papers behind the second set of Susceptibility gene records and the reference list (26 Dec 2026).
Reads the DOIs in picks.py (plus three added by later searches: TaSDN1, TaIMP, and TaMP from the owner's table) and writes crossref_meta_batch2.json keyed by DOI.
Tool: Python urllib, Crossref REST API (api.crossref.org/works/<doi>), accessed 26 Dec 2026."""
import re,json,urllib.error,urllib.request,urllib.parse,time,os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from picks import PICKS
EXTRA=["10.15252/embj.2021110521","10.1111/pbi.14204","10.1038/s41477-026-02324-6"]
DOIS=sorted({d for v in PICKS.values() for d in v}|set(EXTRA))
fn=os.path.join(HERE,'crossref_meta_batch2.json')
out=json.load(open(fn)) if os.path.exists(fn) else {}
def clean(t):
    t=re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",t)).strip()
    t=re.sub(r"\(\s+","(",t); t=re.sub(r"\s+\)",")",t); t=re.sub(r"\s+([,.:;])",r"\1",t)
    return t
for d in DOIS:
    if d in out and 'error' not in out[d]: continue
    req=urllib.request.Request("https://api.crossref.org/works/"+urllib.parse.quote(d),headers={"User-Agent":"WheatBase-curation/1.0"})
    try:
        for _try in range(6):
            try: m=json.load(urllib.request.urlopen(req,timeout=40))['message']; break
            except urllib.error.HTTPError as e:
                if e.code!=429 or _try==5: raise
                time.sleep(6+4*_try)
        au=[(a.get('family') or a.get('name') or '',(a.get('given') or '')) for a in m.get('author',[])]
        yr=((m.get('published-print') or m.get('issued') or {}).get('date-parts') or [[None]])[0][0]
        out[d]={"doi":d,"title":clean((m.get('title') or [''])[0]),"authors":au,"journal":(m.get('container-title') or [''])[0],"volume":m.get('volume'),"issue":m.get('issue'),
                "page":m.get('page') or m.get('article-number'),"year":yr,"type":m.get('type'),
                "updated_by":[(u.get('type'),u.get('DOI')) for u in (m.get('update-to') or [])+(m.get('updated-by') or [])]}
        print(d,'OK',yr,out[d]['journal'][:30],out[d]['volume'],out[d]['page'],'|',out[d]['title'][:70],'|',au[0] if au else None,len(au),out[d]['updated_by'],flush=True)
    except Exception as e:
        out[d]={"doi":d,"error":str(e)}; print(d,'ERR',e,flush=True)
    json.dump(out,open(fn,'w'),indent=1,ensure_ascii=False)
    time.sleep(1.2)
print('done',len(out),'errors',sum('error' in v for v in out.values()))
