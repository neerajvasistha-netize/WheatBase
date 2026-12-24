from common import *
NEWCLS['Aluminium concentration']=('#6f7d8c','Abiotic')
NEWCLS['Coleoptile spiralling']=('#7a9a3c','Agronomic')
# ---- Suenaga et al. 2005 (Genome 48:65), Table 3, Fukuho-komugi x Oligoculm DH
D('EXB083836',name='Xpsp2999',marker='Xpsp2999',stat='LR 113.4',pve=62.9,effect='1.41',
  why="Table 3 row Spike number per plant, greenhouse, 1AS, closest SSR Xpsp2999, likelihood ratio 113.40, R2 62.9/60.5 % (two data sets), additive effect 1.41 (spike number decreased by 'Oligoculm'). The earlier name was the environment label 'Greenhouse' and the stored PVE was the additive effect.")
# ---- Farokhzadeh et al. 2020 (Crop Pasture Sci, CP19511), Table 4, SeriM82 x Babax
D('EXB056089',name='1D-wPt-7946 \u2013 1D-acc/ctc-1',marker='1D-wPt-7946, 1D-acc/ctc-1',cls='Aluminium concentration',trait='Al concentration under aluminium stress',pve=0.52,stat='',effect='0.03',
  why="Table 4 row for Al concentration, marker interval 1D-wPt-7946 to 1D-acc/ctc-1 at 19.40 cM, additive effect 0.03, H2(A) 0.52 %. The earlier name was the element symbol, the stored LOD repeated the 19.4 cM position and the stored P value was the additive effect.")
# ---- Rebetzke 2007 (TAG 114:1173), coleoptile growth, Table 5
D('EXB078744',name='fba363',marker='fba363',cls='Coleoptile spiralling',trait='Coleoptile spiralling',pve=17.3,stat='',effect='-0.2',
  why="Table 5 row for coleoptile spiralling on 4BS: marker fba363 at 35.2 cM (support interval 34.2 to 37.0 cM), additive effect -0.2, 17.3 % of the additive genetic variance (the row carries a significance star only, so the stored P value 0.01 is removed). The earlier name was the first word of the trait, the class was Pre-harvest sprouting resistance, and the stored PVE was the cM position.")
# ---- Owner's own QTL-table records (workbook Sheet2): name replaced by the marker already stored in the record
D('SH-0010',name='Xgwm369',why="The name 'Partial' was the first word of the trait text; the record's own marker field gives Xgwm369 on 7A. Nothing else changed.")
D('SH-0526',name='XeAGTmCGA8',marker='XeAGTmCGA8',why="The name 'Tiritea' was the cultivar name; the owner's table row gives the AFLP marker XeAGTmCGA8 on 7D (Tiritea is the resistance source). Other values left as entered.")
K('SH-0243',"'Pal' is the candidate gene (phenylalanine ammonia-lyase) of Faris et al. 1999, a true locus name; the record is correct as entered.")
K('EXB063343',"'Psy' is a genuine marker (phytoene synthase gene) from the supplementary MTA table of Bordes et al. 2013; the table gives only a genetic position (48 cM) and no statistics.")
for i,why in [
 ('EXB081014',"A cut word of a sentence ('and'); the paper (Liaqat et al. 2026) is not on the Mac or Drive as text I could match to a row."),
 ('EXB080961',"The paper (S1875-2780(09), Chinese journal) is not on the Mac or Drive, so the true locus cannot be recovered."),
 ('EXB079823',"Preprint 10.1101/2020.02.14.947846 is not on the Mac or Drive; the name 'alleles' is a cut word."),
 ('EXB079824',"Preprint 10.1101/2020.02.14.947846 is not on the Mac or Drive; the name 'Red' is a cut word."),
 ('EXB020365',"A cut word ('yes'); no row of the Laido 2014 tables matches the stored values."),
 ('EXB083816',"A cut word ('located') from a sentence of Nilsen et al. 2017 about the SSt1 locus, not a locus row."),
 ('EXB084853',"A cut word ('Quality'); the Mir Drikvand 2018 table rows could not be matched."),
 ('EXB074256',"A cut word ('smaller') from preprint rs-2903564; the paper is not on the Mac or Drive."),
 ('EXB074254',"A cut word ('chromosome') from preprint rs-2903564; the paper is not on the Mac or Drive."),
 ('EXB084911',"Preprint rs-4494648 (Ma et al. 2025) is not on the Mac or Drive; 'Qtkw' is the QTL prefix only, the full name cannot be recovered."),
 ('EXB074215',"A cut word ('chromosome') from preprint rs-663227; the paper is not on the Mac or Drive."),
 ('EXB071041',"Preprint rs-7577963 is not on the Mac or Drive; 'Pollen' is a trait word."),
 ('EXB083212',"Preprint rs-1600193 is not on the Mac or Drive; 'Qp' is a QTL prefix only."),
 ('EXB083213',"Preprint rs-1600193 is not on the Mac or Drive; 'Qp' is a QTL prefix only."),
 ('EXB083214',"Preprint rs-1600193 is not on the Mac or Drive; 'Qp' is a QTL prefix only."),
 ('EXB083215',"Preprint rs-1600193 is not on the Mac or Drive; 'Qp' is a QTL prefix only."),
 ('EXB080850',"The paper (Can J Plant Sci 2009, CJPS09076) is not on the Mac or Drive; 'Total' is a table label."),
 ('WB25-01003',"'Br' is the brittle-rachis gene symbol of Peleg et al. 2011 (single gene mapped to 2A on a genetic map only); the record is correct as entered."),
]:
    K(i,why+" Left unchanged.")
for i in ['EXB019063','EXB019067','EXB019073','EXB019079','EXB019082']:
    K(i,"PLOS ONE 0170941 is not on the Mac or Drive and its web copy could not be fetched (rate limit); names Pasta, Pigment and Semolina are trait words, so the true QTL names cannot be recovered. Left unchanged.")
for i in ['EXB079907','EXB079908','EXB079909','EXB079910','EXB079911']:
    K(i,"Zhai et al. 2016 (Frontiers in Plant Science), Table S2 lists synteny of each QTL region with rice and Brachypodium; the stored PVE and LOD (e.g. 18.01 and 26.58) are rice and Brachypodium Mb coordinates, not QTL statistics. Recommended for removal; the paper's Table 4 lists the real stable QTL regions. Left unchanged until the owner confirms.")
