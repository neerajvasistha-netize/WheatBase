"""24 Dec 2026: replace the 15 single-word (junk) records of 13 papers by the loci read from the papers' own tables and supplements.

Input : proposed_rows.json  (the 553 rows of the sheet 'Proposed loci' in WheatBase_13_papers_replacement_loci_review.xlsx,
        which the owner reviewed; every value was read from the PDF or supplement, nothing is invented)
Output: web/seed_ex24.json     553 new records, the 15 junk ids in 'deleted', corrected source entries
        web/seed_ab01.json     one PA_EX_ paper entry per paper (13)
        web/index.html         12 new DIS trait classes, a 'Recombination' group in TRAIT_TREE, seed_ex24.json in the seed list
Run from a clean checkout:  python3 -I curation/replacements_dec24_2026/build.py [--dry]
Then rebuild the fast bundles (curation/fastload_dec2026/README.md).

Positions: only the two Steadham loci carry Mb intervals in the paper (placed on RefSeq v1.0 5D, see the note of each record). All other
loci are given in cM, or by chromosome only, and stay grade D ('awaiting in silico placement'); the cM value is kept in the note.
"""
import json,os,re,sys,glob,copy,colorsys,collections,hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,'..','..')); W=ROOT+'/web/'
DRY='--dry' in sys.argv
P=ROOT+'/curation/pangenome_anchors_dec2026'; sys.path.insert(0,P); cwd=os.getcwd(); os.chdir(P); import relift as R; os.chdir(cwd)
ROWS=json.load(open(HERE+'/proposed_rows.json',encoding='utf-8'))

JUNK={'EXB081790':'ure','EXB080513':'loci','EXB072925':'loci','EXB076878':'mosomes','EXB063714':'tromeric','EXB079979':'from','EXB079978':'ranged',
      'EXB074266':'genes','EXB074268':'tested','EXB084523':'proximately','EXB079961':'on','EXB080871':'from','EXB075281':'some','EXB083366':'linkage','EXB063713':'between'}

