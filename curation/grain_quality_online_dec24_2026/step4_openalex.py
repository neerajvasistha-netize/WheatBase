"""Step 4: OpenAlex record (title, abstract, type, open-access locations) for every source DOI."""
import json, os, time, urllib.parse, urllib.request, concurrent.futures as cf
HERE=os.path.dirname(os.path.abspath(__file__)); CACHE=HERE+'/openalex_cache.json'
cache=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
def get(url,tries=4):
    for t in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'WheatBase-curation/1.0'}),timeout=40) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code==404: return {'_404':True}
            time.sleep(2*(t+1))
        except Exception: time.sleep(2*(t+1))
    return None
def abstract(inv):
    if not inv: return None
    pos={}
    for w,ps in inv.items():
        for p in ps: pos[p]=w
    return ' '.join(pos[i] for i in sorted(pos))
def one(doi):
    d=get('https://api.openalex.org/works/doi:'+urllib.parse.quote(doi,safe='/')+'?select=title,publication_year,primary_location,open_access,best_oa_location,locations,abstract_inverted_index,authorships,biblio')
    if not d or d.get('_404'): return doi,{'found':False}
    pl=(d.get('primary_location') or {}).get('source') or {}
    return doi,{'found':True,'title':d.get('title'),'year':d.get('publication_year'),'journal':pl.get('display_name'),'abstract':abstract(d.get('abstract_inverted_index')),'oa':(d.get('open_access') or {}).get('is_oa'),'oa_url':(d.get('open_access') or {}).get('oa_url'),'locs':[(l.get('landing_page_url'),l.get('pdf_url'),l.get('is_oa')) for l in (d.get('locations') or [])][:6],'first_author':((d.get('authorships') or [{}])[0].get('author') or {}).get('display_name')}
src=json.load(open(HERE+'/gq_sources.json'))
dois=sorted({s['doi'] for s in src if s['doi']}); todo=[d for d in dois if d not in cache]
print(len(dois),'DOIs,',len(todo),'to fetch')
with cf.ThreadPoolExecutor(5) as ex:
    for doi,r in ex.map(one,todo): cache[doi]=r
json.dump(cache,open(CACHE,'w'),ensure_ascii=False)
print(sum(1 for d in dois if cache[d].get('found')),'found;',sum(1 for d in dois if cache[d].get('abstract')),'with abstract;',sum(1 for d in dois if cache[d].get('oa')),'open access')
