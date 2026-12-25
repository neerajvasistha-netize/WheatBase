import json,re,pickle,collections,urllib.parse,sys,os
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter
F='/home/claude/wheatnhr-atlas/web/fast/'
OUT=sys.argv[1]
src=json.load(open(F+'sources.json')); tab=json.load(open(F+'core01.json'))['tab']
DIS=json.load(open('/tmp/DIS.json')); sec={d[0]:d[2] for d in DIS}
b=pickle.load(open('base.pkl','rb')); pairs=b['pairs']; trait_tot=b['trait_tot']; trait_words=b['trait_words']; trait_nowd=b['trait_nowd']
cr=json.load(open('cr_doi_all.json')); res=json.load(open('res_missing2.json'))
# ---------- publisher normalisation
PUBMAP={'Springer Science and Business Media LLC':'Springer Nature','Springer Nature':'Springer Nature','Elsevier BV':'Elsevier','Wiley':'Wiley',
 'Frontiers Media SA':'Frontiers','MDPI AG':'MDPI','Scientific Societies':'APS (American Phytopathological Society)','Public Library of Science (PLoS)':'PLOS',
 'Oxford University Press (OUP)':'Oxford University Press','Informa UK Limited':'Taylor & Francis','Cambridge University Press (CUP)':'Cambridge University Press'}
PREFIX={'10.1007':'Springer Nature','10.1186':'Springer Nature','10.1038':'Springer Nature','10.1023':'Springer Nature','10.1016':'Elsevier','10.1002':'Wiley','10.1111':'Wiley',
 '10.3389':'Frontiers','10.3390':'MDPI','10.1094':'APS (American Phytopathological Society)','10.1371':'PLOS','10.1093':'Oxford University Press','10.1139':'Canadian Science Publishing',
 '10.1071':'CSIRO Publishing','10.3724':'China Science Publishing & Media Ltd.','10.1017':'Cambridge University Press','10.1080':'Taylor & Francis'}
# journal-name inference for references without any DOI
JOURN=[(r'Theoretical (?:and|&) Applied Genetics|Theor\.? Appl\.? Genet|Molecular Breeding|Euphytica|Planta\b|Cereal Research Communications|Genetic Resources and Crop Evolution|Heredity\b|Journal of Genetics|Scientific Reports|BMC |Nature\b|Molecular Genetics and Genomics|Molecular and General Genetics|Plant Molecular Biology|Plant Cell Reports|Functional (?:&|and) Integrative|Chinese Science Bulletin|Euphytica|Journal of Applied Genetics|Genes (?:&|and) Genomics|Czech|Plant Molecular Biology Reporter|Chromosoma|Cell Research','Springer Nature'),
 (r'Plant Science\b|Field Crops Research|Journal of Cereal Science|Agricultural Sciences in China|Journal of Integrative Agriculture|Crop Journal|Gene\b|Genomics\b|Biotechnology Advances|European Journal of Plant Pathology|Physiological and Molecular Plant Pathology|Journal of Plant Physiology|Plant Physiology and Biochemistry|Food Chemistry|Journal of Genetics and Genomics|Molecular Plant\b|Plant Communications|Current Biology|Cell\b','Elsevier'),
 (r'Crop Science|Plant Breeding\b|Plant Pathology\b|Plant Biotechnology Journal|The Plant Journal|Plant Journal|Annals of Applied Biology|Cereal Chemistry|The Plant Genome|Plant Genome|Journal of Phytopathology|Agronomy Journal|Journal of Agronomy and Crop Science|Plant, Cell (?:&|and) Environment|New Phytologist|Molecular Ecology|Journal of Integrative Plant Biology|Journal of Plant Registrations|Cereal Foods','Wiley'),
 (r'Phytopathology|Plant Disease|Molecular Plant-Microbe Interactions|Molecular Plant Microbe','APS (American Phytopathological Society)'),
 (r'Frontiers in','Frontiers'),(r'International Journal of Molecular Sciences|\bPlants\b|\bGenes\b|\bAgronomy\b|\bAgriculture\b|Biology \(Basel\)|Cells\b|Life\b','MDPI'),
 (r'PLoS|PLOS','PLOS'),(r'Genetics\b|Journal of Experimental Botany|Plant Physiology|The Plant Cell|Plant Cell\b|Plant and Cell Physiology|G3\b|Annals of Botany|Genome Biology and Evolution|Bioinformatics|Nucleic Acids|Briefings','Oxford University Press'),
 (r'Genome\b|Canadian Journal of Plant|Canadian Journal of Botany|Genome \(|Botany\b','Canadian Science Publishing'),(r'Australian Journal of Agricultural|Crop and Pasture|Functional Plant Biology|Australian Journal of Experimental','CSIRO Publishing'),
 (r'Acta Agronomica Sinica|Hereditas|Scientia Agricultura Sinica|Acta Botanica|Journal of Triticeae|Chinese Journal','China Science Publishing & Media Ltd.'),(r'Science\b','AAAS')]
