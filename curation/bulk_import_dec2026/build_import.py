"""Owner-supplied extraction workbooks (/Users/neerajvasistha/Downloads/WheatBase_Extracted_All_Excel, 14 Dec 2026):
every 'Significant_Loci'/'Loci'/'Reported_Loci' sheet of the Codex re-extraction, DeepSearch and remaining-paper workbooks.
One record per extracted locus row. Rules applied: duplicate rows of the same study dropped; rows without a valid wheat
chromosome dropped; rows whose chromosome contradicts the locus name dropped; positions kept only when 0 < x <= 1000 Mb;
assembly from the sheet (v1.x -> RefSeq v1.0 coordinates and lifted to v2.1, v2.x -> v2.1, wild-emmer/durum assemblies not
placed); where the sheet gives a position but no assembly, the peak marker's position in the atlas marker table decides the
assembly when it agrees within 5 Mb, otherwise the marker's own position is used and the reported number is kept in the note."""
import pandas as pd,json,re,gzip,os,sys,collections,math
P='/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'; sys.path.insert(0,P); cwd=os.getcwd(); os.chdir(P); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
M=json.load(gzip.open('/home/claude/wheatnhr-atlas/data/markerpos_all.json.gz','rt')); kk=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
CHRLEN=json.loads(re.search(r'const CHR=(\{[^;]+\});',open(W+'index.html').read()).group(1))
B=pd.read_pickle('dedup.pkl')
B['doi']=B['doi'].map(lambda d: re.sub(r'\(0123456789.*$','',str(d)).rstrip('( ').rstrip('.'))
CR=json.load(open('crossref.json')); FM=json.load(open('meta_from_files.json'))
# ---- trait mapping ----
sp=open('/home/claude/wheatnhr-atlas/curation/trait_split_dec2026/split_traits.py').read()
ns={}
exec(sp[sp.find('FULL=['):sp.find('def tt(')],{'re':re},ns)
FULL,CODE=ns['FULL'],ns['CODE']
def classify(text,name=''):
    t=re.sub(r'Heterosis/dominance of ','',str(text or ''))
    if t and len(re.findall(r',\s*[A-Za-z]',t))<2:
        for nm,p in FULL:
            if re.search(p,t,re.I): return nm
    m=re.match(r'^Q([A-Za-z]+?)(?:[.\-_]|\d)',str(name or ''))
    if m:
        c=CODE.get(m.group(1).lower())
        if c: return c
    return None
CAT={'Disease: Fusarium head blight':'Fusarium head blight','Disease: Leaf rust':'Leaf rust','Disease: Stem rust':'Stem rust','Disease: Stripe rust':'Stripe rust',
 'Disease: Septoria tritici blotch':'Septoria tritici blotch','Disease: Powdery mildew':'Powdery mildew','Disease: Fusarium crown rot':'Fusarium crown rot',
 'Disease: Barley yellow dwarf virus':'Barley yellow dwarf virus','Disease: Soil-borne wheat mosaic virus':'Soil-borne wheat mosaic virus','Disease: Foliar/spike disease':'Leaf spot complex',
 'Insect/pest: English grain aphid (Sitobion avenae)':'English grain aphid','Insect/pest: Wheat pest':'Wheat insect pests',
 'Insect/pest: Cereal cyst nematode (Heterodera filipjevi)':'Cereal cyst nematode','Insect/pest: cereal cyst nematode':'Cereal cyst nematode','Insect/pest: Pratylenchus thornei':'Root lesion nematode',
 'Abiotic stress: Drought':'Drought stress','Abiotic stress: drought':'Drought stress','Abiotic stress: Drought / Stay-green':'Drought stress',
 'Abiotic stress: Heat':'Heat stress','Abiotic stress: High night temperature':'Heat stress',
 'Abiotic stress: Cold':'Cold and frost stress','Abiotic stress: Cold / Freezing':'Cold and frost stress','Abiotic stress: Freezing / Cold':'Cold and frost stress',
 'Abiotic stress: Salinity':'Salinity stress','Abiotic stress: salinity':'Salinity stress','Abiotic stress: Salt':'Salinity stress','Abiotic stress: Low potassium / salinity':'Salinity stress',
 'Abiotic stress: Nitrogen':'Nutrient use efficiency','Abiotic stress: Nitrogen / Drought':'Nutrient use efficiency','Abiotic stress: Low phosphorus':'Nutrient use efficiency','Abiotic stress: Low potassium':'Nutrient use efficiency',
 'Abiotic stress: Cadmium toxicity':'Cadmium Toxicity','Physiological / vegetation index':'Vegetation indices','Plant height':'Plant height','Plant architecture':'Tillering and plant architecture',
 'Root traits':'Root system architecture','Pre-harvest sprouting / dormancy':'Pre-harvest sprouting and dormancy'}
