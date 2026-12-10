import pandas as pd, json, re, collections, os, sys, glob
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
k=pd.read_pickle('keep.pkl'); fs=pd.read_pickle('fs.pkl'); W='/home/claude/wheatnhr-atlas/web/'
def ndoi(d):
    d=str(d).strip().lower(); d=re.sub(r'^(10\.\d{4,9})_', r'\1/', d); return re.sub(r'^(10\.1093/[a-z0-9]+)_', r'\1/', d)
ref=dict(zip(fs.DOI.map(ndoi),fs.Reference.fillna('')))
BADW=set('genome qtl identification dissection genetic unknown major and the high fine mapping construction association development characterization use using multi new whole nested considering deciphering enhancing simultaneous evaluation assessment allelic alternative different dissecting performing capturing combining maximizing thorough unlocking uncovering multispectral molecular necrotrophic separating systematic isolation linkage quantitative genomic genetics pleiotropic dwarfing marker physical candidate comparative eight gwas snp gni atp dense trade main tiller variants linked wide a pbb plant journal science ns'.split())
KNOWN={'10.1007/s00122-019-03522-x':'Würschum et al. (2020)','10.1002/csc2.20739':'Semagn et al. (2022)','10.1007/s00122-026-05247-0':'Zapata et al. (2026)','10.1186/s12870-025-07322-y':'Bazhenov et al. (2025)'}
def short(d):
    if d in KNOWN: return KNOWN[d]
    t=ref.get(d,'');m=re.match(r"([A-Z][\w\-']+) et al\. \((\d{4})\)",t)
    if m and m.group(1).lower() not in BADW: return f"{m.group(1)} et al. ({m.group(2)})"
    y=re.search(r'\((\d{4})\)',t); return f"Study {d}"+(f" ({y.group(1)})" if y else "")
def title(d):
    t=ref.get(d,''); t=re.sub(r'^.*?\(\d{0,4}\)\.\s*','',t); return '' if t.strip().upper()=='NS' else t.split('. ')[0][:250]
CAT={'Plant height':'Plant height','Phenology':'Phenology','Yield & components':'Yield and yield components','Spike & grain morphology':'Spike and grain morphology','Grain quality & nutrition':'Grain quality','Root traits':'Root system architecture','Abiotic stress: Drought':'Drought stress','Abiotic stress: Heat':'Heat stress','Abiotic stress: Cold/frost':'Cold and frost stress','Abiotic stress: Salinity':'Salinity stress'}
ELEM={'Ni','Mn','Cu','Zn','Fe','Mg','Ca','K','P','S','Mo','Co','Se','Na','B','Al','Sr','Ba','Rb'}
def trait(r):
    c=r.trait_category; t=str(r.trait_full_name).strip(); tl=t.lower()
    if c.startswith('Disease') or c.startswith('Insect'):
        for kw,dz in (('powdery','Powdery mildew'),('leaf rust','Leaf rust'),('stripe rust','Stripe rust'),('yellow rust','Stripe rust'),('stem rust','Stem rust'),('fusarium','Fusarium head blight'),('septoria tritici','Septoria tritici blotch'),('tan spot','Tan spot'),('spot blotch','Spot blotch')):
            if kw in tl: return dz
        if t=='PM': return 'Powdery mildew'
        return 'Other agronomic traits'
    if c.startswith('Abiotic') and 'heat' in tl: return 'Heat stress'
    if c in CAT: return CAT[c]
    if t=='Cd': return 'Cadmium accumulation'
    if t in ELEM: return 'Grain quality'
    if re.match(r'(?i)FT(begin|end)|flowering time|heading',t): return 'Phenology'
    return 'Other agronomic traits'
