from common import *
# ---- Chidzanga et al. 2021 (IJMS 22:4348) Table 2, Australian NAM population, plant height
D('EXB019439',name='LDB_4D_1',marker='LDB_4D_1',cls='Plant height',trait='Plant height (Dandaragan 2018)',pve=27.1,stat='P 1.3935e-14',
  why="Table 2 row Plant height, Dandaragan 2018, QTL LDB_4D_1 on 4D (candidate gene Rht-D1), P 1.3935e-14, R2 27.1%. The earlier name was the environment name.")
D('EXB019441',name='LDB_4D_1',marker='LDB_4D_1',cls='Plant height',trait='Plant height (Roseworthy 2019)',pve=21.9,stat='P 1.58475e-11',
  why="Table 2 row Plant height, Roseworthy 2019, QTL LDB_4D_1 on 4D (candidate gene Rht-D1), P 1.58475e-11, R2 21.9%. The earlier name was the environment name.")
# ---- Arora et al. 2019 (Front Plant Sci 10:54) Table 3, Ae. tauschii grain micronutrients (position in cM, POPSEQ)
def ar19(i,cls,tr,snp,ch,lp,eff):
    D(i,name=snp,marker=snp,cls=cls,trait=tr,pve='',stat=f'-log10(p) {lp}',effect=eff,
      why=f"Table 3 row {tr}, SNP {snp} on {ch}, -log10(p) {lp}, effect {eff}. The earlier name was the element symbol and the stored PVE was the -log10(p); the paper reports no PVE for this MTA.")
ar19('EXB060177','Grain iron (Fe)','Grain iron concentration (BLUP)','AT68157','4D',6.67,'3.45')
ar19('EXB060182','Grain zinc (Zn)','Grain zinc concentration (BLUP)','AT2707','2D',8.97,'3.39')
ar19('EXB060186','Grain copper (Cu)','Grain copper concentration (BLUP)','AT75576','5D',6.99,'-0.76')
ar19('EXB060189','Grain manganese (Mn)','Grain manganese concentration (BLUP)','AT105092','6D',6.81,'-5.74')
# ---- Arora et al. 2017 (Front Plant Sci 8:886) Table 2, Ae. tauschii grain architecture
def ar17(i,cls,tr,snp,ch,p,eff):
    D(i,name=snp,marker=snp,cls=cls,trait=tr,pve='',stat=f'P {p}',effect=eff,
      why=f"Table 2 row {tr}, SNP {snp} on {ch}, P {p}, allelic effect {eff}. The earlier name was the first word of the trait; the stored values were digits of the p-value. The paper reports no PVE for this MTA.")
ar17('EXB063070','Grain length','Grain length (BLUP)','AT_27890','1D','3.20e-5','0.12')
ar17('EXB063075','Grain width','Grain width (BLUP)','AT_85128','1D','2.70e-9','0.07')
ar17('EXB063083','Thousand grain weight','Grain weight (BLUP)','AT_87410','1D','2.20e-7','0.03')
# ---- Knps QTL (Biotechnol Biotechnol Equip 36, 2022; Table 3), BLUP rows
D('EXB056835',name='Qknps-DW-3A.1',marker='AX-110932569, AX-110919471',cls='Grain number per spike',trait='Kernel number per spike (BLUP)',pve=12.52,stat='LOD 6.76',effect='2.75',
  why="Table 3 row Qknps-DW-3A.1, BLUP, 3A 92.05-96.39 cM, flanking markers AX-110932569 and AX-110919471, LOD 6.76, PVE 12.52%, additive effect 2.75. The stored PVE 2.75 was the additive effect.")
D('EXB056839',name='Qknps-DW-3A.2',marker='AX-109399066, AX-111043802',cls='Grain number per spike',trait='Kernel number per spike (BLUP)',pve=13.54,stat='LOD 7.48',effect='2.87',
  why="Table 3 row Qknps-DW-3A.2, BLUP, 3A 151.86-152.31 cM, flanking markers AX-109399066 and AX-111043802, LOD 7.48, PVE 13.54%, additive effect 2.87. The stored PVE 2.87 was the additive effect.")
# ---- Mol Breed 41:10 (2021) Table 1, EGA Wylie / Sumai 3, flag-leaf trichome QTL on 4B (class left unchanged: DIS has no single-trait trichome class)
D('EXB083588',name='2275360 - 100006146',marker='2275360, 100006146',trait='Trichome length and density (flag leaf)',pve=69,stat='LOD 19.7',
  why="Table 1 row Flag leaf, interval mapping, 4B at 43.3 cM, left marker 2,275,360, right marker 100,006,146, LOD 19.7, R2 69%. The stored LOD 43.3 was the position in cM. The class is left as it was because the paper scores length and density together and DIS has no single-trait trichome class.")
# ---- Arora/NAM 2024 (Front Plant Sci 15:1460353) Table 4, spring wheat NAM, BLINK model
def nam(i,cls,tr,snp,ch,r2,p):
    D(i,name=snp,marker=snp,cls=cls,trait=tr,pve=r2,stat=f'P {p}',
      why=f"Table 4 row {tr}, SNP {snp} on {ch}, R2 {r2}%, P {p}. The earlier name was the first word of the trait and the stored stat was the mantissa of the p-value. The table's position column (headed cM) holds values that look like bp on an unstated assembly, so no position is added.")
nam('EXB019367','Plant height','Plant height','IAAV971','4B',31.4,'9.75e-37')
nam('EXB019370','Days to heading','Days to heading','RAC875_c9833_297','1A',5.6,'5.02e-8')
nam('EXB019374','Test weight','Test weight','SpringWheatNAM_tag_312652','1D',0.21,'1.26e-6')
nam('EXB019410','Grain yield','Grain yield','SpringWheatNAM_tag_65895','1B',4.31,'8.79e-8')
# ---- Not loci: text fragments or non-QTL tables
for i,why in [
 ('EXB079870',"Table 1 of Brinton et al. 2017 gives means of near-isogenic lines (TGW, yield, grain area, length, width by year), not QTL. The value read as a locus is a column of those means."),
 ('EXB079872',"A sentence of the Results ('per spikelet, the statistical significance is driven by...'), not a locus."),
 ('EXB079873',"A sentence of the Results about grain length of two NIL groups, not a locus."),
 ('EXB079874',"A sentence about transcripts per million in grain RNA-seq, not a locus."),
 ('EXB080011',"A text fragment ('2D gel electrophoresis ... 3 to 6 replicates') of a proteome-mapping paper, not a locus."),
 ('EXB083411',"A sentence about deletion lines and ALMT1 diagnostic markers (3BL), not a locus with its own table row."),
 ('EXB078829',"A sentence ('7 markers on 2B and 13 markers on chromosome 2D'), not a locus."),
 ('EXB078832',"A sentence ('8 markers on chromosome 5B, 13 markers each on...'), not a locus."),
 ('EXB070627',"A sentence about GBS markers in nine core parents, not a locus."),
 ('EXB038865',"Row of a review table of association-mapping studies (Table 2 of the review), not a locus."),
 ('EXB038867',"Row of a review table of association-mapping studies (Table 2 of the review), not a locus."),
 ('EXB072925',"A sentence of the group-5 physical-map paper ('28 loci on 5DS'), not a locus."),
 ('EXB074266',"A sentence about a 3.7 to 9.7 Mb Ae. tauschii region, not a QTL row."),
 ('EXB037935',"No table row matches the stored values; the name is a cut word of a sentence. Left unchanged."),
]:
    K(i,why+" Recommended for removal; left unchanged until the owner confirms.")
