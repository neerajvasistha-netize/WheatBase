"""Crossref check of the gene-reference papers downloaded on 30 Dec 2026 (WheatBase_gene_references_publisher_wise.csv) that had no gene record yet.
Writes crossref_meta.json (title, authors, journal, volume, pages, year, type, notices). Tool: Python urllib, Crossref REST API (api.crossref.org/works/<doi>), accessed 30 Dec 2026."""
import re,json,urllib.error,urllib.request,urllib.parse,time,os
HERE=os.path.dirname(os.path.abspath(__file__))
DOIS={"Vagujfalvi2003":"10.1007/s00438-003-0806-6","Zhu2014":"10.1007/s00122-014-2290-2","Alvarez2016":"10.1007/s10142-016-0490-3","Singh2018":"10.1007/s11103-018-0749-2",
"Sun2005":"10.1007/s11032-005-6618-0","He2007":"10.1007/s00122-007-0539-8","Massa2007":"10.1007/s00122-007-0514-4","Sun2011":"10.1007/s10142-010-0201-4","Beecher2012":"10.1007/s00122-012-1801-2",
"Geyer2018":"10.1007/s00438-017-1396-z","Bian2023":"10.1007/s00122-023-04502-y","Ellis2005":"10.1007/s00122-005-2008-6","Korzun1998":"10.1007/s001220050845","Worland1998":"10.1007/s001220050846",
"Hanif2016":"10.1007/s11032-015-0425-z","Kippes2016":"10.1007/s00122-016-2713-3","Bonnin2008":"10.1007/s00122-007-0676-0","Ni2017":"10.1038/ncomms15121","Xia2017":"10.1038/ncomms15407",
"Melonek2021":"10.1038/s41467-021-21225-0","Wang2015a":"10.1038/ng.3352","Wang2015b":"10.1038/ng.3346","Barrero2015":"10.1186/s13059-015-0665-6"}
def clean(t):
    t=re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",t)).strip()
    t=re.sub(r"\(\s+","(",t); t=re.sub(r"\s+\)",")",t); t=re.sub(r"\s+([,.:;])",r"\1",t)
    return t
out={}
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
        print(k,'OK',yr,out[k]['journal'],out[k]['volume'],out[k]['page'],'|',out[k]['title'][:80],'|',au[0] if au else None,len(au),out[k]['updated_by'])
    except Exception as e:
        out[k]={"doi":d,"error":str(e)}; print(k,'ERR',e)
    time.sleep(1.2)
json.dump(out,open(os.path.join(HERE,'crossref_meta.json'),'w'),indent=1,ensure_ascii=False)