def infer_pub(c):
    for pat,p in JOURN:
        if re.search(pat,c): return p
    return None
def norm_pub(raw): return PUBMAP.get(raw,raw)
IMPRINT={'10.1007':'Springer (link.springer.com)','10.1023':'Springer (link.springer.com)','10.1186':'BMC (biomedcentral.com)','10.1038':'Nature Portfolio (nature.com)'}
# ---------- per-source resolution
def atlas_doi(k):
    u=src[k].get('url') or ''
    m=re.match(r'https?://(?:dx\.)?doi\.org/(.+)$',u)
    return urllib.parse.unquote(m.group(1)).strip().rstrip('.,;)') if m else None
info={}
for k in tab['source']:
    s=src[k]; c=s['citation']; d=atlas_doi(k); u=s.get('url') or ''
    I={'key':k,'citation':c,'short':s.get('short',''),'doi':None,'link':None,'basis':None,'pub':None,'pubraw':None,'pubbasis':None,'journal':None,'year':None,'imprint':None}
    r=res.get(k)
    if d:
        if d.lower() in cr: I['doi']=d; I['basis']='DOI link as stored in the atlas (checked in Crossref)'
        elif r and r.get('doi'): I['doi']=r['doi']; I['basis']=r['how']+' (atlas DOI was incomplete or unregistered)'
        else: I['doi']=d; I['basis']='DOI link as stored in the atlas, NOT found in Crossref: please check'
    elif r and r.get('doi'): I['doi']=r['doi']; I['basis']=r['how']
    if I['doi']:
        I['link']='https://doi.org/'+urllib.parse.quote(I['doi'],safe='/()-._;:')
        m=cr.get(I['doi'].lower())
        if m:
            I['pubraw']=m.get('publisher'); I['pub']=norm_pub(m.get('publisher',''))
            I['journal']=(m.get('container-title') or [''])[0]; I['pubbasis']='Crossref'
            try: I['year']=m['issued']['date-parts'][0][0]
            except Exception: pass
        else:
            pre=I['doi'].split('/')[0]
            if pre in PREFIX: I['pub']=PREFIX[pre]; I['pubbasis']='DOI prefix'
        I['imprint']=IMPRINT.get(I['doi'].split('/')[0])
    elif r and r['how'].startswith('no publication'):
        I['basis']='Personal communication or unpublished: no paper to link'; I['pub']='Personal communication / unpublished'; I['pubbasis']='citation text'
    else:
        if u and not u.startswith('https://doi.org'):
            I['link']=u; I['basis']='Link stored in the atlas (not a DOI)'
        else:
            q=re.sub(r'\(from file name.*?\)','',c); q=re.sub(r'https?://\S+','',q)[:250] or (d or k)
            I['link']='https://scholar.google.com/scholar?q='+urllib.parse.quote(q)
            I['basis']='SEARCH LINK ONLY (Google Scholar): DOI not found'+(' (DOI in atlas is incomplete: '+d+')' if d else '')
    if not I['pub']:
        p=infer_pub(c)
        if p: I['pub']=p; I['pubbasis']='journal name in citation (inferred)'
        else: I['pub']='Publisher not identified'; I['pubbasis']=''
    if I['year'] is None:
        m=re.search(r'\((\d{4})[a-z]?\)',c) or re.search(r'\b(19[5-9]\d|20[0-3]\d)\b',c)
        if m: I['year']=int(m.group(1))
    if I['imprint'] is None and I['pub']=='Springer Nature' and I['pubbasis']!='Crossref': I['imprint']='Springer (link.springer.com)'
    info[k]=I
