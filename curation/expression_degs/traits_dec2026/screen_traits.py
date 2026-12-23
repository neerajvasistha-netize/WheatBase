"""List the supplementary files of each candidate in the PMC open-access dataset, read the main text, and flag wheat transcriptome papers that report DEGs
and have supplementary files. Writes lists/<PMC>.tsv, txt/<PMC>.txt, screen.tsv (run in a scratch folder with candidates.tsv)."""
import csv,re,os,sys,urllib.request,concurrent.futures as cf,xml.etree.ElementTree as ET
B="https://pmc-oa-opendata.s3.amazonaws.com/"
os.makedirs('lists',exist_ok=True);os.makedirs('txt',exist_ok=True)
done=set()
for f in sys.argv[1:]:
    done|={r['pmcid'] for r in csv.DictReader(open(f),delimiter='\t')}
C=[r for r in csv.DictReader(open('candidates.tsv'),delimiter='\t') if r['pmcid'] not in done]
print(len(C),'new candidates (skipping',len(done),'already screened)',flush=True)
def lst(p):
    keys=[];tok=''
    while True:
        u=f"{B}?list-type=2&prefix={p}.&max-keys=1000"+(f"&continuation-token={urllib.parse.quote(tok)}" if tok else '')
        x=urllib.request.urlopen(u,timeout=60).read().decode()
        ns={'s':'http://s3.amazonaws.com/doc/2006-03-01/'};r=ET.fromstring(x)
        for c in r.findall('s:Contents',ns): keys.append((c.find('s:Key',ns).text,c.find('s:Size',ns).text))
        if r.find('s:IsTruncated',ns).text=='true': tok=r.find('s:NextContinuationToken',ns).text
        else: break
    return keys
import urllib.parse
def work(r):
    p=r['pmcid']
    try:
        keys=lst(p)
        if not keys: return r|{'sup':'','nsup':0,'deg':False,'seq':False,'host':False,'note':'not in OA dataset'}
        vers=sorted({k.split('/')[0] for k,_ in keys},key=lambda v:int(v.split('.')[-1]));v=vers[-1]
        keys=[(k,s) for k,s in keys if k.startswith(v+'/')]
        open(f'lists/{p}.tsv','w').write('\n'.join(f'{k}\t{s}' for k,s in keys))
        sup=[k for k,s in keys if re.search(r'\.(xlsx|xlsm|xls|csv|tsv|txt|zip|gz|docx)$',k,re.I) and not re.search(r'/PMC\d+\.\d+\.(txt|xml|json|pdf)$',k)]
        txt=''
        try: txt=urllib.request.urlopen(f'{B}{v}/{v}.txt',timeout=90).read().decode('utf8','ignore')
        except Exception: pass
        open(f'txt/{p}.txt','w').write(txt)
        deg=bool(re.search(r'differentially expressed|\bDEGs?\b|differential expression|differentially regulated',txt,re.I))
        seq=bool(re.search(r'RNA-?seq|RNA sequencing|transcriptom',txt,re.I))
        host=bool(re.search(r'wheat|Triticum',r['title'],re.I)) or len(re.findall(r'Triticum aestivum|bread wheat|common wheat',txt))>=2
        return r|{'sup':' '.join(os.path.basename(k) for k in sup),'nsup':len(sup),'deg':deg,'seq':seq,'host':host,'note':''}
    except Exception as e:
        return r|{'sup':'','nsup':0,'deg':False,'seq':False,'host':False,'note':str(e)[:60]}
out=[]
with cf.ThreadPoolExecutor(8) as ex:
    for i,o in enumerate(ex.map(work,C)):
        out.append(o)
        if i%100==0: print(i,flush=True)
F=['pmcid','year','first_author','title','journal','doi','traits','sup','nsup','deg','seq','host','note']
with open('screen.tsv','w',newline='') as f:
    w=csv.DictWriter(f,F,delimiter='\t',extrasaction='ignore');w.writeheader();w.writerows(out)
ok=[o for o in out if o['deg'] and o['seq'] and o['host'] and o['nsup']>0]
print('candidates with supplements:',len(ok),flush=True)
open('ids.txt','w').write('\n'.join(o['pmcid'] for o in ok))
