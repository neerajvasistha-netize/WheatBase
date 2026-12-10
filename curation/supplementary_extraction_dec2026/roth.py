import pandas as pd, json, re, os, sys, collections
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
d=pd.read_excel('/mnt/user-data/uploads/26d6daa7-erad481_suppl_supplementary_dataset_s1.xlsx','Table_Gene_List_MTA_dist',dtype=str)
a=d[d['type']=='associated SNP']
TR={'PH[max]':('Final plant height','Plant height'),'t[PH[start]]':('Time of start of stem elongation','Phenology'),'t[ph[start]]':('Time of start of stem elongation','Phenology'),
    't[PH[stop]]':('Time of end of stem elongation','Phenology'),'t[ph[stop]]':('Time of end of stem elongation','Phenology'),
    'T[min]':('Temperature response of stem elongation: T[min]','Other agronomic traits'),'lrc':('Temperature response of stem elongation: lrc','Other agronomic traits'),
    'r[max]':('Temperature response of stem elongation: r[max]','Other agronomic traits')}
reps=[];k=0;W='/home/claude/wheatnhr-atlas/web/'
for _,r in a.iterrows():
    inner=re.search(r'\((.*)\)\s*$',r.D2).group(1)
    parts=[p.strip() for p in re.split(r'-(?=MV:|lrc|[A-Za-z]+\[)',inner)]
    for p in parts:
        if p.startswith('MV:'): nm,cat=f"Multivariate model ({p[3:].strip()})",'Other agronomic traits'
        else: nm,cat=TR[p]
        k+=1; bp=int(float(r.pos)); mb=round(bp/1e6,6)
        rec={"id":f"SX-R{k:04d}","name":r.ID,"cls":"MTA","disease":cat,"chr":r.chr,"start":None,"end":None,"peak":mb,"ref":"RefSeq v1.0","marker":r.ID,"pve":"","stat":"",
          "source":"SX_ROTH2024","grade":"B","curation":"owner-supplied supplementary Dataset S1 (Table_Gene_List_MTA_dist), rows typed 'associated SNP'; Dec 2026",
          "evidence":f"{r.D1}; {r.D2}",
          "note":f"MTA for {nm} (trait as reported: {p}; trait group in file: {r.D1}) reported by Roth et al. (2024). Position {bp:,} bp; the file lists genes with RefSeq v1.0 IDs (TraesCS..01G) on the same coordinates, so positions are taken as RefSeq v1.0. Source: erad481 Supplementary Dataset S1, sheet Table_Gene_List_MTA_dist (type 'associated SNP'). Trait abbreviations as in the file; full definitions are in the article.",
          "asm":{"RefSeq v1.0":{"chr":r.chr,"flag":"as_reported","peak":round(mb,3)}}}
        res=R.L.lift(r.chr,mb,mb,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
        if 'start' in res: o['peak']=res['start']
        rec['asm']['RefSeq v2.1']=o; reps.append(rec)
src={"SX_ROTH2024":{"citation":"Roth L, Kronenberg L, Aasen H, Walter A, Hartung J, van Eeuwijk F, Piepho H-P, Hund A (2024) High-throughput field phenotyping reveals that selection in breeding has affected the phenology and temperature response of wheat in the stem elongation phase. Journal of Experimental Botany 75(7):2084-2099. https://doi.org/10.1093/jxb/erad481","url":"https://doi.org/10.1093/jxb/erad481","short":"Roth et al. (2024)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx04.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(a),'SNPs ->',len(reps),'records',collections.Counter(r['disease'] for r in reps))
