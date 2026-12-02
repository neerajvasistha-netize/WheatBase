import json,re,collections,random
D='/tmp/claude-0/-home-claude/00583e43-a309-532b-9f1b-7957bcf4ea95/scratchpad/'
A=json.load(open(D+'tag219/atlas.json'));R=A['reports'];S=A['sources']
GW=re.compile(r'\b(GWAS|genome-wide association|association (?:mapping|panel|study|analysis)|diversity panel|association panel|MTA|QTN|marker-trait association)\b',re.I)
NAME=r"([A-Z0-9][\w\.\-'’/#]*(?: [\w\.\-'’/#\(\)]+){0,4}?)"
END=r"(?=[\.;,]\s|[\.;,]$|\)|$| \(| and | in | on | with | which| was| were| at | for | through| \|)"
P=[re.compile(r'\bdonor:? '+NAME+END),
   re.compile(r'\b(?:resistance|resistant|favou?rable|positive|effective) alleles? (?:(?:was|were|is|are) )?(?:from|derived from|contributed by|came from|inherited from) '+NAME+END,re.I),
   re.compile(r'\bresistance (?:(?:was|is) )?(?:derived |inherited |coming )?from '+NAME+END),
   re.compile(r'\bresistant parent,? '+NAME+END,re.I)]
BAD=re.compile(r'^(the|a|an|both|each|either|this|that|these|those|one|two|parent|parents|female|male|synthetic|unknown|not|its|their|alien|wild|chromosome|wheat|common|durum|/|-)$',re.I)
def donor(r):
    t=(r.get('note') or '')+' | '+(r.get('evidence') or '')
    for p in P:
        for m in p.finditer(t):
            x=m.group(1).strip().rstrip('.,;')
            x=re.sub(r'\s+(?:and|in|on|with)$','',x)
            if BAD.match(x.split()[0]) or len(x)<2 or len(x)>45: continue
            if re.match(r'^(?:Table|Fig|Supplementary|the)\b',x,re.I): continue
            return x,m.group(0)[:80]
    return None,None
def isgwas(r):
    if r['cls'] in('MTA','QTN'): return True
    if r['cls'] in('QTL',) and r['source'] in('Y26_s00122026053128','CHENG2024NAT','WU2025NG'): return True
    t=(r.get('note') or '')+' '+(r.get('evidence') or '')
    if r['cls']=='QTL' and GW.search(t) and not re.search(r'\b(RIL|DH|F2|BC\d|doubled haploid|recombinant inbred|population)\b',t): return True
    return False
res={};c=collections.Counter();ex=[]
for r in R:
    if isgwas(r): res[r['id']]={'donor':'Association panel','basis':'association study'};c['gwas']+=1;continue
    d,ev=donor(r)
    if d: res[r['id']]={'donor':d,'basis':'record note'};c['note']+=1;ex.append((r['cls'],d,ev))
    else: c['none_'+r['cls']]+=1
print(c)
random.seed(5)
for x in random.sample(ex,40): print(x)
json.dump(res,open(D+'donor/donor_auto.json','w'))
