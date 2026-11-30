import json,re,collections,unicodedata
S='/tmp/claude-0/-home-claude/00583e43-a309-532b-9f1b-7957bcf4ea95/scratchpad/'
d=json.load(open('attr4.json'));B=d['B'];AS=d['assign']
PA={int(k):v for k,v in json.load(open('pieces_assign.json')).items()}
for _n,_b in enumerate(B):
    if AS[_n] is None:
        _v=[PA[i] for i in _b['rows'] if i in PA and PA[i]]
        if _v: AS[_n]=collections.Counter(_v).most_common(1)[0][0]
def an(s): return unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode()
def nz(s): return re.sub(r'[^a-z0-9]','',an(s).lower())
CHR=re.compile(r'(?<![0-9A-Za-z])([1-7][ABD])(S|L)?(?![A-Za-z0-9])')
role_rx=[('lod',r'\blod'),('pve',r'pve|\br2|r²|r\^2|variance|\br2r'),('phys',r'\(bp\)|\bbp\b|physical|refseq|iwgsc|\bcs v|\(mb|\bmb\b|position \(mb'),
 ('chr',r'^chr|chromosome|linkage group|^lg\b|\bchr\b|arm'),('name',r'qtl|locus|loci|^gene|gene\b(?! id)|designation|^name|\bmta\b'),
 ('marker',r'marker|flank|interval|closest|linked|\bsnp\b|peak|dart|kasp'),('trait',r'trait|disease|pathogen|isolate|race'),('cm',r'\bcm\b|centimorgan')]
BAD=re.compile(r'candidate|annotation|gene id|traescs|function|protein|description|allele|effect|source|donor|parent|population|environment|note|comment|reference|citation',re.I)
def roles(h):
    R={}
    for j,x in enumerate(h):
        x=(x or '').lower()
        if not x: continue
        for k,rx in role_rx:
            if re.search(rx,x):
                if k=='lod' and re.search(r'interval|support|threshold|drop',x): continue
                if k in ('name','marker') and BAD.search(x) and not re.search(r'qtl|marker|snp|flank',x): continue
                if k=='chr' and re.search(r'interval|position',x) and not re.search(r'^chr',x): continue
                R.setdefault(k,j);break
    return R
DIS=[('Fusarium head blight',r'fhb|\bdon\b|fdk|scab|fusarium head|deoxyniv|\bfhi\b|\bfhs\b|qfhb|qfhs|qfhi|qfdk|qdon'),('Stripe rust',r'stripe|yellow rust|\byr\b|qyr|\byr\d'),
 ('Leaf rust',r'leaf rust|\blr\b|qlr|\blr\d|brown rust'),('Stem rust',r'stem rust|\bsr\b|qsr|\bsr\d|ug99'),('Powdery mildew',r'powdery|mildew|\bpm\b|qpm|\bpm\d'),
 ('Septoria tritici blotch',r'\bstb|septoria tritici|zymoseptoria|qstb'),('Septoria nodorum blotch',r'\bsnb|nodorum|parastagonospora|qsnb|\bsnn|qsng|qsnl'),
 ('Tan spot',r'tan spot|pyrenophora|\btsn|qts'),('Spot blotch',r'spot blotch|bipolaris|qsb'),('Wheat blast',r'blast|rmg|pyricularia|magnaporthe'),('Crown rot',r'crown rot|qcr'),
 ('Bacterial leaf streak',r'bacterial leaf streak|\bbls\b|xanthomonas'),('Eyespot',r'(?<!sharp )eyespot|\bpch'),('Sharp eyespot',r'sharp eyespot|qses'),('Black point',r'black point|qbp')]
