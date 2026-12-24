from common import *
NEWCLS['Cereal cyst nematode resistance']=('#8a6d3b','Nematode')
# ---- Coleman et al. 2001 (Aust J Agric Res 52, AR01055) Table 3, Cranbrook/Halberd DH: trait, year, chromosome, LOD, Var (%)
def col(i,cls,tr,yr,ch,lod,var):
    D(i,name=f"{tr.split(' ')[0]} {yr} {ch}",marker='',cls=cls,trait=f'{tr} ({yr})',pve=var,stat=f'LOD {lod}',
      why=f"Table 3 row {tr}, {yr}, chromosome {ch}, LOD {lod}, variance explained {var}%. The paper names no marker for this QTL, so the name is the trait, year and chromosome. The earlier name was the trait abbreviation and the stored PVE was a DH-mean or h2 column.")
col('EXB056013','Days to anthesis','Anthesis','1998','2D',7.83,16.8)
col('EXB056041','Tiller number','Tillno (tiller number per plant)','1999','2B',5.63,17.9)
col('EXB056042','Grain yield','Yield','1999','3A',3.64,12.2)
col('EXB056046','Spike number per unit area','Ears (head density, no. per m2)','1999','2D',7.47,13.6)
# ---- Cereal cyst nematode GWAS (Singh et al. 2023, Mol Genet Genomics 298:579), Table 4, Blink model
D('EXB020435',name='AX_94923714',marker='AX_94923714',cls='Cereal cyst nematode resistance',trait='Cereal cyst nematode (Heterodera avenae) resistance',pve='',stat='P 2.78e-4',peak=571.811828,ref='RefSeq v1.0',grade='C',
  why="Table 4 row Blink, SNP AX_94923714 on 3B at 571,811,828 bp (IWGSC position of the 35K array), P 0.000277653, FDR-adjusted P 0.56598 (the stored PVE was this adjusted P, not a variance). The position is taken as IWGSC RefSeq v1.0. The paper reports no PVE for this model.")
# ---- Zn / P density in grain (Plant Soil 9483-2), Table 2
D('EXB083514',name='P3156.2-WMC59',marker='P3156.2, WMC59',cls='Grain zinc amount per grain',trait='Zn content per seed (ug/seed)',pve=4.6,stat='LOD 2.04',effect='0.05',
  why="Table 2 row Zn content (ug/seed), 1A, marker interval P3156.2-WMC59, LOD 2.04, R2 4.6%, additive effect 0.05. The earlier name was 'Zn' and the stored LOD repeated the R2.")
# ---- Sudan/Egypt/Morocco GWAS (J Crop Sci Biotechnol 24:361), Table 4
D('EXB071832',name='790664',marker='790664',cls='Grain yield',trait='Grain yield (Wadmadani, Sudan)',pve=9,stat='-log10(p) 4.93',
  why="Table 4 row Grain yield, Wadmadani (Sudan), marker 790664 on 2B at 521,339,263 bp, MAF 0.04, alleles G/T, -log10(p) 4.93, R2 0.09. The earlier name was the location and the stored values were swapped. The assembly of the bp position is not stated in the table, so no position is added.")
# ---- CBGG 2020 (Crop Breed Genet Genom 2:e200013) Table 4, WL1718 environment, rows continued
D('EXB019699',name='1B_542725487',marker='1B_542725487',cls='Thousand grain weight',trait='Thousand kernel weight',pve=3,stat='-log10(p) 4.77',effect='0.37',
  why="Table 4 row Thousand kernel weight, marker 1B_542725487 (542,725,487 bp), -log10(p) 4.77, effect 0.37 g, R2 0.03. The earlier name was the first word of the trait and the stored PVE was the -log10(p). The assembly of the bp position is not stated in the table, so no position is added.")
D('EXB019709',name='3B_705185712',marker='3B_705185712',cls='Days to heading',trait='Days to heading',pve=2,stat='-log10(p) 5.98',effect='0.39',
  why="Table 4 row Days to heading, marker 3B_705185712 (705,185,712 bp), -log10(p) 5.98, effect 0.39 Julian days, R2 0.02. The earlier name was the first word of the trait and the stored PVE was the -log10(p). The assembly of the bp position is not stated in the table, so no position is added.")
