"""Fetch the Ensembl Plants (REST, EG release 63) and Gramene (v67) gene models of the sample genes in sample_gene_ids.json and save
them as sample_models_866.json.gz ({"gr": Gramene models, "en": Ensembl models}). Usage: python3 -I fetch_sample_models.py"""
import gzip
import json,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
ids=json.load(open(__file__.rsplit('/',1)[0]+'/sample_gene_ids.json'))
def post(u,body,tries=3):
    err=None
    for k in range(tries):
        try:
            req=urllib.request.Request(u,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Accept':'application/json'})
            with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)
        except Exception as e: err=e; time.sleep(2)
    return {'error':str(err)}
def get(u,tries=3):
    err=None
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'Accept':'application/json'}),timeout=60) as r: return json.load(r)
        except Exception as e: err=e; time.sleep(2)
    return {'error':str(err)}
chunks=[ids[i:i+50] for i in range(0,len(ids),50)]
def one(ch):
    g=get('https://data.gramene.org/v67/genes?idList='+','.join(ch))
    e=post('https://rest.ensembl.org/lookup/id?expand=1',{'ids':ch,'species':'triticum_aestivum'})
    return g,e
gr={};en={}
with ThreadPoolExecutor(4) as ex:
    for g,e in ex.map(one,chunks):
        if isinstance(g,list):
            for j in g: gr[j['_id']]=j
        if isinstance(e,dict) and 'error' not in e:
            for k,v in e.items():
                if v: en[k]=v
json.dump({'gr':gr,'en':en},gzip.open(__file__.rsplit('/',1)[0]+'/sample_models_866.json.gz','wt'))
print(len(gr),len(en))