SOFT={'Grain quality & nutrition':'Grain quality','Grain quality':'Grain quality','Grain quality / micronutrients':'Grain quality','Quality & Seed':'Grain quality',
 'Phenology':'Phenology (trait not stated)','Yield & components':'Yield components (trait not stated)','Yield & yield components':'Yield components (trait not stated)',
 'Agronomic & yield traits':'Yield components (trait not stated)','Spike & grain morphology':'Spike and grain traits (trait not stated)','Seed morphology':'Spike and grain traits (trait not stated)',
 'Other agronomic traits':'Other agronomic traits','Abiotic stress: Stress susceptibility':'Other agronomic traits'}
def trait_of(cat,tr,full,name):
    cat=str(cat).strip()
    if cat in CAT: return CAT[cat],'category'
    txt=(str(full or '')+' | '+str(tr or '')).strip(' |')
    c=classify(txt,name)
    if c: return c,'reported trait'
    return SOFT.get(cat,'Other agronomic traits'),'category'
# ---- helpers ----
def norm_chr(c):
    m=re.match(r'^(?:CHR)?([1-7][ABD])',str(c).upper().replace(' ','').replace('CHR',''))
    return m.group(1) if m else None
def asm_of(s):
    s=re.sub(r'\s+',' ',str(s)).strip().lower()
    if not s or s in ('nr','none','nan','na','-'): return 'NR'
    if any(w in s for w in ('zavitan','svevo','wew','durum','tritd','emmer','barley','rice')): return 'other'
    if re.search(r'v\.?\s*2',s): return 'RefSeq v2.1'
    if re.search(r'v\.?\s*1',s): return 'RefSeq v1.0'
    return 'other'
nn=lambda v: (lambda x: x if x is not None and math.isfinite(x) and 0<x<=1000 else None)(pd.to_numeric(str(v).replace(',',''),errors='coerce') if str(v).strip() not in ('','nan','NR','None') else None)
def mpos(name,ch):
    L=[x for x in M.get(kk(name),[]) if x[0]==ch]
    v1=[x for x in L if x[2]=='RefSeq v1.0']; v2=[x for x in L if x[2]=='RefSeq v2.1']
    return (v1 or v2 or [None])[0]
