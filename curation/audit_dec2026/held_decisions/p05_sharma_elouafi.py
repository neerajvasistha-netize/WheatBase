from common import *
# ---- Sharma et al. 2026 (Cereal Res / Agric Res 40003-026-01049-4): SNP markers flanking sugar QTL (Tables S3, S4, S6, S8 of the supplement). RefSeq v1.0 positions (Table S6 'IWGSC_v1').
S3={'qSUC.iiwbr.1B.2':('sucrose','E4',4.4,7.45,'1.56','195-230.43 cM'),'q.FRUC.iiwbr.2B':('fructose','E5,B_RF',2.74,5,'-0.93','0-25.26 cM'),
    'qSUC.iiwbr.4A':('sucrose','E5,B_RF',5.19,9,'-0.74','296.02-326.74 cM'),'qGLU.iiwbr.7A':('glucose','E4',2.7,5,'-1.08','165.46-186.08 cM'),
    'qGLU.iiwbr.7B.1':('glucose','E4',3.26,6,'1.18','0-19.12 cM')}
def sh(i,mk,bp,qtls,single=None,extra=''):
    kw=dict(name=mk,marker=mk)
    if single:
        t,env,lod,pve,eff,ci=S3[single]
        kw.update(trait=f'{single} ({t}, {env})',pve=pve,stat=f'LOD {lod}',effect=eff)
        txt=f"flanking marker of {single} ({t}; environments {env}; interval {ci}; LOD {lod}; PVE {pve}%; additive effect {eff})"
    else:
        kw.update(trait='flanking marker of '+qtls)
        txt=f"flanking marker shared by {qtls}, so no single LOD or PVE is assigned"
    if bp:
        kw.update(peak=round(bp/1e6,6),ref='RefSeq v1.0',grade='B')
        pos=f" Position {bp:,} bp from Table S8 (IWGSC RefSeq v1.0, as in Table S6); this is the marker, not the QTL interval."
    else:
        pos=" Table S8 gives no position (NA) for this marker, so none is assigned."
    D(i,why=f"SNP marker {mk}: {txt}. The earlier name 'locus' was a placeholder (Table S8 lists markers whose gene is NA)."+pos+extra,**kw)
sh('EXB076814','AX-94540417',431456792,None,'qSUC.iiwbr.1B.2',' It is also the right marker of the suggestive qGLU.iiwbr.1B.2 (Table S4).')
sh('EXB076819','AX-94387938',342647930,None,'qSUC.iiwbr.1B.2')
sh('EXB076826','AX-94505732',10021770,None,'q.FRUC.iiwbr.2B',' Table S6 gives 4,720,611 bp for this marker; Table S8, the table of this record, gives 10,021,770 bp.')
sh('EXB076829','AX-94422775',None,'q.FRUC.iiwbr.3A (fructose), qGLU.iiwbr.3A.1 (glucose) and q.FRUCT.iiwbr.3A (fructan)')
sh('EXB076835','AX-94649272',None,None,'qSUC.iiwbr.4A',' It is also the right marker of the suggestive q.FRUCT.iiwbr.4A (Table S4).')
sh('EXB076844','AX-94396672',None,'qWSC.iiwbr.5A.1, qWSC.iiwbr.5A.2 (water-soluble carbohydrates) and q.FRUCT.iiwbr.5A (fructan)')
sh('EXB076855','AX-94910468',628653326,None,'qGLU.iiwbr.7A')
sh('EXB076856','AX-95630164',598798331,None,'qGLU.iiwbr.7A')
sh('EXB076860','AX-94622061',664725434,None,'qGLU.iiwbr.7B.1')
sh('EXB076863','AX-94927175',527733361,'qGLU.iiwbr.7D (glucose) and qFRUC.iiwbr.7D (fructose), cluster C1')
sh('EXB076864','AX-94774504',58825708,'qSUC.iiwbr.7D (sucrose) and q.FRUCT.iiwbr.7D (fructan), cluster C3')
sh('EXB076866','AX-95685070',None,'qGLU.iiwbr.7D (glucose) and qFRUC.iiwbr.7D (fructose), cluster C1')
# ---- Elouafi and Nachit 2004 (TAG 108:401): the five records are SSR rows of the marker tables
for i in ['EXB076562','EXB076563','EXB076564','EXB076565','EXB076566']:
    K(i,"Not a locus. The values 11, 30, 46, 33 and 43 are the numbers of gwm primers (gwm11, gwm30, gwm46...) of the SSR tables (Tables 1 to 3 list amplified fragments and map coverage), not LOD or PVE, and the paper maps milling traits (test weight, thousand-kernel weight; its QTLs are in Table 5), not drought tolerance. Recommended for removal; left unchanged until the owner confirms.")
