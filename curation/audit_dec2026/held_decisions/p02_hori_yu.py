from common import *
# ---- Hori et al. 2007 Breed Sci 57:39, Table 3 (diploid wheat RIL KT3-5 x KT1-1). Matched on chromosome and trait; LOD, variance and effect columns had been shifted.
NEWCLS['Culm length']=('#6f8f3d','Agronomic')
NEWCLS['Awn length']=('#a8883a','Spike')
NEWCLS['Glume length']=('#9a7d45','Spike')
def hori(i,trait,cls,iv,pos,lod,var,eff,old):
    D(i,name=iv,marker=iv,trait=trait,cls=cls,pve=var,stat=f'LOD {lod}',effect=eff,
      why=f"Table 3 row '{trait}', marker interval {iv}, peak {pos} cM from the left marker, LOD {lod}, explained variance {var}%, additive effect {eff} (KT1-1 allele). The earlier name was the first word of the trait name and the LOD and variance columns were shifted ({old}).")
hori('EXB031285','Culm length (cm)','Culm length','t08866-t10006','0.6',2.7,7.6,'-11.6','LOD 7.6 and PVE 11.6 were the variance and the effect')
hori('EXB031288','Ear length (cm)','Spike length','t06868-JIP','16.1',3.0,13.2,'1.8','LOD 16.1 was the position and PVE 1.8 the effect')
hori('EXB031290','Number of spikelets / spike','Spikelet number per spike','t06868-JIP','13.2',10.1,50.0,'9.0','LOD 13.2 was the position and PVE 9.0 the effect')
hori('EXB031296','Awn length (cm)','Awn length','t04121-psr901','0.2',3.9,12.6,'-1.7','PVE 1.7 was the effect')
hori('EXB031299','Glume length (mm)','Glume length','wec57-t06868','7.9',4.2,17.6,'-0.1','LOD 7.9 was the position')
hori('EXB031303','Heading date (day)','Days to heading','t06868-JIP','11.5',21.5,68.2,'27.6','LOD 11.5 was the position and PVE 27.6 the effect')
hori('EXB031304','Seed dormancy at 0 week (%)','Seed dormancy','bcd454-wec80','0.0',3.2,9.2,'-7.1','PVE 7.1 was the effect')
hori('EXB031307','Seed dormancy after 3 weeks (%)','Seed dormancy','t00958-bcd256a','0.1',5.0,16.9,'-19.6','PVE 19.6 was the effect')
# ---- Faris et al. 2000 (Genetics) physical mapping of group-5 long arms: no QTL or trait locus
for i in ['EXB072926','EXB072927','EXB072928','EXB072929','EXB072930','EXB072931','EXB072933']:
    K(i,"Not a locus. The source maps RFLP clones to deletion intervals of group 5 chromosomes (Tables 1 and 2 list clone libraries and probes, with no QTL or trait gene); the name, class, PVE and LOD were text fragments. Recommended for removal; left unchanged until the owner confirms.")
# ---- Yu et al. 2017 Mol Breed 37:105, Table 3 (30481 x CN16). The class 'Stripe rust' was copied to rows for other traits.
def yu(i,qtl,trait,cls,iv,env,pos,lod,pve,eff,old):
    D(i,name=qtl,marker=iv,trait=f'{trait} ({env})',cls=cls,pve=pve,stat=f'LOD {lod}',effect=eff,
      why=f"Table 3 row {qtl}, {trait}, environment {env}, peak {pos} cM, flanking markers {iv}, LOD {lod}, PVE {pve}%, additive effect {eff}. The earlier name was the first word of the trait column, the class Stripe rust belonged to another row, and {old}.")
yu('EXB038838','QLc.swust-4B.2','Leaf color','Leaf colour','Kukri_rep_c104751_388 – BS00040305_51','All','24',14.1,35.3,'2.2','the LOD and PVE columns had taken the position and the effect')
yu('EXB038843','QHt.swust-4B.2','Plant height (cm)','Plant height','Kukri_rep_c104751_388 – BS00040305_51','All','22',8.0,28.4,'4.1','the LOD and PVE columns had taken the position and the effect')
yu('EXB038844','QHt.swust-4B.2','Plant height (cm)','Plant height','Kukri_rep_c104751_388 – BS00040305_51','2014','23',7.4,20.4,'3.5','the LOD and PVE columns had taken the position and the effect')
yu('EXB038848','Qsed.swust-1A.1','Sedimentation volume (mm)','Sedimentation value','Kukri_rep_c102231_265 – TA001286-0611-w','All','46',15.4,38.1,'-6.2','PVE had taken the LOD')
yu('EXB038849','Qsed.swust-1A.1','Sedimentation volume (mm)','Sedimentation value','BS00082567_51 – Excalibur_c35316_154','2014','47',19.2,38.7,'-7.9','PVE had taken the LOD')
yu('EXB038851','QSed.swust-1D.1','Sedimentation volume (mm)','Sedimentation value','RAC875_c29598_336 – Kukri_c44392_88','2015','19',4.5,11.2,'3.6','the LOD and PVE columns had taken the position and the effect')
yu('EXB038852','QSed.swust-1D.1','Sedimentation volume (mm)','Sedimentation value','RAC875_c29598_336 – Kukri_c44392_88','All','19',6.4,12.3,'3.7','the LOD and PVE columns had taken the position and the effect')
