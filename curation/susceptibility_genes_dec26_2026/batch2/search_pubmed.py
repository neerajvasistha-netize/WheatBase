"""PubMed search for each listed gene (NCBI E-utilities esearch + esummary). Output: pubmed_hits.json"""
import json,urllib.request,urllib.parse,time,sys
sys.path.insert(0,'.')
from genes_list import G
UA={'User-Agent':'WheatBase-curation/1.0'}
def get(u):
    err=None
    for i in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode())
        except Exception as e: err=e; time.sleep(1.5+1.5*i)
    raise err
B='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
out={}
for g,trait,terms in G:
    ids=[]
    for t in terms:
        q=f'"{t}"[Title/Abstract] AND (wheat OR Triticum)' if ' ' not in t else f'{t}[Title/Abstract]'
        try: r=get(B+'esearch.fcgi?db=pubmed&retmode=json&retmax=8&sort=relevance&term='+urllib.parse.quote(q))
        except Exception as e: print('ERR',g,t,str(e)[:50],flush=True); continue
        for i in r['esearchresult']['idlist']:
            if i not in ids: ids.append(i)
        time.sleep(0.4)
    hits=[]
    if ids:
        try:
            s=get(B+'esummary.fcgi?db=pubmed&retmode=json&id='+','.join(ids))['result']
            for i in ids:
                x=s.get(i); 
                if not x: continue
                doi=next((a['value'] for a in x.get('articleids',[]) if a['idtype']=='doi'),None)
                pmc=next((a['value'] for a in x.get('articleids',[]) if a['idtype']=='pmc'),None)
                hits.append({'pmid':i,'doi':doi,'pmcid':pmc,'title':x['title'],'journal':x.get('source'),'year':x.get('pubdate','')[:4],'first':(x.get('authors') or [{}])[0].get('name')})
        except Exception as e: print('ERR sum',g,str(e)[:50],flush=True)
        time.sleep(0.4)
    out[g]=hits; print('done',g,len(hits),flush=True)
json.dump(out,open('pubmed_hits.json','w'),indent=1)