# paper key (dedupe same DOI under different source keys)
def pkey(k):
    I=info[k]; return ('doi:'+I['doi'].lower()) if I['doi'] else 'src:'+k
# ---------- trait x paper rows
rows={}   # (trait,pkey) -> dict
for (t,k),p in pairs.items():
    key=(t,pkey(k)); r=rows.setdefault(key,{'trait':t,'k':k,'n':0,'words':collections.Counter(),'nowd':0,'srcs':set()})
    r['n']+=p['n']; r['words'].update(p['words']); r['nowd']+=p['nowording']; r['srcs'].add(k)
# ---------- generalisation flags
UMB={'Other agronomic traits','Grain quality','Leaf spot complex','Multiple rusts','Multi-trait principal component','Vegetation indices','Root system architecture','Nutrient use efficiency',
 'Drought stress','Heat stress','Cold and frost stress','Salinity stress','Waterlogging stress','Plant architecture','Leaf morphology','Awn traits','Spike morphology','Stomatal traits','Chlorophyll fluorescence','Dough rheology','Plant-microbe interaction (PGPR)'}
def flag(t):
    why=[];lvl='No'
    if 'not stated' in t: why.append('trait or unit not stated in the class name'); lvl='Yes'
    if t in UMB: why.append('umbrella class that groups several different traits'); lvl='Yes'
    if re.search(r' and | or | / ',t): why.append('class name joins two or more traits'); lvl='Yes' if lvl=='Yes' else 'Check'
    nw=len(trait_words.get(t,{})); n=trait_tot.get(t,0)
    nwd=n-trait_nowd.get(t,0)
    if nw>=20 and nwd>0 and nw/nwd>=0.05: why.append('records carry %d different trait wordings (%d per 100 records with a wording)'%(nw,round(100*nw/nwd))); lvl='Yes' if lvl=='Yes' else 'Check'
    return lvl,'; '.join(why)
FL={d[0]:flag(d[0]) for d in DIS}
# ---------- publisher groups for sheets
paper_pub={}
for (t,pk),r in rows.items(): paper_pub[pk]=info[r['k']]['pub']
pcount=collections.Counter(paper_pub.values())
BIG=[p for p,n in pcount.most_common() if n>=60 and p not in ('Publisher not identified','Personal communication / unpublished')]
print('papers',len(paper_pub),'big publishers',BIG)
print(pcount.most_common(14))
# ---------- workbook
wb=Workbook()
AR='Arial'
hf=Font(name=AR,bold=True,color='FFFFFF',size=10); hfill=PatternFill('solid',fgColor='2F5D50')
bf=Font(name=AR,size=10); lf=Font(name=AR,size=10,color='0563C1',underline='single')
yel=PatternFill('solid',fgColor='FFF2CC'); org=PatternFill('solid',fgColor='FCE4D6'); red=PatternFill('solid',fgColor='F8CBAD')
def write(ws,headers,data,widths,link_col=None,flag_col=None):
    ws.append(headers)
    for c in ws[1]: c.font=hf; c.fill=hfill; c.alignment=Alignment(vertical='center',wrap_text=True)
    ws.row_dimensions[1].height=32
    for row in data:
        ws.append(row)
    for r in ws.iter_rows(min_row=2):
        for c in r: c.font=bf
    if link_col is not None:
        for r in range(2,ws.max_row+1):
            c=ws.cell(r,link_col)
            if c.value and str(c.value).startswith('http'):
                url=c.value; c.hyperlink=url
                c.value=url.replace('https://doi.org/','doi: ') if 'doi.org' in url else ('search: Google Scholar' if 'scholar.google' in url else url[:60])
                c.font=lf
    if flag_col is not None:
        for r in range(2,ws.max_row+1):
            v=ws.cell(r,flag_col).value
            if v=='Yes': ws.cell(r,flag_col).fill=org
            elif v=='Check': ws.cell(r,flag_col).fill=yel
    for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w
    ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
