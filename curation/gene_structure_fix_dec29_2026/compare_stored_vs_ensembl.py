"""Compare the stored genome-browser models (web/gb/genes_<chr>.json) with the Ensembl REST canonical transcript for the sample genes:
counts of exons, introns, exons with 5' UTR / CDS / 3' UTR, and exon lengths. Usage: python3 -I compare_stored_vs_ensembl.py [web dir]"""
import gzip,sys
import json,re,collections
HERE=__file__.rsplit('/',1)[0];WEB=sys.argv[1] if len(sys.argv)>1 else '/home/claude/wheatnhr-atlas/web'
d=json.load(gzip.open(HERE+'/sample_models_866.json.gz','rt'));gr=d['gr'];en=d['en']
cache={}
def genes(c):
    if c not in cache:
        cache[c]={x[0]:x for x in json.load(open(f'{WEB}/gb/genes_{c}.json'))}
    return cache[c]
def counts(exons,strand,cs,ce):
    n=len(exons)
    c={'exons':n,'introns':n-1,'u5':0,'cds':0,'u3':0}
    if cs is None: return c
    for a,b in exons:
        low=a<=min(b,cs-1); mid=max(a,cs)<=min(b,ce); hi=max(a,ce+1)<=b
        if strand>0: c['u5']+=low;c['u3']+=hi
        else: c['u3']+=low;c['u5']+=hi
        c['cds']+=mid
    return c
def off_counts(x):
    num,s,L,strand,ex,cds=x[:6]
    exons=[(ex[i],ex[i+1]) for i in range(0,len(ex),2)]
    if not cds: return counts(exons,strand,None,None),exons,[]
    cdsx=[(cds[i],cds[i+1]) for i in range(0,len(cds),2)]
    return counts(exons,strand,cdsx[0][0],cdsx[-1][1]),exons,cdsx
def ens_model(e):
    ts=e['Transcript'];can=(e.get('canonical_transcript') or '').rstrip('.')
    t=next((x for x in ts if x['id']==can),None) or ts[0]
    return t
def ens_counts(e):
    t=ens_model(e);strand=e['strand']
    ex=sorted([(x['start'],x['end']) for x in t['Exon']]);tr=t.get('Translation')
    return counts(ex,strand,tr['start'] if tr else None,tr['end'] if tr else None),t
st=collections.Counter();bad=[]
for gid,e in en.items():
    m=re.match(r'TraesCS([1-7][ABD])02G(\d{6})',gid)
    if not m: continue
    c,n=m.group(1),int(m.group(2))
    g=genes(c).get(n)
    if g is None: st['not in offline']+=1; continue
    oc,oex,ocds=off_counts(g)
    ec,t=ens_counts(e)
    st['compared']+=1
    if oc!=ec:
        st['differ']+=1; bad.append((gid,ec,oc,len(e['Transcript'])))
    else:
        # compare exon lengths too
        el=sorted([x['end']-x['start']+1 for x in t['Exon']]); ol=sorted([b-a+1 for a,b in oex])
        if el!=ol: st['same counts, different exon lengths']+=1
print(st)
for b in bad[:30]: print(b)
