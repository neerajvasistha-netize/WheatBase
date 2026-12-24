"""Step 3b: fetch only the JATS full-text XML for the PMC papers that still have none, biggest sources first (the supplement zips of step3 are slow).
Writes atomically so that it cannot clash with step3_fetch.py."""
import json, os, time, urllib.request, concurrent.futures as cf
HERE=os.path.dirname(os.path.abspath(__file__)); OUT='/home/claude/work/epmc/'
ep=json.load(open(HERE+'/epmc_cache.json')); src=json.load(open(HERE+'/gq_sources.json'))
need=sorted({(-s['n'],(ep.get(s['doi']) or {}).get('pmcid')) for s in src if s['doi'] and (ep.get(s['doi']) or {}).get('pmcid')})
need=[pm for n,pm in need if not os.path.exists(OUT+pm+'.xml')]
def get(pm):
    if os.path.exists(OUT+pm+'.xml'): return pm,'have'
    for t in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request('https://www.ebi.ac.uk/europepmc/webservices/rest/%s/fullTextXML'%pm,headers={'User-Agent':'WheatBase-curation/1.0'}),timeout=60) as r:
                b=r.read()
            if b[:5]==b'<?xml' or b[:1]==b'<':
                open(OUT+pm+'.xml.tmp3b','wb').write(b); os.replace(OUT+pm+'.xml.tmp3b',OUT+pm+'.xml'); return pm,'ok'
        except Exception as e: time.sleep(2*(t+1))
    return pm,'fail'
print(len(need),'to fetch',flush=True)
with cf.ThreadPoolExecutor(4) as ex:
    for pm,st in ex.map(get,need): print(pm,st,flush=True)