# Trait x paper table
def tp_row(r):
    I=info[r['k']]; t=r['trait']; lvl,why=FL.get(t,('No',''))
    words='; '.join('%s (%d)'%(w,n) for w,n in r['words'].most_common(6))
    if r['nowd']: words=(words+'; ' if words else '')+'[no wording stored for %d record(s)]'%r['nowd']
    return [sec.get(t,''),t,lvl,I['pub'],I['imprint'] or '',I['short'] or '',I['citation'],I['year'],I['journal'] or '',I['doi'] or '',I['link'] or '',I['basis'],r['n'],words,'; '.join(sorted(r['srcs']))]
TPH=['Section','Trait class (drop-down)','Generalised?','Publisher','Imprint / platform','Short reference','Full citation (as stored in the atlas)','Year','Journal (Crossref)','DOI','Link','How the link was obtained','Records of this trait from this paper','Trait wording(s) stored in those records','Atlas source ID(s)']
TPW=[14,34,12,26,22,22,70,7,30,28,26,40,12,50,24]
alltp=sorted(rows.values(),key=lambda r:(sec.get(r['trait'],''),r['trait'],info[r['k']]['pub'],info[r['k']]['year'] or 0))
# trait summary
pubs_cols=['Springer Nature','Elsevier','Wiley','Frontiers','MDPI','APS (American Phytopathological Society)','PLOS','Oxford University Press']
summ=[]
byt=collections.defaultdict(list)
for r in rows.values(): byt[r['trait']].append(r)
for d in DIS:
    t=d[0]; rs=byt.get(t,[]); lvl,why=FL[t]
    pc=collections.Counter(info[r['k']]['pub'] for r in rs)
    other=sum(v for p,v in pc.items() if p not in pubs_cols and p not in ('Publisher not identified','Personal communication / unpublished'))
    nolink=sum(1 for r in rs if (info[r['k']]['link'] or '').startswith('https://scholar'))
    summ.append([d[2],t,lvl,why,trait_tot.get(t,0),len(rs),len(trait_words.get(t,{})),trait_nowd.get(t,0)]+[pc.get(p,0) for p in pubs_cols]+[other,pc.get('Publisher not identified',0)+pc.get('Personal communication / unpublished',0),nolink])
SH=['Section','Trait class (drop-down)','Generalised?','Why flagged','Records','Papers','Different trait wordings stored','Records with no wording stored']+['Papers: '+p.split(' (')[0] for p in pubs_cols]+['Papers: other publishers','Papers: publisher not identified','Papers with search link only']
SW=[14,38,12,52,9,8,12,12]+[10]*8+[11,12,12]
ws=wb.active; ws.title='Trait summary'
write(ws,SH,sorted(summ,key=lambda r:(r[0],r[1])),SW,flag_col=3)
ws2=wb.create_sheet('Trait x Paper'); write(ws2,TPH,[tp_row(r) for r in alltp],TPW,link_col=11,flag_col=3)
# papers by publisher (distinct papers)
pap={}
for r in rows.values():
    pk=pkey(r['k']); P=pap.setdefault(pk,{'k':r['k'],'traits':{},'n':0})
    P['traits'][r['trait']]=P['traits'].get(r['trait'],0)+r['n']; P['n']+=r['n']
prow=[]
for pk,P in pap.items():
    I=info[P['k']]
    tl='; '.join(('*' if FL[t][0]=='Yes' else '')+t for t in sorted(P['traits']))
    gen=sum(v for t,v in P['traits'].items() if FL[t][0]=='Yes')
    prow.append([I['pub'],I['imprint'] or '',I['short'] or '',I['citation'],I['year'],I['journal'] or '',I['doi'] or '',I['link'] or '',I['basis'],len(P['traits']),P['n'],gen,tl])
prow.sort(key=lambda r:(r[0],r[5],r[4] or 0))
PH=['Publisher','Imprint / platform','Short reference','Full citation (as stored in the atlas)','Year','Journal (Crossref)','DOI','Link','How the link was obtained','Trait classes covered','Records','Records in generalised classes','Trait classes (* = generalised class)']
PW=[26,22,22,70,7,30,28,26,40,10,9,12,80]
ws3=wb.create_sheet('Papers by publisher'); write(ws3,PH,prow,PW,link_col=8)
# per-publisher sheets
def sheetname(p):
    s=re.sub(r'[\[\]\*\?/\\:]','',p.split(' (')[0])[:28]; return s
