"""NCBI Gene positions (RefSeq v2.1, GCF_018294505.1) for the genes of the 30 Dec 2026 batch, and the GenBank-accession-to-gene links that tie each gene to a paper.
Writes ncbi_positions.json. Start and end are the values NCBI returns (the smaller and the larger of chrstart and chrstop), as in the 26 Dec 2026 batch.
Tool: Python urllib, NCBI E-utilities (elink nuccore->gene, esummary gene), accessed 30 Dec 2026."""
import json,os,time,urllib.request
HERE=os.path.dirname(os.path.abspath(__file__))
CHR={f"NC_{57794+i:06d}.1":c for i,c in enumerate("1A 1B 1D 2A 2B 2D 3A 3B 3D 4A 4B 4D 5A 5B 5D 6A 6B 6D 7A 7B 7D".split())}
GENES=["100037629","123107476","100037619","123071043","123150313","543392","100037533","123042123","123050074","543131","123082534","123082535","123183422"]
ACC="AY596268 AY596270 EF070148 EF070149 EF428113 EF428114 EF428115 EF428116 EF428117 EF428118 HQ228149 HQ228150 HQ228152 JN632507 JN632508".split()
def get(u):
    for t in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"WheatBase-curation/1.0"}),timeout=40))
        except Exception as e: time.sleep(3*(t+1)); err=e
    raise err
B="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
acc={}
for a in ACC:
    r=get(B+f"elink.fcgi?dbfrom=nuccore&db=gene&id={a}&retmode=json")
    try: acc[a]=r['linksets'][0]['linksetdbs'][0]['links']
    except Exception: acc[a]=[]
    time.sleep(0.4)
s=get(B+"esummary.fcgi?db=gene&retmode=json&id="+",".join(GENES))['result']
out={"acc_to_gene":acc,"genes":{}}
for g in GENES:
    x=s[g]; gi=x['genomicinfo'][0]
    out["genes"][g]={"symbol":x['name'],"description":x['description'],"aliases":x.get('otheraliases',''),"chr":CHR[gi['chraccver']],"nc":gi['chraccver'],
                     "start":min(gi['chrstart'],gi['chrstop']),"end":max(gi['chrstart'],gi['chrstop'])}
    print(g,out["genes"][g])
json.dump(out,open(os.path.join(HERE,'ncbi_positions.json'),'w'),indent=1)
