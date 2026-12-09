import json,re,collections,gzip
MP=json.load(gzip.open('/home/claude/wheatnhr-atlas/data/markerpos_all.json.gz'))
mkk=lambda q:re.sub(r'[^a-z0-9]','',str(q).lower())
def mpos(ms,ch):
    out=[]
    for m in ms:
        m=(m or '').strip()
        if len(m)<3: continue
        for k in (mkk(m),mkk(re.sub(r'-[1-7][ABD]$','',m)),mkk(re.sub(r'^X','',m))):
            e=MP.get(k)
            if e:
                h=[x for x in e if x[0]==ch]
                if h: h=sorted(h,key=lambda x:0 if x[2]=='RefSeq v1.0' else 1)[0]; out.append((h[1],h[2],m)); break
    return out

A=json.load(open('all.json'));S,L,C=A['S'],A['L'],A['C']
CR=json.load(open('crossref.json'))
FIX=json.load(open('titlefix.json'))
import openpyxl,warnings;warnings.filterwarnings('ignore')
INV={}
for r in list(openpyxl.load_workbook('/mnt/user-data/uploads/Downloads/WheatBase_Extracted_Data/WheatBase_Master_Tracking_Checkpoint.xlsx',read_only=True)['PDF_Inventory'].iter_rows(values_only=True))[1:]:
    if r[2] and r[11]: INV[str(r[2])]=str(r[11])
P=json.load(open('/home/claude/work/page_src.json'))['src']
def doi(t):
    m=re.search(r'10\.\d{4,9}/[^\s"<>]+',t or ''); return m.group(0).rstrip('.,;)').lower() if m else None
atl={doi(v.get('url','')) or doi(v.get('citation','')) for v in P.values()}; atl.discard(None)
CAT={'01_Kernel_Number':'Yield and yield components','02_Grain_Weight_Size':'Spike and grain morphology','03_Grain_Yield':'Yield and yield components',
'04_Spike_Architecture':'Spike and grain morphology','05_Plant_Height_Architecture':'Plant height','06_Heading_Flowering_Maturity':'Phenology',
'07_Tillering_Biomass':'Tillering and plant architecture','08_Grain_Quality_Protein':'Grain quality','09_Starch_Nutrition_Bioactive':'Grain quality',
'10_Micronutrients_Biofortification':'Grain quality','11_PreHarvest_Sprouting_Dormancy':'Pre-harvest sprouting and dormancy','12_Nutrient_Use_Efficiency':'Nutrient use efficiency',
'13_Root_Architecture':'Root system architecture','14_Photosynthesis_Physiology':'Vegetation indices','15_Drought_Tolerance':'Drought stress','16_Heat_Tolerance':'Heat stress',
'17_Salt_Alkali_Tolerance':'Salinity stress','18_Cold_Frost_Waterlogging':'Cold and frost stress','20_Genomic_Tools_Diversity_Other':'Other agronomic traits'}
PRE=[('Plant height',r'ph|pht|plh|ht'),('Phenology',r'hd|hdt|dth|dtf|ft|fd|mat|dm|ed|flw|ear'),
('Spike and grain morphology',r'tkw|tgw|kw|gw|kl|gl|kwr|ka|kp|sl|sns|spl|sd|ssd|kns|gns|gnps|kps|gws|ld'),
('Yield and yield components',r'yld|gy|ym|y|bm|hi|bio'),('Grain quality',r'gpc|gp|gh|sv|sds|wgc|ppo|lyc|yp|gax|tac|gfe|gzn|zn|fe|pc|hard|sh|ws|fn'),
('Tillering and plant architecture',r'tn|ttn|ptn|et|fla|flc|flw|fll|flt|tl|la'),('Root system architecture',r'mrl|rl|trl|rdw|rsa|rn|ra'),
('Pre-harvest sprouting and dormancy',r'phs|gi|dor'),('Vegetation indices',r'ndvi|pri|nwi|chl|spad|fv|fm|fo|ctd|ri|sg'),('Nutrient use efficiency',r'nue|nup|nut|ae|pue|nhi')]
def trait(x):
    base=CAT.get(x['_cat'])
    if x['_cat'] in ('20_Genomic_Tools_Diversity_Other','14_Photosynthesis_Physiology') and x['Locus_Type']=='QTL':
        m=re.match(r'Q([A-Za-z]+)',x['Locus_Name'] or '')
        if m:
            p=m.group(1).lower()
            for t,rx in PRE:
                if re.fullmatch(rx,p): return t
    return base
