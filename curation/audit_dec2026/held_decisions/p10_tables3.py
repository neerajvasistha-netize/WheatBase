from common import *
NEWCLS['Hessian fly resistance']=('#9a6b2f','Insect')
# ---- Kato et al. 2001 (AC Domain x Haruyutaka DH lines), Table 1, seed dormancy; the same paper is loaded under two source keys
def kat(ids,trial,lod,r2,w):
    for i in ids:
        D(i,name='Xcdo795/Xpsr115',marker='Xcdo795/Xpsr115',cls='Seed dormancy',trait=f'Seed dormancy ({trial})',pve=r2,stat=f'LOD {lod}',effect=w,
          why=f"Table 1 row {trial}, 4AL, marker interval Xcdo795/Xpsr115, LOD {lod}, r2 {r2}%, weight (additive effect on arc-sine germination rate) {w}. The earlier name was the trial label and the stored PVE was the weight. The same paper is loaded under two source keys (EX_0969... and EX_KATO_ET_AL_2001...); both copies are corrected the same way.")
kat(['EXB076611','EXB080043'],'Field',22.2,77.2,'33.7')
kat(['EXB076613','EXB080045'],'Glasshouse',14.8,70.8,'26.2')
kat(['EXB076616','EXB080048'],'Growth chamber',6.8,33.0,'17.9')
# ---- Hessian fly resistance, Overland x Overley (TAG 134:3951, Table 1, 'Mean' rows)
D('EXB030792',name='QHf.hwwg-3B',marker='GBS2765-GBS2645',cls='Hessian fly resistance',trait='Hessian fly resistance (mean of three greenhouse experiments)',pve=46.7,stat='LOD 38.4',effect='18.6',
  why="Table 1 row QHf.hwwg-3B, mean, 3B at 0.4 cM (interval 0-8.3 cM), flanking markers GBS2765-GBS2645, LOD 38.4, additive 18.6, R2 46.7%. The earlier name was the word 'Mean' and the class was an umbrella.")
D('EXB030796',name='QHf.hwwg-7A',marker='GBS3033-GBS622',cls='Hessian fly resistance',trait='Hessian fly resistance (mean of three greenhouse experiments)',pve=14.5,stat='LOD 17.1',effect='10.4',
  why="Table 1 row QHf.hwwg-7A, mean, 7A at 58.2 cM (interval 54.6-58.8 cM), flanking markers GBS3033-GBS622, LOD 17.1, additive 10.4, R2 14.5%. The earlier name was the word 'Mean' and the class was an umbrella.")
# ---- Gene 910:148277 (2024), gene dv4 on 7DS fine-mapped between Dv-7D-4 and TC82712 (IWGSC RefSeq v1.0)
D('EXB074241',name='dv4',marker='Dv-7D-4, TC82712',cls='Leaf colour',trait='Leaf colour (gene dv4)',pve='',stat='',start=15.32,end=16.78,ref='RefSeq v1.0',grade='B',
  why="The paper fine-maps the leaf-colour gene dv4 to a 1.46 Mb interval on 7DS, between the markers Dv-7D-4 (15.32 Mb) and TC82712 (16.78 Mb) of IWGSC RefSeq v1.0 (Fig. 1C). The earlier name 'Their' came from a sentence and the stored PVE and LOD were the Mb positions of the markers.")
K('EXB074240',"The earlier, wider interval (13.95 to 16.78 Mb on 7DS) for the same gene dv4, which was then narrowed to 15.32 to 16.78 Mb (EXB074241); not a separate locus. Recommended for removal; left unchanged until the owner confirms.")
for i,why in [
 ('EXB084304',"Table 7 of the paper gives mean values of NIL groups (Avalon and Cadenza lines), not QTL. The value read as a locus is a column of NIL means."),
 ('EXB084315',"Table 7 of the paper gives mean values of NIL groups (Avalon and Cadenza lines), not QTL. The value read as a locus is a column of NIL means."),
 ('EXB083806',"A sentence about linkage groups ('except for Chr. 7D'), not a locus."),
 ('EXB083786',"A sentence of the Results, not a locus."),
 ('EXB063713',"A sentence about marker pairs in LD on chromosome 2B, not a locus."),
 ('EXB075288',"A sentence about 3 SSRs spanning 8.7 cM on chromosome 2A, not a locus."),
 ('EXB072923',"A sentence about RGA clones mapped 10 to 16 cM apart, not a locus."),
 ('EXB072924',"A sentence about RGA clones, not a locus."),
 ('EXB080796',"A row or sentence of the physical-mapping table of SSR markers, not a locus."),
 ('EXB084252',"A sentence giving the physical position of the gene TaWUSCHELL-1B (53.3 Mb), a candidate gene, not a QTL row."),
]:
    K(i,why+" Recommended for removal; left unchanged until the owner confirms.")
