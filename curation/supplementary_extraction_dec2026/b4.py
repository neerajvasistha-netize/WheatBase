import pandas as pd, json, re, collections, os, sys
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
b=pd.read_pickle('bulk.pkl'); W='/home/claude/wheatnhr-atlas/web/'
t=b.trait_full_name.fillna('').str.strip(); ta=b.trait_as_reported.fillna('').str.strip()
bad=t.str.fullmatch(r'(?i)chr\.?\s*[1-7][ABD]|\d+(\.\d+)?|ns|')&ta.str.fullmatch(r'(?i)chr\.?\s*[1-7][ABD]|\d+(\.\d+)?|ns|')
print('junk trait rows',bad.sum(),b[bad].doi.value_counts().to_dict()); b=b[~bad]
print(b.groupby('doi').trait_full_name.agg(lambda s:s.value_counts().head(4).to_dict()).to_string())
SH={'10.1007/s00122-019-03522-x':('Würschum et al. (2020)','Würschum et al. (2020) Refining the genetic architecture of flag leaf glaucousness in wheat. Theoretical and Applied Genetics 133:981-991'),
 '10.1093/plphys/kiaf154':('Study 10.1093/plphys/kiaf154 (2025)','(2025) Plant Physiology article kiaf154 (title not recorded in the extraction)'),
 '10.1007/s00122-025-04980-2':('TAG 2025, carbon isotope discrimination GWAS','(2025) Deciphering the regulatory network of carbon isotope discrimination in bread wheat through genome-wide association studies and genomic prediction. Theoretical and Applied Genetics')}
KEY={d:f"SX_2{i:02d}" for i,d in enumerate(SH)}
CAT={'Plant height':'Plant height','Phenology':'Phenology','Yield & components':'Yield and yield components','Spike & grain morphology':'Spike and grain morphology','Grain quality & nutrition':'Grain quality','Root traits':'Root system architecture'}
v=lambda x:'' if str(x).strip().lower() in('ns','nan','none','') else str(x).strip()
reps=[];k=0;drop=0
for _,r in b.iterrows():
    nm=v(r.locus_name) or v(r.peak_marker); m=re.search(r'(?<![0-9A-Za-z])([1-7][ABD])(?![0-9])',nm)
    if m and m.group(1)!=r.chr: drop+=1; continue
    k+=1; cls={'Designated gene':'DG'}.get(r.locus_class,r.locus_class); pl=bool(r.place)
    s,e,p=[None if pd.isna(x) else round(float(x),6) for x in (r.s,r.e,r.p)]
    if s is not None and e is None: e=s
    if s is None and e is not None: s=e
    iv=pl and s is not None and s!=e
    note=f"{cls} reported by {SH[r.doi][0]} for {v(r.trait_full_name) or v(r.trait_as_reported)} (trait as reported: {v(r.trait_as_reported)}). "
    note+=(f"Position as reported: {v(r.position_as_reported) or 'see source'} ({v(r.reference_assembly)}). " if pl else f"No usable physical position{(' (position as reported: '+v(r.position_as_reported)+'; assembly: '+(v(r.reference_assembly) or 'not named')+')') if v(r.position_as_reported) else ''}; awaiting in silico placement. ")
    note+=f"Source: supplementary file, {v(r.where_found)}. Bulk table from this study: check whether every row is a significant locus."
    if v(r.genetic_position_cM): note+=f" Genetic position: {v(r.genetic_position_cM)} cM."
    if v(r.candidate_genes): note+=f" Candidate genes (authors): {v(r.candidate_genes)}."
    mk=v(r.peak_marker); fl=' - '.join(x for x in (v(r.left_flanking_marker),v(r.right_flanking_marker)) if x)
    rec={"id":f"SX-{40000+k:05d}","name":nm,"cls":cls,"disease":CAT.get(r.trait_category,'Other agronomic traits'),"chr":r.chr,
      "start":s if iv else None,"end":e if iv else None,"peak":(p if p is not None else (s if pl and not iv else None)) if pl else None,
      "ref":r.ref_atlas if pl else "RefSeq v1.0","marker":mk+(f" ({fl})" if fl else ""),"pve":v(r.PVE_percent),
      "stat":('LOD '+v(r.LOD)) if v(r.LOD) else (('p-value column: '+v(r.p_value)) if v(r.p_value) else ''),"source":KEY[r.doi],
      "grade":"B" if pl else "D","curation":"owner's supplementary-file extraction (Dec 2026), bulk-table study added at owner's request; cleaned in code","evidence":"","note":note}
    if v(r.donor_genotype): rec["donor"]=v(r.donor_genotype)
    if v(r.country): rec["country"]=v(r.country)
    if pl:
        a={'chr':r.chr,'flag':'as_reported'}; a.update({'start':round(s,3),'end':round(e,3)} if iv else {'peak':round(rec['peak'],3)})
        rec['asm']={r.ref_atlas:a}
        if r.ref_atlas=='RefSeq v1.0':
            q=rec['start'] if iv else rec['peak']; w=rec['end'] if iv else q
            res=R.L.lift(r.chr,min(q,w),max(q,w),R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
            if 'start' in res: o.update({'start':res['start'],'end':res['end']} if iv else {'peak':res['start']})
            rec['asm']['RefSeq v2.1']=o
    reps.append(rec)
srcs={KEY[d]:{"citation":SH[d][1]+f". https://doi.org/{d}","url":f"https://doi.org/{d}","short":SH[d][0]} for d in SH}
# split into <4MB files
files=[];cur=[];size=0
for r in reps:
    j=len(json.dumps(r,ensure_ascii=False));
    if size+j>3_600_000: files.append(cur);cur=[];size=0
    cur.append(r);size+=j
files.append(cur)
names=[]
for i,rs in enumerate(files):
    fn=f"seed_sx{4+i:02d}.json"; names.append(fn); u={r['source'] for r in rs}
    json.dump({"reports":rs,"sources":{k:v for k,v in srcs.items() if k in u}},open(W+fn,'w'),ensure_ascii=False,separators=(',',':'))
json.dump(names,open('b4names.json','w'))
print(len(reps),'dropped',drop,'placed',sum(1 for r in reps if r['grade']=='B'),names,collections.Counter(r['disease'] for r in reps))
