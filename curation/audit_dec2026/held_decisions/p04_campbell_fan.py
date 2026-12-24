from common import *
# ---- Campbell et al. 2001 Crop Sci 41:1275, Table 1 (soft x hard wheat RIL). Matched on chromosome, R2 and LOD of the trait mean.
NEWCLS['Bread mixing time']=('#b07a3c','Quality')
NEWCLS['Mixograph tolerance']=('#a3693a','Quality')
def cam(i,trait,cls,chr_,mk,lod,r2,env,old=None):
    D(i,name=mk,marker=mk,trait=trait,cls=cls,pve=r2,stat=f'LOD {lod}',
      why=f"Table 1 row {trait}, linkage group {chr_}, marker {mk}, LOD for the trait mean {lod}, R2 for the trait mean {r2}% (within environments {env}). The earlier name was the first word of the trait name"+(f" and the stored LOD {old} was not the table LOD" if old else '')+'.')
cam('EXB030779','Flour protein','Flour protein content','1A-1','abc156b',3.0,15,'13,0,9,14,6,13')
cam('EXB030783','Bread mixing time','Bread mixing time','1B','ksuF43c',2.6,13,'11,14')
cam('EXB030784','Mixograph tolerance','Mixograph tolerance','1A-1','mwg938a',2.8,14,'11,0,18,11')
cam('EXB030785','Cookie top grain','Cookie top grain','3B','cdo718',2.2,11,'8,4','11.0')
cam('EXB030786','Loaf volume','Bread loaf volume','2B-1','Pkaba1c',2.3,12,'11,9','12.0')
K('EXB030788',"No row of Table 1 gives a QTL on chromosome 2B with LOD 5.0 and R2 6; 'type' and the trait text ('higher protein than NY18...') come from a sentence of the Results. Not a locus as stored. Recommended for removal; left unchanged until the owner confirms.")
# ---- Fan et al. 2026 (Front Plant Sci 1847734): six overlapping QTL regions named only in the Results text (lead SNPs are in supplementary tables not available)
def fan(i,ch,iv,idx,full):
    D(i,name=f'{idx} {ch}:{iv} Mb',trait=f'{idx} ({full})',
      why=f"The Results (section 3.9) report an overlapping QTL region for STI_GR and STI_MEAN at {ch}:{iv} Mb. The source names no QTL and the lead SNP is only in supplementary tables, so the stray name 'locus' is replaced by the trait index and the reported region. No position is added: the paper does not state the assembly of the GWAS positions.")
fan('EXB088778','2A','347.90-380.85','STI_GR','salt tolerance index for germination rate')
fan('EXB088779','2A','347.90-380.85','STI_MEAN','composite salt tolerance index')
fan('EXB088780','2B','15.72-17.25','STI_GR','salt tolerance index for germination rate')
fan('EXB088781','2B','15.72-17.25','STI_MEAN','composite salt tolerance index')
fan('EXB088782','6A','83.85-93.51','STI_GR','salt tolerance index for germination rate')
fan('EXB088783','6A','83.85-93.51','STI_MEAN','composite salt tolerance index')