def lift(ch,s,e):
    res=R.L.lift(ch,s,e,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
    if 'start' in res:
        if s==e: o['peak']=res['start']
        else: o['start'],o['end']=res['start'],res['end']
    return o
val=lambda v:(lambda s: '' if s in ('','nan','NR','None','none') else s)(str(v).strip())
# ---- build ----
B['chrN']=B['chr'].map(norm_chr)
rows=B[B['chrN'].notna()].copy()
drop_chr=len(B)-len(rows)
nm=rows['locus_name'].astype(str)
cn=nm.str.extract(r'[-._]([1-7][ABD])(?:[.\-_ ]|$)')[0]
bad=cn.notna()&(cn!=rows['chrN'])
rows=rows[~bad]
SRC={}; recs=[]; stats=collections.Counter()
def srckey(doi):
    return 'EX_'+re.sub(r'[^A-Za-z0-9]+','_',doi)[:48].strip('_').upper()
for doi,grp in rows.groupby('doi',sort=False):
    k=srckey(doi); meta=dict(FM.get(doi) or {}); cr=CR.get(doi) or {}
    title=cr.get('title') or meta.get('title') or ''
    auth=cr.get('authors') or meta.get('author') or ''
    yr=cr.get('year') or meta.get('year') or ''
    jour=cr.get('journal') or meta.get('journal') or ''
    fay=val(grp['first_author_year'].iloc[0])
    isdoi=bool(re.match(r'^10\.\d{4,9}/',doi))
    yr2=str(yr) if re.fullmatch(r'(19|20)\d\d',str(yr)) else ''
    if not yr2:
        m=re.search(r'\((19|20)\d\d\)',fay)
        if m and auth: yr2=m.group(0)[1:-1]
    short=None
    if auth and str(auth)!='nan':
        a0=re.split(r'[;,]',str(auth))[0].strip()
        if a0: short=a0.split()[-1] if ' ' in a0 and not a0.endswith('.') else a0
        if short: short=re.sub(r'\s+',' ',short)+' et al.'+(f' ({yr2})' if yr2 else '')
    if not short and re.match(r"^[A-Z][A-Za-z\-' ]+ (et al\.?,? ?|and )",fay): short=re.sub(r'\s+',' ',fay).strip()
    if not short: short=(('DOI '+doi) if isdoi else re.sub(r'^\d+\s*-\s*','',fay)[:70])
    cit=' '.join(x for x in [str(auth),('('+str(yr)+')') if yr else '',str(title).rstrip('.')+'.' if title else '',str(jour) if jour else '',('https://doi.org/'+doi) if isdoi else ''] if x and x!='nan').strip()
    SRC[k]={'citation':re.sub(r'\s+',' ',cit) or short,'url':('https://doi.org/'+doi) if isdoi else '','short':short,'country':''}
    cs=val(grp['country'].iloc[0])
    if cs: SRC[k]['country']=cs
    for _,r in grp.iterrows():
        ch=r['chrN']; a=asm_of(r['reference_assembly'])
        s,e,p=nn(r['start_Mb']),nn(r['end_Mb']),nn(r['peak_Mb'])
        if s is not None and e is not None and s>e: s,e=e,s
        name=val(r['locus_name']) or val(r['peak_marker']) or 'locus'
        mk=' - '.join([x for x in [val(r['left_flanking_marker']),val(r['right_flanking_marker'])] if x]) or val(r['peak_marker'])
        cls={'MTA':'MTA','QTN':'QTN','QTL':'QTL','Gene':'DG','Designated gene':'DG'}.get(val(r['locus_class']),'QTL')
        dis,how=trait_of(r['trait_category'],r['trait_as_reported'],r['trait_full_name'],name)
        rec={'id':None,'name':name,'cls':cls,'disease':dis,'chr':ch,'start':None,'end':None,'peak':None,'ref':'RefSeq v1.0',
             'marker':mk,'pve':val(r['PVE_percent']),'stat':'','source':k,'grade':'D','curation':'owner-supplied extraction workbook, Dec 2026'}
        st=[]
        if val(r['LOD']): st.append('LOD '+val(r['LOD']))
        if val(r['p_value']): st.append('P '+val(r['p_value']))
        rec['stat']='; '.join(st)
        ev=[]
        if val(r['trait_as_reported']): ev.append('trait as reported: '+val(r['trait_as_reported']))
        if val(r['trait_full_name']) and val(r['trait_full_name'])!=val(r['trait_as_reported']): ev.append(val(r['trait_full_name']))
        if val(r['environments']): ev.append('environments: '+val(r['environments']))
        iso=val(r['race_pathotype_isolate'])
        if iso and not re.match(r'^(NR|Not applicable|Not reported|NA)\b',iso,re.I): ev.append('isolate/race: '+iso)
        rec['evidence']='; '.join(ev)[:400]
        note=[f"{cls} reported by {short}"+(f" for {val(r['trait_full_name']) or val(r['trait_as_reported'])}" if (val(r['trait_full_name']) or val(r['trait_as_reported'])) else '')+"."]
        gen=val(r['significance_threshold'])
        for lab,c_ in (('Peak marker','peak_marker'),('Flanking markers',None),('Population','population_type'),('Population details','population_details'),
                       ('Favourable allele','favourable_allele'),('Donor','donor_genotype'),('Additive effect','additive_effect'),
                       ('Threshold',None if False else 'significance_threshold'),('Candidate genes','candidate_genes'),('Genetic position (cM)','genetic_position_cM'),
                       ('Curation note','curation_note')):
            v=mk if c_ is None else val(r[c_])
            if lab=='Threshold' and re.fullmatch(r'P\s*<=?\s*0?\.05',v or '',re.I): continue
            if lab=='Population details' and len(v or '')>120: v=v[:120]+'...'
            if v and lab!='Flanking markers': note.append(f"{lab}: {v}.")
            elif v and lab=='Flanking markers' and val(r['left_flanking_marker']): note.append(f"Flanking markers: {v}.")
        if val(r['position_as_reported']) and not re.fullmatch(r'[\d.,]+',val(r['position_as_reported'])): note.append('Position as reported: '+val(r['position_as_reported'])+'.')
        if val(r['where_found']): note.append('Source: '+val(r['where_found'])+'.')
        note.append('Extraction: '+val(r['_file'])+(', row marked verified' if val(r['verify'])=='Yes' else '')+'.')
        # placement
        lo,hi=(s,e) if (s is not None and e is not None) else (None,None)
        pk=p if p is not None else (s if (s is not None and e is None) else None)
        if lo is not None and hi is not None and lo==hi: pk,lo,hi=lo,None,None
        place=None
        if a in ('RefSeq v1.0','RefSeq v2.1') and (pk is not None or lo is not None): place=a
        elif a=='NR' and (pk is not None or lo is not None):
            q=pk if pk is not None else (lo+hi)/2; mp=mpos(val(r['peak_marker']),ch)
            if mp and abs(mp[1]-q)<=5: place=mp[2]; note.append(f"Assembly not stated in the source table; taken as {mp[2]} because the peak marker {val(r['peak_marker'])} lies at {mp[1]:.2f} Mb there ({mp[3]}).")
            elif mp: pk,lo,hi=mp[1],None,None; place=mp[2]; note.append(f"Assembly not stated and the reported position ({q:.2f} Mb) does not match the marker, so the position of the peak marker {val(r['peak_marker'])} in the atlas marker table was used ({mp[2]}; {mp[3]}).")
            else: note.append('Assembly not stated in the source table and the peak marker has no position in the atlas, so the reported position was not used.')
        elif a=='other' and (pk is not None or lo is not None):
            note.append(f"Position reported on another assembly ({val(r['reference_assembly'])}), which is not Chinese Spring, so it was not placed.")
        if place is None and pk is None and lo is None:
            mp=mpos(val(r['peak_marker']),ch)
            if mp: pk,place=mp[1],mp[2]; note.append(f"No position in the source table; placed from the peak marker {val(r['peak_marker'])} in the atlas marker table ({mp[2]}; {mp[3]}).")
        if place:
            CL=CHRLEN.get(ch,900)
            if (pk is not None and pk>CL) or (hi is not None and hi>CL):
                note.append(f"Reported position lies beyond the length of {ch} ({CL} Mb), so it was not used."); place=None
        if place:
            rec['ref']=place; a_={'chr':ch,'flag':'as_reported'}
            if pk is not None: rec['peak']=round(pk,6); a_['peak']=round(pk,6)
            else: rec['start'],rec['end']=round(lo,6),round(hi,6); a_['start'],a_['end']=round(lo,6),round(hi,6)
            rec['asm']={place:a_}
            if place=='RefSeq v1.0':
                S=rec['peak'] if rec['peak'] is not None else rec['start']; E=rec['peak'] if rec['peak'] is not None else rec['end']
                rec['asm']['RefSeq v2.1']=lift(ch,S,E)
            rec['grade']='C' if 'atlas marker table' in note[-1] or 'Assembly not stated' in ' '.join(note[-2:]) else 'B'
        else:
            rec['grade']='D'; note.append('Awaiting a physical position.')
        rec['note']=' '.join(note)[:1500]
        recs.append(rec); stats[rec['grade']]+=1; stats['placed' if place else 'unplaced']+=1
for i,rec in enumerate(recs,1): rec['id']=f'EXB{i:06d}'
print('dropped: invalid chromosome',drop_chr,'| chromosome contradicts locus name',int(bad.sum()))
print('records',len(recs),dict(stats),'studies',len(SRC))
json.dump({'reports':recs,'sources':SRC},open('build_all.json','w'),default=float,ensure_ascii=False,separators=(',',':'))
print('bytes',os.path.getsize('build_all.json'))
print(collections.Counter(r['disease'] for r in recs).most_common(15))