# workbook paper label -> (source key, short name, authors for the paper list, year, title, journal with volume and pages, DOI, paper type, main trait class)
PAPERS={
 'Qi 2001':('EX_QI_ET_AL_2001_10_1007_S001220100699','Qi et al. (2001)','Qi LL, Gill BS',2001,'High-density physical maps reveal that the dominant male-sterile gene Ms3 is located in a genomic region of low recombination in wheat and is not amenable to map-based cloning','Theoretical and Applied Genetics 103:998-1006','10.1007/s001220100699','Gene Mapping / Positional Cloning','Male sterility'),
 'Dakouri 2010':('EX_10_1007_S00122_010_1316_7','Dakouri et al. (2010)','Dakouri A, McCallum BD, Walichnowski AZ, Cloutier S',2010,'Fine-mapping of the leaf rust Lr34 locus in Triticum aestivum (L.) and characterization of large germplasm collections support the ABC transporter as essential for gene function','Theoretical and Applied Genetics 121:373-384','10.1007/s00122-010-1316-7','Gene Mapping / Positional Cloning','Leaf rust'),
 'Steadham 2021':('EX_10_1007_S00122_021_03851_W','Steadham et al. (2021)','Steadham J, Schulden T, Kalia B, Koo D-H, Gill BS, Bowden R et al.',2021,'An approach for high-resolution genetic mapping of distant wild relatives of bread wheat: example of fine mapping of Lr57 and Yr40 genes','Theoretical and Applied Genetics 134:2671-2686','10.1007/s00122-021-03851-w','Gene Mapping / Positional Cloning','Leaf rust'),
 'Che 2026':('EX_10_3390_PLANTS15162470','Che et al. (2026)','Che X, Li Z, Chen S, Liu L, Ning J, Feng J et al.',2026,'Characterization and Fine Mapping of ds, a Recessive Dense-Spike Mutant Associated with Shortened Spike Axis and Increased Spikelet Number in Wheat','Plants 15(16):2470','10.3390/plants15162470','Gene Mapping / Positional Cloning','Spike density'),
 'Yao 2009':('EX_10_1007_S10709_009_9351_5','Yao et al. (2009)','Yao J, Wang L, Liu L, Zhao C, Zheng Y',2009,'Association mapping of agronomic traits on chromosome 2A of wheat','Genetica 137:67-75','10.1007/s10709-009-9351-5','GWAS / Association Mapping','Spike length'),
 'Yuan 2012':('EX_10_1007_S10681_012_0694_0','Yuan et al. (2012)','Yuan Q, Deng Z, Peng T, Tian J',2012,'QTL-based analysis of heterosis for number of grains per spike in wheat using DH and immortalized F2 populations','Euphytica 188:387-395','10.1007/s10681-012-0694-0','QTL Mapping','Grain number per spike'),
 'Sardouie-Nasab 2013':('EX_10_1007_S11033_013_2561_Z','Sardouie-Nasab et al. (2013)','Sardouie-Nasab S, Mohammadi-Nejad G, Zebarjadi A',2013,'Haplotype analysis of QTLs attributed to salinity tolerance in wheat (Triticum aestivum)','Molecular Biology Reports 40:4661-4671','10.1007/s11033-013-2561-z','GWAS / Association Mapping','Salinity stress'),
 'Jordan 2018':('EX_10_1111_TPJ_14009','Jordan et al. (2018)','Jordan KW, Wang S, He F, Chao S, Lun Y, Paux E et al.',2018,'The genetic architecture of genome-wide recombination rate variation in allopolyploid wheat revealed by nested association mapping','The Plant Journal 95:1039-1054','10.1111/tpj.14009','QTL Mapping','Total crossover number'),
 'Cui 2012':('EX_10_1007_S10681_011_0550_7','Cui et al. (2012)','Cui F, Ding A, Li J, Zhao C, Wang L, Wang X et al.',2012,'QTL detection of seven spike-related traits and their genetic correlations in wheat using two related RIL populations','Euphytica 186:177-192','10.1007/s10681-011-0550-7','QTL Mapping','Sterile spikelet number'),
 'Neumann 2011':('EX_10_1007_S11032_010_9411_7','Neumann et al. (2011)','Neumann K, Kobiljski B, Denčić S, Varshney RK, Börner A',2011,'Genome-wide association mapping: a case study in bread wheat (Triticum aestivum L.)','Molecular Breeding 27:37-58','10.1007/s11032-010-9411-7','GWAS / Association Mapping','Days to flowering'),
}
# the three papers whose only atlas record was a junk fragment and that give no locus (remove only)
NOLOCI={
 'PA_EX_WANG2024':('EX_10_1186_S12870_024_05005_8','Wang X, Wang J, Xia X et al.',2024,'Effect of genotyping errors on linkage map construction based on repeated chip analysis of two recombinant inbred line populations in wheat (Triticum aestivum L.)','BMC Plant Biology 24:306','10.1186/s12870-024-05005-8','Other agronomic traits','Methods paper on genotyping errors in linkage maps; reports no QTL, marker-trait association or gene locus. The one text-mined record (EXB076878, named "mosomes") was a cut word and was removed on 24 Dec 2026.'),
 'PA_EX_SIMKOVA2011':('EX_10_1155_2011_302543','Šimková H, Šafář J, Kubaláková M, Suchánková P et al.',2011,'BAC libraries from wheat chromosome 7D: efficient tool for positional cloning of aphid resistance genes','BioMed Research International 2011:302543','10.1155/2011/302543','Wheat insect pests','BAC library paper; the aphid resistance genes DnCI2401 (7DS) and Gb3 (7DL) were mapped by earlier work, so the paper has no locus of its own. The one text-mined record (EXB080871, named "from") was a cut word and was removed on 24 Dec 2026.'),
 'PA_EX_CYPLIK2023':('EX_10_3390_AGRICULTURE13040850','Cyplik A, Czyczyło-Mysza IM, Jankowicz-Cieslak J, Bocianowski J',2023,'QTL x QTL x QTL interaction effects for total phenolic content of wheat mapping population of CSDH lines under drought stress by weighted multiple linear regression','Agriculture 13(4):850','10.3390/agriculture13040850','Other agronomic traits','Reports 67 significant three-marker (additive x additive x additive) interactions for total phenolic content under drought (Tables 2 and 3) and no single-locus QTL. The one text-mined record (EXB083366, named "linkage") was a cut word and was removed on 24 Dec 2026.'),
}
# new trait classes: name -> section (colour is generated)
NEWCLS={'Male sterility':'Hybridization','Fertile tiller number':'Agronomic','Flag leaf potassium (K+) concentration':'Macronutrient','Flag leaf sodium (Na+) concentration':'Abiotic',
        'Filled grain number per spike':'Grain','First internode length':'Agronomic','Basal sterile spikelet number':'Spike','Top sterile spikelet number':'Spike','Spike index':'Spike',
        'Total crossover number':'Recombination','Pericentromeric crossover number':'Recombination','Distal crossover number':'Recombination'}
