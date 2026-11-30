import json,re,os,openpyxl,collections
exec(open('attr4.py').read().split("ref_at={}")[0])   # SRC, match_src, nz, an, W, year, first_sur
SRC.update(json.load(open('attr4.json'))['NEW'])
T='/tmp/claude-0/-home-claude/00583e43-a309-532b-9f1b-7957bcf4ea95/scratchpad/papers/txt/'
U=[tuple(str(x).strip() for x in r if x not in (None,'') and str(x).strip()!='None') for r in openpyxl.load_workbook('pieces_user.xlsx',read_only=True)['Sheet2'].iter_rows(values_only=True)]
O=[tuple(str(x).strip() for x in r if x not in (None,'') and str(x).strip()!='None') for r in rows]
Oi={}
for i,r in enumerate(O): Oi.setdefault(r,[]).append(i)
LEAD=re.compile(r"^([A-Z][A-Za-z'À-ſ\-]+)(?:,? (?:and|&) [A-Z][a-z]+|, [A-Z][a-z]+,? (?:and|&) [A-Z][a-z]+| et al\.?)? \(((?:19|20)\d\d)[a-z]?\)\s*\(")
def short_match(t):
    m=LEAD.match(t)
    if not m: return None
    sur,yr=nz(m.group(1)),int(m.group(2))
    cand=[k for k,s in SRC.items() if nz(re.split(r'[ ,]',s.get('short',''))[0])==sur and year(s.get('short','') or '')==yr]
    if len(cand)==1: return cand[0]
    w=W(t);sc=sorted(((len(w&SW.get(k,set())),k) for k in cand),reverse=True)
    if sc and (len(sc)==1 or sc[0][0]>sc[1][0]): return sc[0][1]
    dm=re.search(r'10\.\d{4,9}/[^\s,;)]+',t)
    if dm:
        k=byurl.get(nz(dm.group().rstrip('.)')))
        if k: return k[0]
    return cand[0] if cand else None
marks=[]
for i,u in enumerate(U):
    if len(u)<1: continue
    c=u[0]
    k=None
    if len(u)==1 and (c.startswith('Reference') and len(c)>30 or re.match(r"^[A-Z][A-Za-z'\-]+, [A-Z]\.",c)): k=match_src(c)[0]
    elif len(u)<=2 and c.startswith('Title:'): k=match_src(c.replace('Title:',''))[0] or None
        # title only: match by title words
    elif len(u)==1 and LEAD.match(c): k=short_match(c)
    if c.startswith('Title:') and not k:
        w=W(c);sc=sorted(((len(w&SW.get(kk,set())),kk) for kk in SRC),reverse=True);k=sc[0][1] if sc[0][0]>=5 else None
    if k: marks.append((i,k,c[:70]))
print(len(marks));[print(m[0]+1,SRC[m[1]]['short'],'|',m[2]) for m in marks]
json.dump(marks,open('pieces_marks.json','w'))

# ---- groups between marks; choose the paper above or below by the paper text, below by default ----
STOP=set('with from that this were have their they which using were also than across into between both each found used were within based study wheat resistance resistant susceptible table using markers marker mapped mapping identified detected population populations genetic genes gene chromosome chromosomes trait traits field seedling adult plant plants disease were analysis results lines line effect effects major minor novel locus loci among within'.split())
TOK=re.compile(r"\bQ[A-Za-z]{1,8}[.\-_][A-Za-z0-9.\-_]+|\bX?(?:gwm|wmc|barc|cfd|cfa|gdm|wPt|wpt|fcp)[\-_]?\d+|\bIW[AB]\d+|\b[A-Z][A-Za-z]*\s?\d{2,}[A-Za-z0-9\-]*\b|'[A-Z][\w ]+'")
def txt(k):
    s=SRC[k].get('short','');p=T+s+'.txt'
    return nz(open(p,errors='ignore').read()) if os.path.exists(p) else None
mi=[m[0] for m in marks];groups=[];start=0
for n,(i,k,_) in enumerate(marks+[(len(U),None,'')]):
    content=[j for j in range(start,i) if U[j] and j not in mi]
    if content: groups.append((content,marks[n-1][1] if n>0 else None,k))
    start=i+1
assign={};rep=[]
for content,above,below in groups:
    text=' '.join(' '.join(U[j]) for j in content)
    T_={nz(x) for x in TOK.findall(text) if len(nz(x))>=5}
    sc={}
    for k in (above,below):
        if k and k not in sc:
            t=txt(k);sc[k]=sum(1 for x in T_ if t and x in t)
    # evidence 2: words shared with the descriptive reference line itself (population, cultivar, gene names)
    def words(t): return {w.lower() for w in re.findall(r"[A-Za-z][A-Za-z0-9\-]{3,}|\d{3,}",t)}-STOP
    gw=words(text)
    lw={}
    for n2_,(i_,k_,c_) in enumerate(marks):
        pass
    la=[U[m[0]][0] for m in marks if m[1]==above];lb=[U[m[0]][0] for m in marks if m[1]==below]
    ea=max([len(gw&words(x)) for x in la] or [0]);eb=max([len(gw&words(x)) for x in lb] or [0])
    pdfs=[x for j in content for x in U[j] if x.lower().endswith('.pdf')]
    nm=lambda k: nz(SRC[k]['short'].split()[0]) if k else '#'
    if pdfs and above and any(nm(above) in nz(p) for p in pdfs): ch=above
    elif pdfs and below and any(nm(below) in nz(p) for p in pdfs): ch=below
    elif above and below and abs(sc.get(above,0)-sc.get(below,0))>=3 and min(sc.get(above,0),sc.get(below,0))==0 and False: ch=None
    elif above and below and above!=below and ((sc.get(above,0)>sc.get(below,0) and ea>=eb) or (ea>eb and sc.get(above,0)>=sc.get(below,0))): ch=above
    elif below: ch=below
    else: ch=above
    if content[0]+1==176: ch=next(k for k,v in SRC.items() if v.get('short')=='Collard et al. (2005)')  # owner-read: 2-49 x Janz BSA/QTL table is Collard 2005; its PDF in the folder is a different paper
    rep.append((content[0]+1,content[-1]+1,SRC[above]['short'] if above else None,sc.get(above),SRC[below]['short'] if below else None,sc.get(below),SRC[ch]['short'] if ch else None,ea,eb))
    for j in content:
        for oi in Oi.get(U[j],[]): assign[oi]=ch
for r in rep: print(r)
json.dump({str(k):v for k,v in assign.items()},open('pieces_assign.json','w'))
