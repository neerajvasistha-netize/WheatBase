import json,re,collections,sys
D='/tmp/claude-0/-home-claude/00583e43-a309-532b-9f1b-7957bcf4ea95/scratchpad/'
src2txt=json.load(open(D+'donor/src2txt.json'))
C={'USA':['USA','U.S.A','United States','U.S.'],'UK':['United Kingdom','UK','England','Scotland','Wales'],'China':['China','P.R. China','PR China'],'India':['India'],'Pakistan':['Pakistan'],
'Canada':['Canada'],'Australia':['Australia'],'Mexico':['Mexico','México'],'Germany':['Germany'],'France':['France'],'Italy':['Italy'],'Spain':['Spain'],'Switzerland':['Switzerland'],
'Austria':['Austria'],'Netherlands':['Netherlands'],'Belgium':['Belgium'],'Denmark':['Denmark'],'Sweden':['Sweden'],'Norway':['Norway'],'Finland':['Finland'],'Poland':['Poland'],'Czech Republic':['Czech Republic','Czechia'],
'Hungary':['Hungary'],'Romania':['Romania'],'Serbia':['Serbia'],'Croatia':['Croatia'],'Bulgaria':['Bulgaria'],'Russia':['Russia','Russian Federation'],'Ukraine':['Ukraine'],'Kazakhstan':['Kazakhstan'],'Turkey':['Turkey','Türkiye'],
'Iran':['Iran'],'Iraq':['Iraq'],'Syria':['Syria'],'Lebanon':['Lebanon'],'Israel':['Israel'],'Egypt':['Egypt'],'Morocco':['Morocco'],'Tunisia':['Tunisia'],'Algeria':['Algeria'],'Ethiopia':['Ethiopia'],'Kenya':['Kenya'],
'South Africa':['South Africa'],'Zambia':['Zambia'],'Nepal':['Nepal'],'Bangladesh':['Bangladesh'],'Japan':['Japan'],'Korea':['Korea'],'Argentina':['Argentina'],'Brazil':['Brazil'],'Uruguay':['Uruguay'],'Chile':['Chile'],
'Paraguay':['Paraguay'],'Bolivia':['Bolivia'],'New Zealand':['New Zealand'],'Lithuania':['Lithuania'],'Latvia':['Latvia'],'Estonia':['Estonia'],'Ireland':['Ireland'],'Portugal':['Portugal'],'Greece':['Greece'],'Slovakia':['Slovakia'],
'Afghanistan':['Afghanistan'],'Uzbekistan':['Uzbekistan'],'Saudi Arabia':['Saudi Arabia'],'Sudan':['Sudan'],'Tanzania':['Tanzania'],'Uganda':['Uganda'],'Rwanda':['Rwanda'],'Ecuador':['Ecuador'],'Colombia':['Colombia'],'Peru':['Peru'],'Azerbaijan':['Azerbaijan'],'Georgia (country)':[],'Belarus':['Belarus'],'Slovenia':['Slovenia']}
US_ST=['Kansas','Nebraska','North Dakota','South Dakota','Minnesota','Montana','Washington State','Pullman','Idaho','Oregon','Indiana','Ohio','Illinois','Michigan','Kentucky','Virginia','North Carolina','Georgia, USA','Arkansas','Louisiana','Texas','Oklahoma','Colorado','Maryland','Fargo','Manhattan, KS','St. Paul','Lincoln, NE','Raleigh','Blacksburg','Urbana','West Lafayette','Wooster']
CN=['Sichuan','Shaanxi','Henan','Jiangsu','Shandong','Hebei','Gansu','Yunnan','Hubei','Anhui','Beijing','Yangling','Chengdu','Nanjing','Zhengzhou','Tianshui','Xinjiang','Qinghai','Guizhou','Heilongjiang','Shanxi','Zhejiang','Fujian','Tianjin','Harbin','Wuhan','Taian','Jinan']
IN=['Ludhiana','Karnal','Varanasi','New Delhi','Pusa','Indore','Wellington, Tamil','Dharwad','Pantnagar','Hisar','Shimla','Uttar Pradesh','Madhya Pradesh','Haryana','Himachal','Uttarakhand','Bihar','West Bengal','Gujarat','Maharashtra','Karnataka','Tamil Nadu','Itanagar','Jammu']
CA=['Saskatchewan','Manitoba','Alberta','Ontario','Quebec','Saskatoon','Winnipeg','Lethbridge','Ottawa','Swift Current']
AU=['New South Wales','Queensland','Victoria, Australia','South Australia','Western Australia','Narrabri','Toowoomba','Wagga','Horsham','Perth','Adelaide']
MX=['Obregon','Obregón','El Batán','El Batan','Toluca','Sonora']
pats=[]
for k,al in C.items():
    for a in al: pats.append((re.compile(r'(?<![A-Za-z])'+re.escape(a)+r'(?![A-Za-z])'),k))
for lst,k in [(US_ST,'USA'),(CN,'China'),(IN,'India'),(CA,'Canada'),(AU,'Australia'),(MX,'Mexico')]:
    for a in lst: pats.append((re.compile(r'(?<![A-Za-z])'+re.escape(a)+r'(?![A-Za-z])'),k))
EXP=re.compile(r'\b(field|trials?|experiments? (?:was|were)|conducted|grown|planted|sown|nurser(?:y|ies)|locations?|stations?|sites?|evaluated|greenhouse|glasshouse|growth chamber|inoculated|seasons?|environments?)\b',re.I)
ORIG=re.compile(r'\b(origin(?:ated)?|collected|obtained|provided|kindly|donated|introduced|accessions? from|germplasm from|developed (?:by|at|in)|released|landraces? from|cultivars? from|lines? from|isolates? from|courtesy|supplied)\b',re.I)
def cut_refs(t):
    m=list(re.finditer(r'\n\s*(References|REFERENCES|Literature Cited|LITERATURE CITED|Bibliography)\s*\n',t))
    return t[:m[-1].start()] if m and m[-1].start()>len(t)*0.4 else t
def country(t):
    t=cut_refs(t);body=t
    sents=re.split(r'(?<=[\.\;])\s+',re.sub(r'\s+',' ',body))
    exp=collections.Counter();aff=collections.Counter()
    for s in sents:
        if len(s)>600: continue
        hits=set(k for p,k in pats if p.search(s))
        if not hits: continue
        if EXP.search(s) and not ORIG.search(s):
            for k in hits: exp[k]+=1
    head=re.sub(r'\s+',' ',t[:4000])
    for p,k in pats:
        n=len(p.findall(head))
        if n: aff[k]+=n
    if exp:
        top=exp.most_common();best=top[0][1]
        sel=[k for k,v in top if v>=max(2,best*0.5)] or [top[0][0]]
        if best>=2: return '; '.join(sel[:3]),'paper text (study locations)',dict(top[:5])
    if aff:
        top=aff.most_common();return top[0][0],'author affiliation',dict(top[:5])
    return None,None,{}
if __name__=='__main__':
    out={}
    for k,f in src2txt.items():
        try:t=open(f,errors='ignore').read()
        except: continue
        c,b,ev=country(t)
        if c: out[k]={'country':c,'basis':b,'ev':ev}
    json.dump(out,open(D+'donor/country.json','w'),indent=0)
    print(len(out),collections.Counter(v['basis'] for v in out.values()))
    print(collections.Counter(v['country'] for v in out.values()).most_common(30))