# Mb intervals printed in the paper (Steadham 2021): RefSeq v1.0 5D; the paper gives them on the TA5602 5Mg map, aligned to Chinese Spring 5D
TYPEWORD={'QTL':'QTL','MTA':'Marker-trait association','DG':'Gene locus'}
CHE_V11=list(range(569900,570901,100))   # v1.1 numbers of the 11 interval genes (Table S1: TraesCS2B02G569900 ... TraesCS2B02G570900)

def load(fn):
    raw=open(W+fn,encoding='utf-8').read(); d=json.loads(raw)
    compact='": ' not in raw[:600]; kw={'ensure_ascii':False,**({'separators':(',',':')} if compact else {})}
    assert json.dumps(d,**kw)==raw,'round trip differs: '+fn
    return d,kw
def save(fn,d,kw):
    if not DRY: open(W+fn,'w',encoding='utf-8').write(json.dumps(d,**kw))
def num(x):
    if x is None or x=='': return ''
    if isinstance(x,str): return x
    return f"{x:g}"

# ---------------------------------------------------------------- the junk records: location and country are reused, they belong to the same paper
ORDER=json.loads(re.search(r'\["seed_cgsw\.json".*?\]',open(W+'index.html',encoding='utf-8').read(),re.S).group(0))
junk_rec={}; src_now={}; max_exb=0
for f in ['seed_base.json']+ORDER:
    if not os.path.exists(W+f) or f=='seed_ex24.json': continue   # re-runnable: this file is rebuilt
    d=json.load(open(W+f,encoding='utf-8'))
    for r in d['reports']:
        if r['id'] in JUNK: junk_rec[r['id']]=r
        if re.fullmatch(r'EXB\d{6}',r['id']): max_exb=max(max_exb,int(r['id'][3:]))
    src_now.update(d.get('sources') or {})
assert set(junk_rec)==set(JUNK),set(JUNK)-set(junk_rec)
for i,w in JUNK.items(): assert junk_rec[i]['name']==w,(i,junk_rec[i]['name'])
by_src={}
for r in junk_rec.values(): by_src.setdefault(r['source'],[]).append(r)
QI_LOCX={'n':1,'exact':True,'sites':[{'country':'United States','iso2':'US','trial':'not stated','conf':'affiliation','coord_note':"The paper does not name where the plants were grown. This is the place of the first author's affiliation, taken from the printed address (checked against OpenAlex).",'locality':'Manhattan','admin':'Kansas','inst':'Kansas State University'}],'aff':'United States','batch':'loc-2026-12-24a'}
def loc_for(paper):
    key=PAPERS[paper][0]
    if paper=='Qi 2001': return copy.deepcopy(QI_LOCX),'Not stated (affiliation: United States)'
    rs=by_src[key]; lx=rs[0].get('locx'); assert lx,paper
    assert all(json.dumps(x.get('locx'),sort_keys=True)==json.dumps(lx,sort_keys=True) for x in rs)
    return copy.deepcopy(lx),rs[0].get('country')

