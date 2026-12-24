"""Step 3: download Europe PMC full text (JATS XML) and supplementary-file zips for every source paper that has a PMC copy. Files go to /home/claude/work/epmc/ (not committed)."""
import json, os, time, urllib.request, concurrent.futures as cf
HERE=os.path.dirname(os.path.abspath(__file__)); OUT='/home/claude/work/epmc/'
cache=json.load(open(HERE+'/epmc_cache.json')); src=json.load(open(HERE+'/gq_sources.json'))
def get(url,tries=3):
    for t in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'WheatBase-curation/1.0'}),timeout=90) as r: return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code in (404,): return e.code,b''
            time.sleep(2*(t+1))
        except Exception: time.sleep(2*(t+1))
    return 0,b''
def one(p):
    pm=p
    r={'pmcid':pm}
    if not os.path.exists(OUT+pm+'.xml'):
        st,b=get('https://www.ebi.ac.uk/europepmc/webservices/rest/%s/fullTextXML'%pm)
        if st==200 and b: open(OUT+pm+'.xml','wb').write(b)
        r['xml']=st
    else: r['xml']=200
    if not os.path.exists(OUT+pm+'.suppl.zip'):
        st,b=get('https://www.ebi.ac.uk/europepmc/webservices/rest/%s/supplementaryFiles'%pm)
        if st==200 and b[:2]==b'PK': open(OUT+pm+'.suppl.zip','wb').write(b)
        r['suppl']=st if b[:2]!=b'PK' else 200
    else: r['suppl']=200
    return r
pm=sorted({cache[s['doi']]['pmcid'] for s in src if s['doi'] and cache.get(s['doi'],{}).get('pmcid')})
print(len(pm),'PMC papers')
with cf.ThreadPoolExecutor(4) as ex: res=list(ex.map(one,pm))
import collections; print(collections.Counter((r['xml'],r['suppl']) for r in res))
