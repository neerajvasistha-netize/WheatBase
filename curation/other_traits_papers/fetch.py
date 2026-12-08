import json,urllib.request,urllib.parse,time,xml.etree.ElementTree as ET
B="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
ids=list(json.load(open('pm_hits.json')))
out={}
def txt(e): return ''.join(e.itertext()).strip() if e is not None else ''
for k in range(0,len(ids),200):
    data=urllib.parse.urlencode({'db':'pubmed','id':','.join(ids[k:k+200]),'retmode':'xml'}).encode()
    for i in range(5):
        try: x=urllib.request.urlopen(B,data=data,timeout=120).read(); break
        except Exception as e: time.sleep(3+i*3)
    root=ET.fromstring(x)
    for a in root.findall('.//PubmedArticle'):
        pmid=a.findtext('.//MedlineCitation/PMID')
        art=a.find('.//Article')
        au=[]
        for p in art.findall('.//AuthorList/Author'):
            ln=p.findtext('LastName'); ini=p.findtext('Initials')
            au.append(f"{ln} {ini}" if ln else txt(p.find('CollectiveName')))
        yr=art.findtext('.//Journal/JournalIssue/PubDate/Year') or (art.findtext('.//Journal/JournalIssue/PubDate/MedlineDate') or '')[:4]
        if not yr:
            yr=a.findtext('.//PubmedData/History/PubMedPubDate[@PubStatus="pubmed"]/Year') or ''
        ids_=a.findall('.//PubmedData/ArticleIdList/ArticleId')
        doi=next((i.text for i in ids_ if i.get('IdType')=='doi'),'') or ''
        pmc=next((i.text for i in ids_ if i.get('IdType')=='pmc'),'') or ''
        if not doi:
            doi=next((e.text for e in art.findall('ELocationID') if e.get('EIdType')=='doi'),'') or ''
        out[pmid]=dict(pmid=pmid,title=txt(art.find('ArticleTitle')),abstract=' '.join(txt(t) for t in art.findall('.//Abstract/AbstractText')),
            authors=au,year=yr,journal=art.findtext('.//Journal/Title') or '',doi=doi,pmcid=pmc,
            pt=[txt(p) for p in art.findall('.//PublicationTypeList/PublicationType')])
    print(k,len(out),flush=True); time.sleep(0.4)
json.dump(out,open('pm_recs.json','w'))