def num(v):
    try: return float(str(v).replace(',',''))
    except: return None
pos=collections.defaultdict(lambda:{'v1':[],'v21':[]})
for c in C:
    ch=c.get('Indep_Chr'); st=c.get('Indep_Verification_Status','')
    p=num(c.get('Indep_Point')) or num(c.get('Indep_Start'))
    if st.startswith('Verified') and ch and p:
        a='v21' if 'v2.1' in (c.get('Indep_Assembly_Accession') or st) else 'v1'
        e=num(c.get('Indep_End')) or p
        pos[c['Locus_ID']][a].append((ch,p,e,c.get('Marker_or_Gene_ID')))
    if c.get('v21_Chr') and (num(c.get('v21_Point')) or num(c.get('v21_Start'))):
        p=num(c.get('v21_Point')) or num(c.get('v21_Start')); e=num(c.get('v21_End')) or p
        u=c.get('v21_Units') or 'bp'; f=1e6 if u.lower().startswith('mb') else 1
        pos[c['Locus_ID']]['v21'].append((c['v21_Chr'],p*f,e*f,c.get('Marker_or_Gene_ID')))
MANUAL={'WB_B37_1792':('Wang et al. (2012) Conditional QTL mapping of protein content in wheat with respect to grain yield and its components','Wang et al. (2012)')}
def short_cit(sid):
    if sid in MANUAL: return MANUAL[sid][0],MANUAL[sid][1],''
    s=S[sid]; d=doi(s.get('DOI_Link'))
    if not (d and CR.get(d,{}).get('title')) and sid in FIX: d=FIX[sid]
    cr=CR.get(d,{}) if d else {}
    if cr.get('ok') and cr.get('title'):
        names=cr.get('author_names') or []
        au=', '.join(names[:6])+(' et al.' if len(names)>6 else '')
        fam=(names[0].split()[-1] if names else 'Anon')
        vol=cr.get('volume') or ''; pg=cr.get('page') or ''
        cit=f"{au} ({cr.get('year')}) {cr['title']}. {cr.get('journal') or ''}{' '+vol if vol else ''}{':'+pg if pg else ''}".strip()
        sh=f"{fam} et al. ({cr.get('year')})" if len(names)>1 else f"{fam} ({cr.get('year')})"
        return cit,sh,'https://doi.org/'+d
    fn=s.get('PDF_Filename') or ''; m=re.match(r'\d+_([A-Za-z\-\']+)_((?:19|20)\d{2})_',fn)
    ti=INV.get(fn) or ''
    ref=s.get('Reference') or ''
    if m:
        au,yr=m.group(1),m.group(2)
        if not ti:
            t2=re.match(r'.+?\(\d{4}\)\.\s*(.+)',ref); ti=t2.group(1) if t2 else ''
        cit=f"{au} et al. ({yr}) {ti}".strip()+(f" {s.get('DOI_Link')}" if s.get('DOI_Link') else '')
        return cit,f"{au} et al. ({yr})",''
    m2=re.match(r'(.+?\(\d{4}\))',ref)
    return ref,(m2.group(1) if m2 else ref[:40]),''
