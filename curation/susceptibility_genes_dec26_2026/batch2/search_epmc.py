import json,urllib.request,urllib.parse,time,sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'.')
from genes_list import G
UA={'User-Agent':'WheatBase-curation/1.0'}
def get(u):
    err=None
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read().decode()
        except Exception as e: err=e; time.sleep(1+i)
    raise err
def one(item):
    g,trait,terms=item; seen={}
    for t in terms:
        q=f'"{t}" AND (wheat OR Triticum)' if ' ' not in t else t
        u='https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=lite&pageSize=8&sort=RELEVANCE&query='+urllib.parse.quote(q)
        try: r=json.loads(get(u))
        except Exception as e: print('ERR',g,t,str(e)[:60],flush=True); continue
        for x in r['resultList']['result']:
            seen.setdefault(x.get('doi') or x['id'],{k:x.get(k) for k in('id','source','pmid','pmcid','doi','title','authorString','journalTitle','pubYear','isOpenAccess')})
    print('done',g,len(seen),flush=True)
    return g,list(seen.values())
with ThreadPoolExecutor(6) as ex: out=dict(ex.map(one,G))
json.dump(out,open('epmc_hits.json','w'),indent=1)