# ---------------------------------------------------------------- records
nxt=max_exb+1
REC=[]; cnt=collections.Counter()
SRC2PAPER={v[0]:k for k,v in PAPERS.items()}; SRC2PAPER['EX_0566_HIGH_DENSITY_PHYSICAL_MAPS_REVEAL_THAT_THE']='Qi 2001'
replaced=collections.defaultdict(list)
for i,r in junk_rec.items():
    if r['source'] in SRC2PAPER: replaced[SRC2PAPER[r['source']]].append(i)
for k in replaced: replaced[k].sort()
for row in ROWS:
    paper=row['Paper']; key,short,au,yr,title,jr,doi,ptype,main=PAPERS[paper]; lx,country=loc_for(paper)
    rid=f"EXB{nxt:06d}"; nxt+=1; cnt[paper]+=1
    trait=row['Trait as in paper']; chrom=row['Chr']; mk=row['Marker or interval'] or ''
    pos=row['Position as printed']; unit=row['Unit']
    note=f"{TYPEWORD[row['Type']]} reported by {short} for {trait}."
    if mk: note+=f" Marker or interval: {mk}."
    if pos not in (None,''): note+=f" Position as printed: {num(pos)}{(' '+unit) if unit and not isinstance(pos,str) else ''}."
    if row['Statistic']: note+=f" Statistic: {row['Statistic']}."
    if row['Effect']: note+=f" Effect: {row['Effect']}."
    if row['Environment']: note+=f" Environment: {row['Environment']}."
    if row['Population']: note+=f" Population: {row['Population']}."
    if row['Source in PDF']: note+=f" Source: {row['Source in PDF']}."
    if row['Notes']: note+=' '+row['Notes'].strip()
    jr_ids=replaced[paper]; note+=f" Replaces the text-mined record{'s' if len(jr_ids)>1 else ''} {', '.join(jr_ids)} (a cut word, not a locus), removed on 24 Dec 2026."
    r={"id":rid,"name":row['Name in atlas'],"cls":row['Type'],"disease":row['Proposed trait class'],"chr":chrom,"start":None,"end":None,"peak":None,"ref":"RefSeq v1.0",
       "marker":mk,"pve":num(row['PVE (%)']),"stat":row['Statistic'] or '',"source":key,"grade":"D",
       "curation":"loci read from the paper's tables or supplement, 24 Dec 2026 (replaces a text-mined single-word record)",
       "evidence":f"{trait}; {row['Source in PDF'] or ''}".strip('; '),"note":note,"trait":trait,"trait_kind":"named","country":country,
       "species":"Triticum aestivum (bread wheat)","locx":copy.deepcopy(lx),"asm":{}}
    if row['Effect']: r['effect']=row['Effect']
    if row['Start (Mb)'] is not None and row['End (Mb)'] is not None:
        s,e=float(row['Start (Mb)']),float(row['End (Mb)'])
        res=R.L.lift(chrom,s,e,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
        if 'start' in res: o.update({'start':res['start'],'end':res['end']})
        r.update({'start':s,'end':e,'grade':'C','asm':{'RefSeq v1.0':{'chr':chrom,'flag':'as_reported','start':s,'end':e},'RefSeq v2.1':o}})
        r['note']=r['note'].replace('Replaces the text-mined',("The Mb interval is printed in the paper for the translocation line TA5602 (5Mg segment), which the paper aligns to the Chinese Spring 5D reference (IWGSC gene IDs of RefSeq v1.0), so it is placed on RefSeq v1.0 5D. ")+'Replaces the text-mined')
        R.fix(r)
    elif paper=='Che 2026':
        # Table S1 of the supplement (supplied 24 Dec 2026) lists the 11 high-confidence genes of the 864.819 kb interval.
        # The paper worked on RefSeq v2.1; gene positions come from the atlas's v2.1 gene models (web/gb/genes_2B.json).
        gm={x[0]:x for x in json.load(open(W+'gb/genes_2B.json'))}
        sp=[(gm[n][1],gm[n][1]+gm[n][2]-1) for n in CHE_V11]
        gs,ge=min(a for a,b in sp),max(b for a,b in sp)
        s,e=int(gs/1000)/1000,-int(-ge//1000)/1000          # Mb, rounded outwards to 3 decimals
        res=R.L.lift('2B',s,e,R.rev,R.ref)
        r.update({'start':s,'end':e,'ref':'RefSeq v2.1','grade':'C','asm':{'RefSeq v2.1':{'chr':'2B','flag':'as_reported','start':s,'end':e}}})
        r['curation']="interval read from the paper and its Table S1 (gene list), 24 Dec 2026 (replaces a text-mined single-word record)"
        r['evidence']=r['evidence']+"; Table S1 (11 interval genes)"
        r['note']=r['note'].replace(' 11 high-confidence genes in RefSeq v2.1 (Table S1).','').replace(' Replaces the text-mined',
          (f" The paper delimits ds to 864.819 kb on RefSeq v2.1 and prints no coordinates for the flanking markers ID2B2796 and ID2B7615. "
           f"The position given is the span of the 11 high-confidence genes that Table S1 of the supplement lists in the interval, TraesCS2B03G1427000 to TraesCS2B03G1429200 "
           f"(RefSeq v2.1, 2B:{gs:,}-{ge:,} bp, {(ge-gs+1)/1000:.1f} kb), which is the part of the interval that is certain; the other {864.819-(ge-gs+1)/1000:.1f} kb lies on the two flanks. "
           f"Fig. 2B places the outer markers of the F3-mapped region, ID2B9891 and ID2B0108, at 769.290 and 773.270 Mb on RefSeq v2.1. "
           f"The paper retains GA1OX1-B1 (TraesCS2B03G1429000) and GA3OX3-B1 (TraesCS2B03G1429200) as candidates. Replaces the text-mined"),1)
        R.fix(r)
        print('Che 2026 ds: 2B',gs,ge,'->',s,e,'; v1.0',r['asm'].get('RefSeq v1.0'))
    else:
        r['note']+=' Awaiting a physical position.'
    REC.append(r)
assert len(REC)==553 and not any('\u2014' in json.dumps(r,ensure_ascii=False) for r in REC)
assert all(r['disease'] for r in REC)

# ---------------------------------------------------------------- sources (corrected citation, DOI link and print year; country kept)
SOURCES={}
for p,(key,short,au,yr,title,jr,doi,ptype,main) in PAPERS.items():
    old=src_now.get(key) or {}
    SOURCES[key]={**old,'citation':f"{au} ({yr}) {title}. {jr}".replace('. . ','. ').rstrip(),'url':'https://doi.org/'+doi,'short':short}
    if not old.get('country'): SOURCES[key]['country']=''
seed={'reports':REC,'sources':SOURCES,'deleted':list(JUNK)}
seed_out=json.dumps(seed,ensure_ascii=False)
if not DRY: open(W+'seed_ex24.json','w',encoding='utf-8').write(seed_out)
print('seed_ex24.json:',len(REC),'records,',len(SOURCES),'sources,',len(JUNK),'deleted;',round(len(seed_out)/1e6,2),'MB; by paper:',dict(cnt))

# ---------------------------------------------------------------- paper list (seed_ab01.json)
ab,kw=load('seed_ab01.json'); papers=ab['papers']
def pa(pid,key,au,yr,title,jr,doi,ptype,dis,status,inatlas,notes):
    papers[pid]={"id":pid,"disease":dis,"type":ptype,"authors":f"{au} ({yr})","title":title,"journal":jr,"link":'https://doi.org/'+doi,"check":"S","in_atlas":inatlas,"status":status,"assignee":"","where":"owner-supplied PDF","notes":notes}
for p,(key,short,au,yr,title,jr,doi,ptype,main) in PAPERS.items():
    n=cnt[p]; pid='PA_EX_'+re.sub(r'[^A-Z0-9]','',p.upper().replace(' ',''))
    sup={'Cui 2012':'; the supplement (Tables S1 and S2) was supplied','Neumann 2011':'; ESM Table 2 was supplied','Jordan 2018':'; the supplement (Tables S18, S21 and S22) was supplied','Che 2026':'; the supplement (Table S1, the 11 interval genes) was supplied'}.get(p,'')
    pa(pid,key,au,yr,title,jr,doi,ptype,main,'Added to atlas',True,f"{n} record{'s' if n!=1 else ''} ({key}); replaces {len(replaced[p])} text-mined single-word record{'s' if len(replaced[p])!=1 else ''}{sup}; citation checked against Crossref")
for pid,(key,au,yr,title,jr,doi,dis,notes) in NOLOCI.items():
    pa(pid,key,au,yr,title,jr,doi,('Linkage map (methods)' if 'WANG' in pid else ('Gene Mapping / Positional Cloning' if 'SIMKOVA' in pid else 'QTL Mapping')),dis,'No positions available',False,notes+'; citation checked against Crossref')
save('seed_ab01.json',ab,kw); print('papers added:',len(PAPERS)+len(NOLOCI))

# ---------------------------------------------------------------- index.html: DIS classes, trait group, seed list
html=open(W+'index.html',encoding='utf-8').read()
m=re.search(r'const DIS=(\[\[.*?\]\]);',html,re.S); dis=json.loads(m.group(1))
assert json.dumps(dis,ensure_ascii=False,separators=(',',':'))==m.group(1),'DIS round trip'
names={d[0] for d in dis}; used={d[1].lower() for d in dis}; added=0
def colour(i):   # hues spread by the golden angle so that the 12 new classes look different from each other
    for k in range(400):
        c='#%02x%02x%02x'%tuple(int(255*v) for v in colorsys.hls_to_rgb((0.07+(i+k*12)*0.381966)%1.0,0.40+0.07*(i%3),0.62))
        if c not in used: return c
for i,(n,sec) in enumerate(NEWCLS.items()):
    if n in names:
        old=[d for d in dis if d[0]==n][0]; used.discard(old[1].lower()); old[1]=colour(i); used.add(old[1]); continue
    if sec=='Recombination': k=max([x for x,d in enumerate(dis) if d[2]==sec],default=len(dis)-1)   # a new last section
    else:
        assert any(d[2]==sec for d in dis),sec; k=max(x for x,d in enumerate(dis) if d[2]==sec)
    c=colour(i); used.add(c); dis.insert(k+1,[n,c,sec]); names.add(n); added+=1
for r in REC: assert r['disease'] in names,r['disease']
html=html[:m.start(1)]+json.dumps(dis,ensure_ascii=False,separators=(',',':'))+html[m.end(1):]
tt='["Hybridisation and fertility",["Hybridization"]]]'
if '["Recombination"]' not in html:
    assert html.count(tt)==1
    html=html.replace(tt,'["Hybridisation and fertility",["Hybridization"]],["Recombination and meiosis",["Recombination"]]]')
if '"seed_ex24.json"' not in html:
    assert html.count('"seed_ex23.json","seed_th01.json"')==1
    html=html.replace('"seed_ex23.json","seed_th01.json"','"seed_ex23.json","seed_ex24.json","seed_th01.json"')
if not DRY: open(W+'index.html','w',encoding='utf-8').write(html)
print('DIS classes now',len(dis),'(added',added,')')