AGRO=re.compile(r'\b(hd|ph|tkw|tgw|yield|heading|height|flowering|maturity|grain number|kernel|spike length|anthesis|lodging|protein content|days to)\b',re.I)
GENE=re.compile(r'^(Lr|Yr|Sr|Pm|Stb|Snn|Tsn|Fhb|Rmg|Cre|Rkn|Bdv|Wsm|Ym|Sb|Tsc|Ses)\d+[a-zA-Z]*$')
TOK=re.compile(r"\b(?:X?(?:gwm|wmc|barc|cfd|cfa|gdm|wms|psp|psr|glk|cdo|bcd|mwg|gpw|cnl|swes|ksum|cau|hbg|xwmc|bwm|ccsu)[\-_]?\d+[a-z]?(?:\.\d)?)|\bIW[AB]\d{3,6}\b|\bAX[\-_]?\d{6,}|\bwPt[\-_]?\d+|\b(?:BS\d{8}_\d+|BobWhite_c\w+|Excalibur_c\w+|Kukri_c\w+|RAC875_c\w+|Tdurum_contig\w+|wsnp_\w+|Ku_c\w+|tplb\w+|CAP\d+_c\w+|Ra_c\w+|GENE-\d+_\d+|IAAV\d+|D_\w+|TA\d{3,6}-\d+)|\bS\d[ABD]_\d{5,}|\b(?:snp|kasp)[_\-]?\w*\d\w*|\b\d{6,8}(?:\|F\|0)?\b",re.I)
def mtoks(c): return [m.strip('.,;') for m in TOK.findall(c or '')]
def nums(c):
    c=re.sub(r'\([^)]*\)','',str(c).replace('−','-').replace(',',''))
    return [float(x) for x in re.findall(r'(?<![\d.A-Za-z])\d+(?:\.\d+)?(?![\d.A-Za-z%])',c)]
def ln(x):
    x=list(x)
    while x and not x[-1]: x.pop()
    return len(x)
