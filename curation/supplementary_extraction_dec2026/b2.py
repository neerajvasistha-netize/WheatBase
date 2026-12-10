import pandas as pd, json, re, collections, os
n=pd.read_pickle('nopos.pkl'); W='/home/claude/wheatnhr-atlas/web/'
s1=json.load(open(W+'seed_sx01.json'))
for r in s1['reports']:
    if r['disease']=='Leaf rust': print('sx01 leaf rust:',r['name'],r['note'][:200])
fs=pd.read_pickle('fs.pkl')
ndoi=lambda d: re.sub(r'^(10\.\d{4,9})_', r'\1/', str(d).strip().lower())
ref=dict(zip(fs.DOI.map(ndoi),fs.Reference))
BADW=set('genome qtl identification dissection genetic unknown major and the high fine mapping construction association development characterization use using multi new whole nested considering deciphering enhancing simultaneous evaluation assessment allelic alternative different dissecting performing capturing combining maximizing thorough unlocking uncovering multispectral molecular necrotrophic separating systematic isolation linkage quantitative genomic genetics pleiotropic dwarfing marker physical candidate comparative eight gwas snp gni atp dense trade main tiller variants linked wide a pbb plant journal science'.split())
def short(d):
    t=str(ref.get(d,''));m=re.match(r"([A-Z][\w\-']+) et al\. \((\d{4})\)",t)
    if m and m.group(1).lower() not in BADW: return f"{m.group(1)} et al. ({m.group(2)})"
    y=re.search(r'\((\d{4})\)',t); return f"Study {d}" + (f" ({y.group(1)})" if y else "")
def title(d):
    t=str(ref.get(d,'')); t=re.sub(r'^.*?\(\d{0,4}\)\.\s*','',t); return t.split('. ')[0][:250]
CAT={'Plant height':'Plant height','Phenology':'Phenology','Yield & components':'Yield and yield components','Spike & grain morphology':'Spike and grain morphology','Grain quality & nutrition':'Grain quality','Root traits':'Root system architecture'}
ELEM={'Ni','Mn','Cu','Zn','Fe','Mg','Ca','K','P','S','Mo','Co','Se','Na','B','Al','Sr','Ba','Rb'}
def trait(r):
    c=r.trait_category; t=str(r.trait_full_name).strip()
    if c=='Disease: Powdery mildew' and t=='PM': return 'Powdery mildew'
    if c.startswith('Abiotic') and 'Heat susceptibility' in t: return 'Heat stress'
    if c in CAT: return CAT[c]
    if t=='Cd': return 'Cadmium accumulation'
    if t in ELEM: return 'Grain quality'
    return 'Other agronomic traits'
v=lambda x:'' if str(x).strip().lower() in('ns','nan','none','') else str(x).strip()
reps=[];bad=0;k=0;keys={}
for d in sorted(n.doi_n.unique()): keys[d]=f"SX_{len(keys)+101:03d}"
for _,r in n.iterrows():
    nm=v(r.locus_name) or v(r.peak_marker)
    m=re.search(r'(?<![0-9A-Za-z])([1-7][ABD])(?![0-9])',nm)
    if m and m.group(1)!=r.chr: bad+=1; continue
    k+=1; cls={'Designated gene':'DG'}.get(r.locus_class,r.locus_class); sh=short(r.doi_n)
    note=f"{cls} reported by {sh} for {v(r.trait_full_name) or v(r.trait_as_reported)} (trait as reported: {v(r.trait_as_reported)}; category in extraction: {r.trait_category}). No usable physical position in the supplementary files"
    pa=v(r.position_as_reported); asmr=v(r.reference_assembly)
    if pa: note+=f" (position as reported: {pa}{'; assembly: '+asmr if asmr else '; assembly not named'})"
    note+="; awaiting in silico placement."
    if v(r.genetic_position_cM): note+=f" Genetic position: {v(r.genetic_position_cM)} cM."
    note+=f" Source: supplementary file, {v(r.where_found)}."
    for lab,col in (("Environments",'environments'),("Candidate genes (authors)",'candidate_genes'),("Marker sequences",'marker_sequences'),("Extraction note",'curation_note')):
        if v(r[col]): note+=f" {lab}: {v(r[col])}."
    mk=v(r.peak_marker); fl=' - '.join(x for x in (v(r.left_flanking_marker),v(r.right_flanking_marker)) if x)
    rec={"id":f"SX-{20000+k:05d}","name":nm,"cls":cls,"disease":trait(r),"chr":r.chr,"start":None,"end":None,"peak":None,"ref":"RefSeq v1.0",
      "marker":mk+(f" ({fl})" if fl else ""),"pve":v(r.PVE_percent),"stat":('LOD '+v(r.LOD)) if v(r.LOD) else (('p-value column: '+v(r.p_value)) if v(r.p_value) else ''),
      "source":keys[r.doi_n],"grade":"D","curation":"owner's supplementary-file extraction (Dec 2026), cleaned in code; unplaced, kept for in silico PCR","evidence":"","note":note}
    if v(r.donor_genotype): rec["donor"]=v(r.donor_genotype)
    if v(r.country): rec["country"]=v(r.country)
    reps.append(rec)
srcs={keys[d]:{"citation":f"{short(d)} {title(d)}. https://doi.org/{d}","url":f"https://doi.org/{d}","short":short(d)} for d in keys}
json.dump({"reports":reps,"sources":srcs},open(W+'seed_sx02.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump({k:{'doi':d,'short':short(d),'title':title(d)} for d,k in keys.items()},open('srckeys2.json','w'))
print(len(reps),'dropped',bad,'studies',len(keys),collections.Counter(r['disease'] for r in reps).most_common(12))
print(sum(1 for x in srcs.values() if x['short'].startswith('Study')),'studies without parsed author')
print(os.path.getsize(W+'seed_sx02.json')/1e6)
