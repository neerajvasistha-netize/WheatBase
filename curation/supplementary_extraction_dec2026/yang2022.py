import pandas as pd, json, os, sys
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
d=pd.read_excel('/mnt/user-data/uploads/4fcfbfd2-Data_Sheet_1_3.xlsx','Table 11',header=None,dtype=str).iloc[3:]
T={'KW':('Kernel width','Spike and grain morphology'),'KL':('Kernel length','Spike and grain morphology'),'HD':('Heading date','Phenology'),'SNS':('Spikelet number per spike','Spike and grain morphology'),'HT':('Plant height','Plant height')}
reps=[]
for i,(_,r) in enumerate(d.iterrows(),1):
    full,cat=T[r[0]]; ch=r[4]; s,e=round(int(r[5])/1e6,6),round(int(r[6])/1e6,6)
    rec={"id":f"SX-Y{i:03d}","name":r[8],"cls":"MTA","disease":cat,"chr":ch,"start":s,"end":e,"peak":None,"ref":"RefSeq v1.0","marker":"","pve":"","stat":"",
      "source":"SX_YANG2022","grade":"C","curation":"owner-supplied Table S11 of Yang et al. 2022 (Front Plant Sci); predicted candidate gene, not a mapped locus; Dec 2026",
      "evidence":f"{r[9]} transcription factor; selective population {r[11]}; main haplotype {r[14]}",
      "note":f"Predicted candidate transcription-factor gene {r[8]} ({r[9]}) for {full} (trait as reported: {r[0]}): inside a previously reported {r[0]} QTL ({r[1]}:{int(r[2]):,}-{int(r[3]):,} bp) and in a selective region ({r[11]}); proposed by Yang et al. (2022), not mapped by them. Gene position {ch}:{int(r[5]):,}-{int(r[6]):,} bp (RefSeq v1.0 gene model). Source: Table S11.",
      "asm":{"RefSeq v1.0":{"chr":ch,"flag":"as_reported","start":round(s,3),"end":round(e,3)}}}
    res=R.L.lift(ch,s,e,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
    if 'start' in res: o.update(start=res['start'],end=res['end'])
    rec['asm']['RefSeq v2.1']=o; reps.append(rec)
src={"SX_YANG2022":{"citation":"Yang G, Zhang Y, Wei X, Cui L, Nie X (2022) Genetic Diversity of Transcription Factor Genes in Triticum and Mining for Promising Haplotypes for Beneficial Agronomic Traits. Frontiers in Plant Science 13:899292. https://doi.org/10.3389/fpls.2022.899292","url":"https://doi.org/10.3389/fpls.2022.899292","short":"Yang et al. (2022)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx09.json','w'),ensure_ascii=False,separators=(',',':')); print(len(reps))
