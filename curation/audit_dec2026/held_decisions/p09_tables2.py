from common import *
# ---- Jantasuriyarat et al. 2003 (TAG 108:... 1432-8), W-7984 x Opata 85, Tables 4 and 5, 'Combined' (across environments) rows; LR = likelihood ratio
def jan(i,cls,tr,sym,mk,ch,lr,r2,eff,iv):
    D(i,name=f'{sym}-{ch} ({mk})',marker=mk,cls=cls,trait=f'{tr} (combined environments)',pve=round(r2*100,1),stat=f'LR {lr}',effect=eff,
      why=f"Table {'4' if sym=='QGt' else '5'} 'Combined' row for {tr}, QTL {sym} on {ch} at the peak {mk}, 2-LOD support interval {iv}, LR {lr}, R2 {r2}, additive effect {eff}. The earlier name was the word 'Combined' and the stored PVE was the end of the support interval in cM.")
jan('EXB084473','Glume tenacity','Glume tenacity','QGt','Xgwm261','2DS',26.8,0.17,'0.36','34.4-54.5 cM (Xbcd1970-Xcdo1379)')
jan('EXB084485','Spike length','Spike length','QEl','Xbcd12','1BS',34.2,0.18,'0.42','36.4-44.2 cM')
jan('EXB084492','Spikelet number per spike','Spikelet number','QSpn','Xbcd1670','4AL',21.5,0.12,'0.57','54.4-77.1 cM')
# ---- Khlestkina et al. 2002 (TAG 104? 0788-X) Table 1, ITMI red coleoptile; LOD by interval mapping, F and Rsq by single-marker analysis
D('EXB034957',name='Xcdo1401',marker='Xcdo1401',cls='Anthocyanin pigmentation of coleoptile, culm and auricle',trait='Red coleoptile colour (field data)',pve=10.6,stat='LOD 2.10',
  why="Table 1 row 'Field data', marker Xcdo1401 on 4B, LOD by interval mapping 2.10, F by single-marker analysis 12.06, Rsq 0.1057. The earlier name was the experiment label and the stored PVE and LOD were the F-value.")
# ---- Demeke et al. 2001 (Crop Sci 41:1750) Table 3, PPO (L-DOPA) QTL: marker, LOD, R2 (%), chromosome, allele
def dem(i,mk,ch,lod,r2,cross,ctx):
    D(i,name=mk,marker=mk,cls='Polyphenol oxidase activity',trait=f'Polyphenol oxidase activity, L-DOPA ({cross}, {ctx})',pve=r2,stat=f'LOD {lod}',
      why=f"Table 3 row {mk} on {ch} for L-DOPA PPO activity ({cross}, {ctx}), LOD {lod}, R2 {r2}%. The earlier name was a row label of the ANOVA table (Year or Genotype).")
dem('EXB056709','Xfbb189','7D',2.5,18,'M6/Opata 85','Tule Lake 1998')
dem('EXB056710','Xfba314','2D',3.2,23,'M6/Opata 85','Tule Lake 1998')
dem('EXB056712','Xcdo1376','2B',2.3,12,'NY18/CC','Wooster greenhouse 1994')
for i,why in [
 ('EXB077525',"A sentence on SNP numbers per chromosome (the SNP-summary Table 1 of the paper), not a locus."),
 ('EXB077526',"A row of the SNP and linkage-disequilibrium summary table, not a locus."),
 ('EXB077527',"A row of the SNP and linkage-disequilibrium summary table, not a locus."),
 ('EXB077528',"A reference-list number ('75. Wilhelm EP ...'), not a locus."),
 ('EXB031122',"A sentence on linkage-disequilibrium blocks ('chromosome 5A and 7B which contain 12 and 11 blocks'), not a locus."),
 ('EXB030501',"A sentence ('Of the 10 genes, 7...'), not a locus."),
 ('EXB079961',"A sentence on the 1B QTLs for grain number ('explaining 4.18 and 5.6 %'); Table 3 of the paper lists no 1B QTL, so the record cannot be matched to one row."),
 ('EXB075281',"A sentence ('some 4D that explained 28, 11 and 14 % of the total'), not a locus."),
 ('EXB081477',"A sentence ('on chromosome 7B, accounting for 48 % and 61 %'), not a locus."),
 ('EXB080023',"A sentence on map length ('1.6 cM on chromosome 6A to 5.9 cM'), not a locus."),
]:
    K(i,why+" Recommended for removal; left unchanged until the owner confirms.")