used=set(['Trait summary','Trait x Paper','Papers by publisher','Read me'])
for p in BIG:
    rs=[r for r in alltp if info[r['k']]['pub']==p]
    nm=sheetname(p); 
    while nm in used: nm+='_'
    used.add(nm)
    w=wb.create_sheet(nm); write(w,TPH,[tp_row(r) for r in rs],TPW,link_col=11,flag_col=3)
rest=[r for r in alltp if info[r['k']]['pub'] not in BIG]
w=wb.create_sheet('Other publishers'); write(w,TPH,[tp_row(r) for r in rest],TPW,link_col=11,flag_col=3)
# read me
rm=wb.create_sheet('Read me',0)
tot_rec=sum(trait_tot.values()); npap=len(pap)
nl=collections.Counter()
for pk,P in pap.items():
    I=info[P['k']]; l=I['link'] or ''
    nl['DOI link' if 'doi.org' in l else ('search link only' if 'scholar.google' in l else ('other link' if l else 'no link (personal communication)'))]+=1
gen_yes=sum(1 for d in DIS if FL[d[0]][0]=='Yes'); gen_chk=sum(1 for d in DIS if FL[d[0]][0]=='Check')
lines=[('WheatBase: references for every trait class of the drop-down menu, publisher-wise',True),
('Built from the atlas data as it stands (160,054 records; trait classes and sources of the web/fast bundles, built 2026-12-14).',False),
('',False),('Sheets',True),
('Trait summary: one row per trait class of the drop-down (%d classes), with records, papers, papers per publisher, and the generalised flag.'%len(DIS),False),
('Trait x Paper: one row per trait class and paper, sorted by section and trait; publisher, citation, DOI and a clickable link in each row.',False),
('Papers by publisher: one row per distinct paper (%d papers), sorted by publisher and journal, with every trait class the paper supports (* = generalised class).'%npap,False),
('One sheet per large publisher (%s) and "Other publishers": the Trait x Paper rows of that publisher only, for downloading publisher by publisher.'%', '.join(sheetname(p) for p in BIG),False),
('',False),('Generalised flag (Trait summary and Trait x Paper)',True),
('Yes (%d classes): the class name says the trait is not stated, or the class is an umbrella that groups several different traits, or its name joins traits.'%gen_yes,False),
('Check (%d classes): the name joins two traits with "and", "or" or "/", or the records carry 20 or more different trait wordings; look at the papers before deciding.'%gen_chk,False),
('The rules are mechanical and are listed in the "Why flagged" column; they are a starting point, not a verdict on the science.',False),
('',False),('Links',True),
('Every row has a link. Papers: %d with a DOI link, %d with a Google Scholar search link only (DOI not found), %d personal communications with no paper.'%(nl['DOI link'],nl['search link only'],nl['no link (personal communication)']),False),
('"How the link was obtained" says whether the DOI is the one stored in the atlas, was written in the citation, or was found by matching title, year and first author in Crossref or OpenAlex.',False),
('Publisher: the Crossref publisher of the DOI (Springer Nature covers Springer, BMC and Nature Portfolio journals; Wiley covers Crop Science, The Plant Genome and other society journals it now hosts; APS = Phytopathology, Plant Disease, MPMI).',False),
('For papers without a DOI the publisher is inferred from the journal name in the citation, and the sheet says so in the Publisher basis. Publisher not identified = no DOI and no recognised journal.',False),
('',False),('Tools and versions',True),
('Python 3.13, openpyxl; Crossref REST API (works filter and single-work lookups); OpenAlex API (title search, accepted only when title, year and first author match).',False)]
for i,(t,bold) in enumerate(lines,1):
    c=rm.cell(i,1,t); c.font=Font(name=AR,size=12 if i==1 else 10,bold=bold); 
rm.column_dimensions['A'].width=170
wb.save(OUT)
print('saved',OUT,'rows trait x paper',len(alltp),'papers',npap,dict(nl),'generalised yes/check',gen_yes,gen_chk,'total records',tot_rec)
json.dump({'nl':nl,'gen_yes':gen_yes,'gen_chk':gen_chk,'npap':npap,'rows':len(alltp),'big':BIG},open('stats.json','w'))
