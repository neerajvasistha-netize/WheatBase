import json,urllib.request,urllib.parse,time
UA={'User-Agent':'WheatBase-curation/1.0'}
B='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
def get(u):
    for i in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode())
        except Exception as e: err=e; time.sleep(2+i)
    raise err
Q={"TaSDN1":'SDN1 wheat yellow mosaic virus OR "TaSDN1" OR "small RNA degrading nuclease" wheat virus',
   "TaIMP-a":'importin wheat virus susceptibility OR "TaIMP-α" OR "TaIMPα" wheat mosaic virus',
   "TaMYC4":'TaMYC4 wheat Puccinia graminis OR stem rust MYC4 wheat susceptibility',
   "TaTGA13":'TaTGA13 wheat stripe rust',
   "TaEMB3003":'EMB3003 wheat Heterodera avenae',
   "TaNPR1_stem":'wheat NPR1 stem rust Puccinia graminis susceptibility NB-ARC',
   "TaSDN1b":'wheat Sdn1 OR SDN1 virus-induced gene silencing wheat yellow mosaic',
   "TaHRC_Su":'Fhb1 TaHRC deletion Fusarium head blight',
   "TaMP":'TaMP myristoylation wheat stripe rust',
   "Mds1":'Mds-1 Hessian fly heat shock protein wheat',
   "TaLr34s":'Lr34 susceptibility allele CRISPR wheat leaf rust'}
out={}
for k,q in Q.items():
    r=get(B+'esearch.fcgi?db=pubmed&retmode=json&retmax=6&sort=relevance&term='+urllib.parse.quote(q)); ids=r['esearchresult']['idlist']; time.sleep(0.4)
    s=get(B+'esummary.fcgi?db=pubmed&retmode=json&id='+','.join(ids))['result'] if ids else {}
    out[k]=[]
    print('##',k)
    for i in ids:
        x=s.get(i)
        if not x: continue
        doi=next((a['value'] for a in x.get('articleids',[]) if a['idtype']=='doi'),None); pmc=next((a['value'] for a in x.get('articleids',[]) if a['idtype']=='pmc'),None)
        out[k].append({'pmid':i,'doi':doi,'pmcid':pmc,'title':x['title'],'journal':x.get('source'),'year':x.get('pubdate','')[:4]})
        print('  ',x.get('pubdate','')[:4],(x.get('source') or '')[:16],'|',pmc or '-','|',doi,'|',x['title'][:100])
    time.sleep(0.4)
json.dump(out,open('extra_hits.json','w'),indent=1)