# ---- tin6 (Funct Integr Genomics 23:157): MutMap peak on 2DS, region 12 to 24 Mb, delineated to 2.1 Mb on the Jagger assembly
D('EXB074278',name='tin6',marker='',cls='Tiller number',trait='Tiller number (gene tin6)',pve='',stat='',
  why="The paper maps the tiller-number gene tin6 by MutMap to a peak between 12 and 24 Mb on 2DS and delineates a 2.1 Mb region with 22 candidate genes on the Jagger PGSBv2.0.50 assembly. The earlier name 'between' came from a sentence, the stored PVE and LOD were the Mb limits and the class 'Grain yield' was wrong. No position is added because the coordinates are on the Jagger assembly.")
K('EXB074279',"Second fragment ('peak') of the same MutMap sentence for gene tin6; the locus is carried by EXB074278. Recommended for removal; left unchanged until the owner confirms.")
for i,why in [
 ('EXB083322',"The record repeats a 6D position (92 cM) of a heat-stress QTL table whose row names are BIL families; no single row matches the stored values."),
 ('EXB080921',"A sentence about QTL explaining 5.6 % of variation in starch, not a locus row."),
 ('EXB083456',"A sentence ('MDA were 6.17 and 7.90 in the NIL 1A and NIL 1B'), not a locus."),
 ('EXB031140',"No row of Table 1 (ITMI mapping under controlled conditions) has the stored localization 6D with LOD 16 and R2 22.52."),
 ('EXB081782',"No row of the paper's tables has the stored values (chromosome 5A, 6.0 and 1.413)."),
 ('EXB081790',"A sentence on the 2B region from 59 to 61 cM, not a locus row."),
 ('EXB037960',"A sentence ('24 SNPs were on chromosome 4D'), not a locus."),
 ('EXB077580',"A row of the deletion-line table (fraction length), not a locus."),
 ('EXB076878',"A sentence on map length of chromosomes 2A, 4B and 7A, not a locus."),
 ('EXB081539',"A sentence on pairs of chromosomes ('6A and 6B'), not a locus."),
 ('EXB081591',"A sentence on pairs of chromosomes ('6A and 6B'), not a locus."),
 ('EXB083134',"A sentence ('12 significant MTAs on 6 chromosomes'), not a locus."),
 ('EXB080513',"A sentence of the group-5 physical-map paper ('28 on 5DS'), not a locus."),
 ('EXB080871',"A text fragment of an unrelated paragraph (gel and hybridization methods), not a locus."),
 ('EXB056315',"No table row matches the stored values (Mn, 4D, 8.8 and 42.0); the name is the element symbol only."),
 ('EXB036771',"No table row matches the stored values (4A, 32 and 30); the name is a cut word of a sentence."),
 ('EXB083035',"A cut word of a sentence ('at'), not a locus."),
 ('EXB083077',"A cut word of a sentence ('at'), not a locus."),
 ('EXB083076',"A cut word of a sentence ('chromosome'), not a locus."),
 ('EXB078750',"A sentence ('located within the first 25 Mb of 3AS, more than 75 Mb'), not a locus row."),
 ('EXB012843',"A sentence ('22 genes on 3A and 3B'), not a locus."),
 ('EXB063714',"A sentence ('11 loci within 6 cM' on 5A), not a locus."),
 ('EXB079978',"A sentence on spike traits per chromosome, not a locus."),
 ('EXB079979',"A sentence on spike traits per chromosome, not a locus."),
 ('EXB083366',"A sentence on markers per linkage group ('2 (on 7B) to 39 (on 4A)'), not a locus."),
 ('EXB074268',"A sentence on microsatellite markers resolved on 7D, not a locus."),
 ('EXB084523',"A sentence ('11 high-confidence genes' in a 864.819 kb interval on 2B), not a locus row."),
 ('EXB038086',"No row of the paper's tables has the stored value; the name is a cut word."),
 ('EXB036652',"The same cut sentence as in the sibling record of this paper; no table row matches the stored values."),
]:
    K(i,why+" Recommended for removal; left unchanged until the owner confirms.")