v=lambda x:'' if str(x).strip().lower() in('ns','nan','none','') else str(x).strip()
keys={d:f"SX_{i+1:03d}" for i,d in enumerate(sorted(k.doi_n.unique()))}
reps=[];drop=0;i=0
for _,r in k.iterrows():
    nm=v(r.locus_name) or v(r.peak_marker); m=re.search(r'(?<![0-9A-Za-z])([1-7][ABD])(?![0-9])',nm)
    if m and m.group(1)!=r.chr: drop+=1; continue
    i+=1; cls={'Designated gene':'DG'}.get(r.locus_class,r.locus_class); pl=bool(r.place); sh=short(r.doi_n)
    s,e,p=[None if pd.isna(x) else round(float(x),6) for x in (r.s,r.e,r.p)]
    if s is not None and e is None: e=s
    if s is None and e is not None: s=e
    iv=pl and s is not None and s!=e; pk=(p if p is not None else (s if not iv else None)) if pl else None
    note=f"{cls} reported by {sh} for {v(r.trait_full_name) or v(r.trait_as_reported)} (trait as reported: {v(r.trait_as_reported)}). "
    note+=(f"Position as reported: {v(r.position_as_reported) or 'see source'} ({v(r.reference_assembly)}). " if pl else "No usable physical position in the supplementary files"+(f" (position as reported: {v(r.position_as_reported)}; assembly: {v(r.reference_assembly) or 'not named'})" if v(r.position_as_reported) else "")+"; awaiting in silico placement. ")
    note+=f"Source: supplementary file, {v(r.where_found)}."
    for lab,col in (("Significance threshold",'significance_threshold'),("Genetic position (cM)",'genetic_position_cM'),("Environments",'environments'),("Candidate genes (authors)",'candidate_genes'),("Marker sequences",'marker_sequences'),("Extraction note",'curation_note')):
        if v(r[col]): note+=f" {lab}: {v(r[col])}."
    mk=v(r.peak_marker); fl=' - '.join(x for x in (v(r.left_flanking_marker),v(r.right_flanking_marker)) if x)
    rec={"id":f"SX-{i:05d}","name":nm,"cls":cls,"disease":trait(r),"chr":r.chr,"start":s if iv else None,"end":e if iv else None,"peak":pk,
      "ref":r.ref_atlas if pl else "RefSeq v1.0","marker":mk+(f" ({fl})" if fl else ""),"pve":v(r.PVE_percent),
      "stat":('LOD '+v(r.LOD)) if v(r.LOD) else (('p-value column: '+v(r.p_value)) if v(r.p_value) else ''),"source":keys[r.doi_n],
      "grade":("A" if str(r.verify).strip().lower()!='yes' else "B") if pl else "D",
      "curation":"owner's supplementary-file extraction, threshold-filtered version (10 Dec 2026), cleaned in code"+("" if pl else "; unplaced, kept for in silico PCR"),"evidence":"","note":note}
    if v(r.donor_genotype): rec["donor"]=v(r.donor_genotype)
    if v(r.country): rec["country"]=v(r.country)
    if pl:
        a={'chr':r.chr,'flag':'as_reported'}; a.update({'start':round(s,3),'end':round(e,3)} if iv else {'peak':round(pk,3)}); rec['asm']={r.ref_atlas:a}
        if r.ref_atlas=='RefSeq v1.0':
            q=rec['start'] if iv else pk; w=rec['end'] if iv else q
            res=R.L.lift(r.chr,min(q,w),max(q,w),R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
            if 'start' in res: o.update({'start':res['start'],'end':res['end']} if iv else {'peak':res['start']})
            rec['asm']['RefSeq v2.1']=o
    reps.append(rec)
srcs={keys[d]:{"citation":(f"{short(d)} {title(d)}" if title(d) else short(d))+f". https://doi.org/{d}","url":f"https://doi.org/{d}","short":short(d)} for d in keys}
for f in glob.glob(W+'seed_sx*.json'): os.remove(f)
files=[];cur=[];size=0
for r in reps:
    j=len(json.dumps(r,ensure_ascii=False))
    if size+j>3_600_000: files.append(cur);cur=[];size=0
    cur.append(r);size+=j
files.append(cur); names=[]
for n,rs in enumerate(files):
    fn=f"seed_sx{n+1:02d}.json"; names.append(fn); u={r['source'] for r in rs}
    json.dump({"reports":rs,"sources":{a:b for a,b in srcs.items() if a in u}},open(W+fn,'w'),ensure_ascii=False,separators=(',',':'))
json.dump({'names':names,'srcs':srcs,'n':dict(collections.Counter(r['source'] for r in reps)),'tr':{s:collections.Counter(r['disease'] for r in reps if r['source']==s).most_common(1)[0][0] for s in srcs}},open('built.json','w'),ensure_ascii=False)
print(len(reps),'dropped',drop,'placed',sum(1 for r in reps if r['peak'] is not None or r['start'] is not None),names,collections.Counter(r['disease'] for r in reps).most_common(14))
print(sum(1 for s in srcs.values() if s['short'].startswith('Study')),'studies listed by DOI')
