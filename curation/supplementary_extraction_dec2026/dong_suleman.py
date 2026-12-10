import pandas as pd, json, os, sys, collections
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
def place(rec,ch,s,e):
    iv=e is not None and e!=s; a={'chr':ch,'flag':'as_reported',**({'start':s,'end':e} if iv else {'peak':s})}; rec['asm']={'RefSeq v1.0':a}
    res=R.L.lift(ch,s,e if iv else s,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
    if 'start' in res: o.update({'start':res['start'],'end':res['end']} if iv else {'peak':res['start']})
    rec['asm']['RefSeq v2.1']=o
    if iv: rec['start'],rec['end'],rec['peak']=s,e,None
    else: rec['start'],rec['end'],rec['peak']=None,None,s
# Dong 2025 Table S3
d=pd.read_excel('/mnt/user-data/uploads/7694fcd2-122_2025_4980_MOESM2_ESM.xlsx','Table S3',header=1,dtype=str).dropna(subset=['Region','Chrom'])
D=[]
for i,(_,r) in enumerate(d.iterrows(),1):
    ch=r.Chrom.strip(); s,e=round(int(float(r.Start))/1e6,6),round(int(float(r.End))/1e6,6)
    rec={"id":f"SX-D{i:04d}","name":r.Region,"cls":"QTL","disease":"Other agronomic traits","chr":ch,"ref":"RefSeq v1.0","marker":r['Peak SNP'],"pve":str(round(float(r['R2 (%)']),2)),
      "stat":f"LOD {round(float(r.LOD),2)}","source":"SX_DONG2025","grade":"B","curation":"owner-supplied ESM 2 Table S3 of Dong et al. 2025 (TAG); Dec 2026",
      "evidence":"carbon isotope discrimination (CID); GWAS-derived QTL region",
      "note":f"GWAS-derived QTL region {r.Region} for carbon isotope discrimination (CID, an indicator of water-use efficiency) reported by Dong et al. (2025): {ch}:{int(float(r.Start)):,}-{int(float(r.End)):,} bp, peak SNP {r['Peak SNP']}, LOD {round(float(r.LOD),2)}, R2 {round(float(r['R2 (%)']),2)}%, significant difference between alleles: {r['Significant Difference']}. Positions taken as RefSeq v1.0 (the study's candidate genes carry v1.1 IDs on these coordinates). Source: Table S3."}
    place(rec,ch,s,e); D.append(rec)
# Suleman 2025 Table S4 (titled S5)
t=pd.read_excel('/mnt/user-data/uploads/00dd8d3a-11032_2025_1600_MOESM2_ESM.xlsx','Table S4',header=None,dtype=str).iloc[3:]; t.columns=['snp','chr','pos','env','pf','pm']
t=t.dropna(subset=['snp','chr']); t['pv']=pd.to_numeric(t.pf,errors='coerce')
S=[]
for i,(m,g) in enumerate(t.groupby('snp',sort=False),1):
    b=g.loc[g.pv.idxmin()]; ch=b.chr.strip(); mb=round(float(b.pos),6)
    rec={"id":f"SX-S{i:04d}","name":m,"cls":"MTA","disease":"Plant height","chr":ch,"ref":"RefSeq v1.0","marker":m,"pve":"","stat":f"P = {b.pf} (FarmCPU); {b.pm} (MLM)",
      "source":"SX_SULEMAN2025","grade":"B","curation":"owner-supplied ESM 2 Table S5 (sheet 'Table S4') of Suleman et al. 2025 (Mol Breeding); Dec 2026","evidence":"plant height; 200 historical Pakistani spring wheat cultivars",
      "note":f"SNP associated with plant height reported by Suleman et al. (2025) (200 historical spring wheat cultivars from Pakistan). Best P {b.pf} (FarmCPU) / {b.pm} (MLM) in {b.env}; detected in: {'; '.join(sorted(set(g.env)))}. Position {ch} {b.pos} Mb; assembly not named in the table, taken as RefSeq v1.0 (check). Source: ESM 2 Table S5."}
    place(rec,ch,mb,None); S.append(rec)
src={"SX_DONG2025":{"citation":"Dong Q, Lu S, Ren H, et al. (2025) Deciphering the regulatory network of carbon isotope discrimination in bread wheat through genome-wide association studies and genomic prediction. Theoretical and Applied Genetics 138:212. https://doi.org/10.1007/s00122-025-04980-2","url":"https://doi.org/10.1007/s00122-025-04980-2","short":"Dong et al. (2025)"},
     "SX_SULEMAN2025":{"citation":"Suleman HM, Qayyum H, ur Rehman S, et al. (2025) Genetic dissection of plant height in spring wheat from Pakistan using genome-wide SNPs and allele-specific Rht markers. Molecular Breeding 45:90. https://doi.org/10.1007/s11032-025-01600-1","url":"https://doi.org/10.1007/s11032-025-01600-1","short":"Suleman et al. (2025)"}}
json.dump({"reports":D+S,"sources":src},open(W+'seed_sx14.json','w'),ensure_ascii=False,separators=(',',':'))
print('Dong QTL',len(D),'Suleman SNPs',len(S))
