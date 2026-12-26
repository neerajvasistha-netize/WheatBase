"""Fetch PubMed abstracts and PMC full text (where open) for the picked papers; write picks_data.json; full texts go to /home/claude/work/sutexts (not committed)."""
import json,re,sys,time,os,urllib.request,urllib.parse
import xml.etree.ElementTree as ET
sys.path.insert(0,'.')
from picks import PICKS
UA={'User-Agent':'WheatBase-curation/1.0'}
B='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
def get(u):
    err=None
    for i in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read().decode()
        except Exception as e: err=e; time.sleep(2+2*i)
    raise err
meta={}
for f in ('pubmed_hits.json','extra_hits.json'):
    for g,v in json.load(open(f)).items():
        for x in v: meta[x['doi']]=x
dois=sorted({d for v in PICKS.values() for d in v})
missing=[d for d in dois if d not in meta]; print('missing from hits',missing)
OUT='/home/claude/work/sutexts'; os.makedirs(OUT,exist_ok=True)
data={}
for d in dois:
    m=meta.get(d)
    if not m: continue
    rec={'doi':d,'pmid':m['pmid'],'pmcid':m.get('pmcid'),'title':m['title'],'journal':m.get('journal'),'year':m.get('year')}
    try:
        x=ET.fromstring(get(B+'efetch.fcgi?db=pubmed&retmode=xml&id='+m['pmid']))
        rec['abstract']=' '.join(''.join(a.itertext()) for a in x.iter('AbstractText'))
    except Exception as e: rec['abstract']=''; print('ERR abs',d,str(e)[:50])
    time.sleep(0.4)
    if m.get('pmcid'):
        try:
            t=get(B+'efetch.fcgi?db=pmc&retmode=xml&id='+m['pmcid']); root=ET.fromstring(t)
            txt=' '.join(' '.join(''.join(e.itertext()).split()) for e in root.iter('p'))
            open(f"{OUT}/{d.replace('/','_')}.txt",'w').write(txt); rec['fulltext_len']=len(txt)
        except Exception as e: rec['fulltext_len']=0; print('ERR pmc',d,str(e)[:50])
        time.sleep(0.5)
    data[d]=rec; print('ok',d,rec.get('fulltext_len'),flush=True)
json.dump(data,open('picks_data.json','w'),indent=1)