SEEN=set();recs=[];srcs={};papers={};skip=collections.Counter();k=0
for x in L:
    sid=x['Study_ID']
    if sid not in S: skip['nostudy']+=1; continue
    d=doi(S[sid].get('DOI_Link'))
    if d and d in atl: skip['paper already in atlas']+=1; continue
    m=re.match(r'\s*(?:chr(?:omosome)?\s*)?([1-7][ABD])(?:[SL]|\b|[._ ]|$)',(x.get('Pub_Chr') or ''),re.I)
    if not m: skip['bad chr']+=1; continue
    ch=m.group(1).upper()
    pp=pos.get(x['Locus_ID']); ref=None; s=e=None; how=''
    for a in ('v1','v21'):
        if pp and pp[a]:
            pts=[q for q in pp[a] if q[0].upper()==ch]
            if pts: s=min(q[1] for q in pts); e=max(q[2] for q in pts); ref='RefSeq v1.0' if a=='v1' else 'RefSeq v2.1'; how=f"marker/gene position verified on {ref} ({', '.join(sorted({str(q[3]) for q in pts})[:4])})"; break
    if ref is None and x.get('Pub_Phys_Start') and x.get('Pub_Assembly'):
        f=1e6 if (x.get('Pub_Phys_Units') or '').lower().startswith('mb') else 1
        a=num(x['Pub_Phys_Start']); b=num(x.get('Pub_Phys_End')) or a
        if a and b and a<=b and b*f<=900e6 and (b-a)*f<=150e6:
            s,e=a*f,b*f; ref='RefSeq v2.1' if 'v2.1' in x['Pub_Assembly'] else 'RefSeq v1.0'; how=f"physical interval as published ({x.get('Pub_Phys_Text')})"
        else: skip['published interval reversed/too wide']+=1; continue
    if ref is None:
        ms=[x.get('Peak_Marker'),x.get('Marker_ID'),x.get('Left_Flanking_Marker'),x.get('Right_Flanking_Marker')]+([x['Locus_Name']] if x['Locus_Type']!='QTL' else [])
        P=mpos(ms,ch)
        if P:
            a0=P[0][1]; P=[p for p in P if p[1]==a0]
            s=min(p[0] for p in P)*1e6; e=max(p[0] for p in P)*1e6; ref=a0; how=f"marker position from the atlas marker table ({', '.join(sorted({p[2] for p in P})[:4])}, {a0}); placed in silico"
        else:
            skip['unplaced (kept, chromosome only)']+=1; ref='RefSeq v1.0'; how='no physical position in the extraction; chromosome only'
    tr=trait(x)
    if not tr: skip['no trait']+=1; continue
    key='DX_'+sid
    if key not in srcs:
        cit,sh,ok=short_cit(sid); srcs[key]={'citation':cit,'url':ok or S[sid].get('DOI_Link') or '','short':sh}
        papers['PA_'+key]={'id':'PA_'+key,'disease':tr,'type':'Mapping','authors':sh,'title':cit,'journal':'','link':srcs[key]['url'],'check':'S','in_atlas':True,'status':'Added to atlas','assignee':'','where':'','notes':f"owner's extraction (WheatBase_Extracted_Data, {x['_cat']}); citation {'checked against Crossref' if ok else 'as in the sheet'}"}
    k+=1
    cls={'QTL':'QTL','MTA/Marker':'MTA','Gene':'MTA'}[x['Locus_Type']]
    mk=x.get('Peak_Marker') or x.get('Marker_ID') or ''
    if x.get('Left_Flanking_Marker'): mk=(mk+' ' if mk else '')+f"({x['Left_Flanking_Marker']} - {x.get('Right_Flanking_Marker') or ''})"
    st=S[sid]; popn=(st.get('Mapping_Population_or_Panel') or '')[:90]
    note=f"{x['Locus_Type']}{' (predicted candidate gene)' if x['Locus_Type']=='Gene' else ''} reported by {srcs[key]['short']}; {how}."
    if x.get('Provenance_Page_Table'): note+=f" Source: {x['Provenance_Page_Table']}."
    r={'id':f'DX-{k:05d}','name':x['Locus_Name'],'cls':cls,'disease':tr,'chr':ch,'start':round(s/1e6,6) if s is not None else None,'end':round(e/1e6,6) if e is not None else None,'peak':None,'ref':ref,
       'marker':mk[:200],'pve':'','stat':'','source':key,'grade':'B' if how.startswith('marker/gene position verified') else ('D' if s is None else 'C'),
       'curation':"owner's extraction (Dec 2026)",
       'evidence':'','note':note,'asm':{}}
    if ref=='RefSeq v2.1' and s is not None: r['asm']['RefSeq v2.1']={'chr':ch,'flag':'as_reported','start':round(s/1e6,3),'end':round(e/1e6,3)}
    cm=re.findall(r'(?<![0-9A-Za-z])([1-7][ABD])(?![0-9])',r['name'])
    if cm and r['chr'] not in cm: skip['chromosome in name differs from the chromosome column (dropped)']+=1; k-=1; continue
    dk=((srcs[key]['url'] or key).lower(),r['name'],r['chr'],r['start'],r['end'],r['marker'],r['disease'])  # same reference only; identical loci from different references are kept
    if dk in SEEN: skip['duplicate row (same study, locus, position)']+=1; k-=1; continue
    SEEN.add(dk); recs.append(r)
print(len(recs),len(srcs),skip, collections.Counter(r['disease'] for r in recs).most_common(), collections.Counter(r['ref'] for r in recs))
json.dump({'recs':recs,'srcs':srcs,'papers':papers},open('dx.json','w'),ensure_ascii=False,separators=(',',':'))
print('crossref-checked sources',sum(1 for p in papers.values() if 'Crossref' in p['notes']),'of',len(papers))
