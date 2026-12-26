"""Crossref check of the 25 papers supplied in Downloads/Major_genes (26 Dec 2026). Writes crossref_meta.json (title, authors, journal, volume, pages, year, type, retraction flags).
Tool: Python urllib, Crossref REST API (api.crossref.org/works/<doi>), accessed 26 Dec 2026."""
import re,json,urllib.error,urllib.request,urllib.parse,time,os
HERE=os.path.dirname(os.path.abspath(__file__))
DOIS={"Cigan2017":"10.1111/pbi.12633","Sun2019":"10.1111/tpj.14168","Wang2019":"10.1111/tpj.14440","Chai2022":"10.1016/j.molp.2022.01.013","DAttilia2026":"10.1016/j.plaphy.2025.110998",
"Torada2016":"10.1016/j.cub.2016.01.063","Zikhali2016":"10.1093/jxb/erv458","Buss2020":"10.1093/jxb/eraa443","Gasperini2012":"10.1093/jxb/ers138","Dong2026":"10.1093/plcell/koag081",
"Shorinola2016":"10.1093/jxb/erw194","Dixon2018":"10.1105/tpc.17.00961","Dixon2020":"10.1093/jxb/eraa252","Distelfeld2009":"10.1104/pp.108.129353","Sakuma2019":"10.1073/pnas.1815465116",
"Borrill2022":"10.1073/pnas.2209875119","Yan2006":"10.1073/pnas.0607142103","Zhang2022":"10.1126/science.abm0717","Kippes2015":"10.1073/pnas.1514883112","Yan2004":"10.1126/science.1094305",
"Shorinola2017":"10.3389/fpls.2017.01555","Sakuma2024":"10.3390/plants13030330","Khalid2023":"10.3390/genes14030699","Ma2022":"10.3390/plants11223116","Nakamaru2025":"10.1270/jsbbs.24071"}
out={}
def clean(t):
    t=re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",t)).strip()
    t=re.sub(r"\(\s+","(",t); t=re.sub(r"\s+\)",")",t); t=re.sub(r"\s+([,.:;])",r"\1",t)
    return t
for k,d in DOIS.items():
    req=urllib.request.Request("https://api.crossref.org/works/"+urllib.parse.quote(d),headers={"User-Agent":"WheatBase-curation/1.0"})
    try:
        for _try in range(6):
            try: m=json.load(urllib.request.urlopen(req,timeout=40))['message']; break
            except urllib.error.HTTPError as e:
                if e.code!=429 or _try==5: raise
                time.sleep(6+4*_try)
        au=[(a.get('family') or a.get('name') or '',(a.get('given') or '')) for a in m.get('author',[])]
        yr=((m.get('published-print') or m.get('issued') or {}).get('date-parts') or [[None]])[0][0]
        out[k]={"doi":d,"title":clean((m.get('title') or [''])[0]),"authors":au,"journal":(m.get('container-title') or [''])[0],"volume":m.get('volume'),"issue":m.get('issue'),"page":m.get('page') or m.get('article-number'),
                "year":yr,"type":m.get('type'),"updated_by":[(u.get('type'),u.get('DOI')) for u in m.get('update-to',[])+m.get('updated-by',[])] if (m.get('updated-by') or m.get('update-to')) else []}
        print(k,'OK',yr,out[k]['journal'],out[k]['volume'],out[k]['page'],'|',out[k]['title'][:90],'|',au[0] if au else None,len(au),out[k]['updated_by'])
    except Exception as e:
        out[k]={"doi":d,"error":str(e)}; print(k,'ERR',e)
    time.sleep(1.5)
json.dump(out,open(os.path.join(HERE,'crossref_meta.json'),'w'),indent=1,ensure_ascii=False)

# Gasperini et al. 2012: Crossref currently returns a 2014 correction notice for 10.1093/jxb/ers138 (a registry quirk); the article is checked in PubMed (PMID 22791821)
def pm(i):
    for t in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=%s"%i,headers={"User-Agent":"WheatBase-curation/1.0"}),timeout=40))['result'][i]
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            time.sleep(8*(t+1))
s=pm("22791821")
out['Gasperini2012']={"doi":"10.1093/jxb/ers138","title":s['title'].rstrip('.'),"authors":[[a['name'].split()[0],' '.join(a['name'].split()[1:])] for a in s['authors']],"journal":"Journal of Experimental Botany",
  "volume":s['volume'],"issue":None,"page":"4419-4436","year":2012,"type":"journal-article","source":"PubMed PMID 22791821 (Crossref currently returns a 2014 correction notice for this DOI; DOI as printed on the paper)"}
json.dump(out,open(os.path.join(HERE,'crossref_meta.json'),'w'),indent=1,ensure_ascii=False)
print('Gasperini2012',out['Gasperini2012']['title'])
