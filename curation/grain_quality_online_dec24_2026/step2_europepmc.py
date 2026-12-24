"""Step 2: Europe PMC record for every source DOI (title, journal, year, abstract, PMCID, open-access flag, supplementary files flag)."""
import json, os, sys, time, urllib.parse, urllib.request, concurrent.futures as cf
HERE=os.path.dirname(os.path.abspath(__file__))
CACHE=HERE+'/epmc_cache.json'
cache=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
def get(url,tries=4):
    for t in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'WheatBase-curation/1.0'}),timeout=40) as r: return r.read()
        except Exception as e:
            time.sleep(1.5*(t+1)); err=e
    return None
def lookup(doi):
    q=urllib.parse.quote('DOI:"%s"'%doi)
    b=get('https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=%s&format=json&resultType=core&pageSize=3'%q)
    if not b: return {'doi':doi,'error':'no response'}
    d=json.loads(b); res=d.get('resultList',{}).get('result',[])
    if not res: return {'doi':doi,'found':False}
    r=res[0]
    return {'doi':doi,'found':True,'title':r.get('title'),'journal':(r.get('journalInfo') or {}).get('journal',{}).get('title') or r.get('bookOrReportDetails'),'year':r.get('pubYear'),'abstract':r.get('abstractText'),'pmid':r.get('pmid'),'pmcid':r.get('pmcid'),'isOpenAccess':r.get('isOpenAccess'),'inEPMC':r.get('inEPMC'),'inPMC':r.get('inPMC'),'hasSuppl':r.get('hasSuppl'),'authors':r.get('authorString'),'source':r.get('source')}
if __name__=='__main__':
    src=json.load(open(HERE+'/gq_sources.json'))
    dois=sorted({s['doi'] for s in src if s['doi']})
    todo=[d for d in dois if d not in cache or cache[d].get('error')]
    print(len(dois),'DOIs;',len(todo),'to look up')
    with cf.ThreadPoolExecutor(6) as ex:
        for r in ex.map(lookup,todo): cache[r['doi']]=r
    json.dump(cache,open(CACHE,'w'),ensure_ascii=False)
    import collections
    c=collections.Counter()
    for d in dois:
        r=cache[d]; c['found' if r.get('found') else 'not found']+=1
        if r.get('found'): c['OA' if r.get('isOpenAccess')=='Y' else 'closed']+=1; c['abstract' if r.get('abstract') else 'no abstract']+=1; c['PMCID' if r.get('pmcid') else 'no PMCID']+=1
    print(dict(c))