loci=collections.defaultdict(dict);why=collections.Counter()
for i,b in enumerate(B):
    k=AS[i]
    if k is None: continue
    h=b['eh'];data=b['data']
    if ln(h)<=1:
        if data and ln(data[0])>=3 and not re.search(r'\d+\.\d+',' '.join(x for x in data[0] if x)) and re.search(r'qtl|chr|marker|locus|snp|lod',' '.join(x for x in data[0] if x),re.I): h=data[0];data=data[1:]
        else: h=[]
    R=roles(h) if h else {}
    headless=not h
    for r in data:
        _t=' '.join(x for x in r if x)
        if sum(1 for x in r if x)>=3 and len(re.findall(r'\d+\.\d+',_t))<=1 and re.search(r'\b(QTL|LOD|Marker|Chrom|Chr\.?|Locus|Trait|Gene|Position|SNP)\b',_t,re.I) and not any(x and (re.match(r'Q[A-Za-z]{1,8}[.\-_]\S*\d',x) or CHR.fullmatch(x.strip())) for x in r):
            h=r;R=roles(h);headless=False;continue
        if not headless and 'chr' not in R and 'name' not in R: continue
        if headless:
            cells=[x for x in r if x]
            if len(cells)<3: continue
            ci=next((j for j,x in enumerate(r) if x and re.fullmatch(r'(?:chr\.?\s*)?[1-7][ABD][SL]?(?:[.\-]\d)?',x.strip(),re.I)),None)
            ni=next((j for j,x in enumerate(r) if x and (re.match(r'Q[A-Za-z]{1,8}[.\-_]',x) or GENE.match(x.strip()))),None)
            if ci is None: why['headless no chr']+=1;continue
            R={'chr':ci};
            if ni is not None: R['name']=ni
            hh=['']*len(r)
            R['_all']=1
        
        if ln(r)<3: continue
        if not headless and ln(r)>ln(h) and ln(r)!=ln(h): why['misaligned']+=1;continue
        cell=lambda key: (r[R[key]] if key in R and R[key]<len(r) else None)
        rowt=' | '.join(x for x in r if x)
        nm=(cell('name') or '').strip(); chs=cell('chr') or ''
        m=CHR.search(chs) or CHR.search(nm) or (CHR.search(rowt) if 'chr' not in R else None)
        if not m: why['no chromosome']+=1;continue
        ch,arm=m.group(1),m.group(2)
        tr=(cell('trait') or '')
        codes={x.strip().upper() for x in r if x and len(x.strip())<=12 for x in re.split(r'[\s_/]+',x.strip())}
        if codes&{'DA','DTA','HT','PH','HD','DTH','GY','TKW','TGW','FT','MAT','PHT','DH','SL','SN','KPS','GPC','TW'} and not codes&{'FHB','DON','FDK','INC','SEV','YR','LR','SR','PM','STB','SNB','IT','DS','AUDPC','IND','VSK','TS','SB','CR','FCR'}: why['agronomic']+=1;continue
        if tr and AGRO.search(tr) and not re.search(r'fhb|rust|blotch|mildew|severity|incidence|disease',tr,re.I): why['agronomic']+=1;continue
        mk=[];[mk.extend(mtoks(r[R[x]])) for x in ('marker',) if x in R and R[x]<len(r)]
        if headless: mk=[t for j,x in enumerate(r) if x and j!=R.get('name') for t in mtoks(x) if not re.fullmatch(r'\d+',t)]
        if not mk: mk=mtoks(nm)
        nmn=re.split(r'\s*[(/;,]\s*',nm)[0].strip() if nm else ''
        if not nmn or len(nmn)<3 or re.fullmatch(r'[\d.\-– ]+',nmn) or CHR.fullmatch(nmn):
            nmn=mk[0] if mk else ''
        if not nmn: why['no name']+=1;continue
        if re.search(r'^(total|mean|average|all|qtl|locus|none|—|-|genotype|marker|markers|trait|environment|population|gene|chromosome|chr|snp|interval|year|parent|cross|line|cultivar|significant|ns|n\.s\.)$',nmn,re.I): continue
        lod=[v for v in (nums(cell('lod')) if cell('lod') and re.fullmatch(r'[\d.\s–\-,;/~]+',str(cell('lod')).replace('−','-')) else []) if 0.5<=v<=200]
        if not lod: lod=[float(x) for x in re.findall(r'\bLOD\s*[=:]?\s*(\d+(?:\.\d+)?)',' | '.join(x for j,x in enumerate(r) if x and j!=R.get('name')))if 0.5<=float(x)<=200]
        pv=[v for v in nums(cell('pve') or '') if 0<v<=100]
        ph=None;pc=cell('phys')
        if pc:
            pcc=pc.replace('−','-')
            big=[float(x.replace(',','')) for x in re.findall(r'(?<![\w.])\d{1,3}(?:,\d{3}){2,}(?![\d,])|(?<![\w.,])\d{6,10}(?![\w.,])',pcc)]
            pn=big if big else [float(x) for x in re.findall(r'(?<![\w.])\d{1,3}(?:\.\d+)?(?![\w.%])',re.sub(r'\b[A-Za-z]\w*\d\w*','',pcc))]
            hdr=(h[R['phys']] or '') if h else ''
            if pn:
                unit='bp' if (re.search(r'(?<![mM])bp',hdr) or max(pn)>5000) else 'Mb'
                asm='v2' if re.search(r'v2|v 2',hdr+pc,re.I) else ('v1' if re.search(r'v1|v 1|refseq|iwgsc|cs v1',hdr+pc,re.I) else ('svevo' if re.search(r'svevo|durum',hdr,re.I) else '?'))
                vals=[v/1e6 if unit=='bp' else v for v in pn]
                ph=(min(vals),max(vals),asm,hdr)
        key=(nz(nmn),ch)
        L=loci[k].setdefault(key,{'name':nmn,'chr':ch,'arms':set(),'markers':[],'lod':[],'pve':[],'phys':[],'traits':set(),'rows':[],'blk':set()})
        if arm: L['arms'].add(arm)
        for x in mk:
            if x not in L['markers']: L['markers'].append(x)
        L['lod']+=lod;L['pve']+=pv
        if ph: L['phys'].append(ph)
        if tr: L['traits'].add(tr[:60])
        L['rows'].append(rowt[:200]);L['blk'].add(i)
        why['row used']+=1
out={k:[dict(v,arms=sorted(v['arms']),traits=sorted(v['traits']),blk=sorted(v['blk'])) for v in L.values()] for k,L in loci.items()}
print(why);print('papers',len(out),'loci',sum(len(v) for v in out.values()))
json.dump(out,open('loci4.json','w'))
