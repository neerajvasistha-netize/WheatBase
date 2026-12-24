from common import *
# ---- El Gataa et al. 2022 (Plants 11:2705) GWAS, Sidi Al-Aidi rainfed Table 2 / Merchouch Table 4.
NEWCLS['Leaf 3 width']=('#5d9b6e','Agronomic')
# 2D Ex_c14755_1362 and 3A IACX6092 (biomass rows of Table 2)
for i,cl in (('EXB081081','Biomass and straw yield'),('EXB081205','Biomass and straw yield')):
    D(i,name='Ex_c14755_1362',marker='Ex_c14755_1362',trait='Biomass (kg), rainfed, Sidi Al-Aidi',cls=cl,pve='',stat='-log10(p) 4.17',effect='0.07',peak=20.76948,ref='RefSeq v1.0',grade='C',
      why="Table 2 (rainfed, Sidi Al-Aidi) lists Biomass, marker Ex_c14755_1362, chromosome 2D, 20,769,480 bp, marker effect 0.07, R2 0.1, -log10(p) 4.17. The value 4.17 stored as PVE was the -log10(p); R2 is printed as 0.1 without saying whether it is a proportion, so PVE is left blank. The bp position is kept as printed and is taken as RefSeq v1.0, the same assembly as the other rows of this table (for example BobWhite_c2988_493 at 33,839,742 bp).")
for i,cl in (('EXB081091','Biomass and straw yield'),('EXB081215','Biomass and straw yield')):
    D(i,name='IACX6092',marker='IACX6092',trait='Biomass (kg), rainfed, Sidi Al-Aidi',cls=cl,pve='',stat='-log10(p) 3.02',effect='-0.16',peak=519.20759,ref='RefSeq v1.0',grade='C',
      why="Table 2 (rainfed, Sidi Al-Aidi) lists two further biomass markers on 3A with -log10(p) 3.02: BS00071948_51 (already a record of its own) and IACX6092 at 519,207,590 bp (marker effect -0.16, R2 0.08). This record is the second one. The value 3.02 stored as PVE was the -log10(p); R2 is printed as 0.08 without saying whether it is a proportion, so PVE is left blank. The bp position is taken as RefSeq v1.0, as for the other rows of the table.")
for i in ('EXB081202','EXB081326'):
    K(i,"Not a locus. 'recorded' with 6.0 comes from a sentence of the Results text (MTAs 'recorded' under rainfed conditions); no row of Tables 2 to 4 gives chromosome 5B with a value of 6.0. Recommended for removal; left unchanged until the owner confirms.")
K('EXB081203',"Duplicate of the grain-yield marker BobWhite_c2988_493 (EXB081108): 'chromosome 2B with -log10(p) = 3.81' is a sentence of the Results text, not a table row. Recommended for removal; left unchanged until the owner confirms.")
# ---- Spielmeyer et al. 2007 TAG 115:59, Table 3 (Chuan-Mai18 x Vigour18). All rows on 6AS at NW3106; variance column is the PVE.
def sp(i,trait,cls,trial,lr,var,eff,old):
    D(i,name='NW3106',marker='NW3106',trait=f'{trait} ({trial})',cls=cls,pve=var,stat=f'LR {lr}',effect=eff,
      why=f"Table 3 row {trait}, {trial}, chromosome 6AS, nearest marker NW3106, likelihood ratio {lr}, variance {var}%, additive effect {eff}. The earlier name was the first word of the trait or trial and the class Plant height was applied to every row"+(f"; the stored PVE {old} was the additive effect" if old else '')+'.')
sp('EXB084034','Leaf 3 width (mm)','Leaf 3 width','Tray 2004',30,9,'0.3',None)
sp('EXB084036','Leaf 3 width (mm)','Leaf 3 width','Tray 2005',56,14,'0.27',None)
sp('EXB084038','Leaf 3 width (mm)','Leaf 3 width','Field 2005',15,6,'0.22',None)
sp('EXB084039','Coleoptile length (mm)','Coleoptile length','Tray 2004',22,7,'3.5','3.5')
sp('EXB084041','Coleoptile length (mm)','Coleoptile length','Tray 2005',35,8,'3.9','3.9')
sp('EXB084043','Plant height','Plant height','Griffith 2005',31,16,'53','53')
sp('EXB084045','Plant height','Plant height','Gundi 2005',20,11,'72','72')
