import json,re,unicodedata,collections
B=json.load(open('blocks2.json')) if False else None
exec(open('m1.py').read())
def an(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
anch=[]
for i,b in enumerate(B):
    for r in [b['header']]+b['rows']:
        c=(r[0] or '') if r else ''
        m=re.match(r"Reference:\s*([A-Z][A-Za-z'\- ]+?)\s+[A-Z]{1,3}\b",c) or re.search(r"\bof ([A-Z][A-Za-z'\-]+) et al\.,? \d{4}",c) or re.search(r"in ([A-Z][A-Za-z'\-]+) et al\. \(\d{4}\)",c)
        if not m: m=re.match(r"([A-Z][a-z'\-]+(?:-[A-Z][a-z]+)?) [A-Z]{1,2}[A-Z]?, [A-Z].{5,300}\b(?:19|20)\d\d",c)
        if not m: m=re.match(r"([A-Z][a-z'\-]+) (?:and [A-Z][a-z]+ |et al\.? )\(?(?:19|20)\d\d",c)
        if m: anch.append((i,an(m.group(1).split()[0])))
    for c in b['cits']:
        m=re.match(r"([A-Za-z'\-]+)",c)
        if m and not c[0].islower() and 'pdf' not in c: anch.append((i,an(m.group(1))))
anch.sort()
# remove anchors that break alphabetical monotonicity (longest non-decreasing subsequence)
import bisect
seq=[a for _,a in anch];n=len(seq)
best=[1]*n;prev=[-1]*n
for i in range(n):
    for j in range(max(0,i-60),i):
        if seq[j]<=seq[i] and best[j]+1>best[i]: best[i]=best[j]+1;prev[i]=j
k=max(range(n),key=lambda i:best[i]);keep=[]
while k>=0: keep.append(anch[k]);k=prev[k]
keep=keep[::-1]
print('anchors',len(anch),'kept',len(keep))
json.dump(keep,open('anchors.json','w'))
def rng(i):
    p=[a for j,a in keep if j<=i]; q=[a for j,a in keep if j>=i]
    return (p[-1] if p else 'a', q[0] if q else 'zzzz')
