import json,re,os,collections,unicodedata
S='/tmp/claude-0/-home-claude/00583e43-a309-532b-9f1b-7957bcf4ea95/scratchpad/'
d=json.load(open('attr3.json'));P=d['P'];B=d['B']
def an(s): return unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode()
def nz(s): return re.sub(r'[^a-z0-9]','',an(s).lower())
TX={}
def txt(k):
    pdf=P[k]['pdf']
    if pdf not in TX:
        p=S+'papers/txt/'+pdf[:-4]+'.txt'
        TX[pdf]=nz(open(p,errors='ignore').read()) if pdf.endswith('.pdf') and os.path.exists(p) else None
    return TX[pdf]
exec(open('attr.py').read().split('def toks')[0].split('TOK=')[1].join(['TOK=','']) if False else '')
TOK=re.compile(r"\bQ[A-Za-z]{1,6}[.\-_][A-Za-z0-9.\-_]+|\b(?:X?(?:gwm|wmc|barc|cfd|cfa|gdm|wms|psp|psr|glk|cdo|bcd|mwg|gpw|cnl|swes|ksum|wPt)[\-_]?\d+[a-z]?)|\bIW[AB]\d{3,6}\b|\bAX[\-_]?\d{6,}|\bwPt[\-_]\d+|\b(?:BS|BobWhite_c|Excalibur_c|Kukri_c|RAC875_c|Tdurum_contig|wsnp_|Ku_c|tplb|CAP|Ra_c|BS000)\w+|\bS\d[ABD]_\d{5,}",re.I)
def toks(b):
    t=' '.join(' '.join(x for x in r if x) for r in b['data']+[b['header']])
    return {nz(x) for x in TOK.findall(t) if len(nz(x))>=5}
stat=collections.Counter();fix=0
for i,b in enumerate(B):
    k=b['paper']
    if k is None or isinstance(k,list): continue
    T=toks(b)
    if len(T)<2: stat['few tokens']+=1;continue
    t=txt(k)
    if t is None: stat['no pdf text']+=1;continue
    s=sum(1 for x in T if x in t)/len(T)
    b['tokfrac']=s
    if s>=0.5: stat['agree']+=1
    elif s>0: stat['partial']+=1
    else:
        # search neighbours
        best=max(((sum(1 for x in T if x in (txt(j) or '')),j) for j in range(max(0,k-20),min(len(P),k+21)) if j!=k),default=(0,None))
        if best[0]>=max(3,0.5*len(T)): stat['override to neighbour']+=1;b['paper_ref']=k;b['paper']=best[1];b['override']=True
        else: stat['no support (kept)']+=1
print(stat)
json.dump(d,open('attr3v.json','w'))
