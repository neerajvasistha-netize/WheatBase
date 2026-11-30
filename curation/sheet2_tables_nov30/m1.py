import json,re,collections,openpyxl
B=json.load(open('blocks.json'))
def nz(s): return re.sub(r'[^a-z0-9]','',str(s).lower())
# reference positions
refs=[]
for i,b in enumerate(B):
    for r in ([b['header']]+b['rows']):
        if r and r[0] and r[0].startswith('Reference:'): refs.append((i,r[0]))
    for c in b['cits']: refs.append((i,c))
def isheader(row):
    t=' '.join(x for x in row if x)
    nums=len(re.findall(r'\d+\.\d+',t))
    return nums<=1 and bool(re.search(r'QTL|LOD|Marker|Chrom|Locus|Trait|Gene|Position|SNP',t,re.I))
# assign effective header
lasth=None
for b in B:
    if isheader(b['header']): lasth=b['header']; b['eh']=b['header']; b['data']=b['rows']
    else: b['eh']=lasth or []; b['data']=[b['header']]+b['rows']
json.dump(B,open('blocks2.json','w'))
def near(i,w=3):
    return [t for j,t in refs if i-w<=j<=i+w]
