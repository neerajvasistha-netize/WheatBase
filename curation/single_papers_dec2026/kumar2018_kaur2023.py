"""Owner-supplied PDFs (10 Dec 2026):
Kumar J et al. 2018 Euphytica 214:219 (doi 10.1007/s10681-018-2284-2): Table 3 (33 mvLMM multi-trait MTAs) and Table 4 (8 most
important MTAs), one record per marker per trait of the combination; DArTseq SNP IDs placed from the atlas marker table (DArT tag
BLAST / consensus map 4.0 alignment); a position on another chromosome than the paper's is not used; unmapped (UM) markers take the
chromosome of their alignment. Kaur H et al. 2023 Mol Biol Rep (doi 10.1007/s11033-023-08800-y): Table 2 (combined-environment
MTAs for GFeC, GZnC, yield) with Table 3 stability notes; markers are internal IDs (M####) with cM positions only, so grade D."""
import json,gzip,os,sys
P='/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'; sys.path.insert(0,P); cwd=os.getcwd(); os.chdir(P); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
M=json.load(gzip.open('/home/claude/wheatnhr-atlas/data/markerpos_all.json.gz','rt'))
TR={'GYPP':('grain yield per plot','Yield and yield components'),'GNPS':('grain number per spike','Yield and yield components'),'TGW':('thousand grain weight','Yield and yield components'),
    'TNPP':('tiller number per plant','Tillering and plant architecture'),'GPC':('grain protein content','Grain protein content'),'GFeC':('grain iron content','Grain iron (Fe)'),
    'GZnC':('grain zinc content','Grain zinc (Zn)'),'GBCC':('grain beta-carotene content','Grain colour and pigments'),'Yield':('grain yield','Yield and yield components')}
reps=[]
def place(rec,sid,ch):
    L=[x for x in M.get(sid,[]) if x[2]=='RefSeq v1.0']
    if ch!='UM': L=[x for x in L if x[0]==ch]
    chs={x[0] for x in L}
    if not L or len(chs)>1: return False
    x=L[0]; rec['chr']=x[0]; rec['peak']=x[1]; rec['ref']='RefSeq v1.0'
    res=R.L.lift(x[0],x[1],x[1],R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
    if 'start' in res: o['peak']=res['start']
    rec['asm']={'RefSeq v1.0':{'chr':x[0],'flag':'as_reported','peak':x[1]},'RefSeq v2.1':o}
    rec['note']+=f" Placed from the atlas marker table (DArTseq {sid}; {x[3]})"+(" ; the paper gives the marker as unmapped (UM), chromosome from the alignment." if ch=='UM' else ".")
    return True
T3=[('Powerkheda (2013-14)','GYPP/GNPS/TGW/GZnC',[('M10256','1138343','UM','UM','1.42E-03'),('M5415','978845','6B','60.43','1.50E-03'),('M5016','1093566','3B','94.94','1.50E-03')]),
 ('Powerkheda (2013-14)','GNPS/TGW/GZnC',[('M13584','1062637','2B','95.62','1.30E-03'),('M351','980758','3A','226.1','1.98E-03')]),
 ('Powerkheda (2013-14)','TGW/GBCC/GZnC',[('M15649','1009430','UM','UM','6.49E-04'),('M11982','1084107','6B','67.32','7.30E-04')]),
 ('Meerut (2014-15)','TNPP/GYPP/GNPS',[('M11281','1139497','5D','247.21','1.84E-03'),('M11637','1116608','6B','88.27','3.50E-04'),('M11833','1055031','UM','UM','1.05E-04'),('M12137','1094422','2B','174.97','5.73E-04'),('M13595','1026516','UM','UM','1.22E-03'),('M14642','1188947','1B','18.27','7.74E-04'),('M14899','1068875','3B','23.96','1.59E-04'),('M3882','1126196','2B','132.6','6.50E-04'),('M4208','987806','5B','56.46','9.74E-04'),('M6254','1003907','UM','UM','2.78E-04'),('M7061','3034003','UM','UM','7.10E-05')]),
 ('Meerut (2014-15)','GYPP/GNPS/TGW/GPC/GBCC/GZnC',[('M5558','1079853','UM','UM','9.01E-04')]),
 ('Meerut (2014-15)','GNPS/TGW/GPC/GBCC/GZnC',[('M11941','1107464','3B','116.09','1.92E-03'),('M12005','996862','UM','UM','1.85E-03'),('M14642','1188947','1B','18.27','1.06E-03')]),
 ('Meerut (2014-15)','TGW/GPC/GBCC/GZnC',[('M11941','1107464','3B','116.09','7.62E-04'),('M12005','996862','UM','UM','9.15E-04'),('M15741','1109943','6A','189.77','1.16E-03')]),
 ('Meerut (2014-15)','GPC/GBCC/GFeC/GZnC',[('M10312','1203021','2B','148.07','1.62E-03'),('M11941','1107464','3B','116.09','1.05E-03'),('M12005','996862','UM','UM','1.79E-03'),('M13996','1228227','6A','46.4','1.79E-03'),('M15741','1109943','6A','189.77','5.21E-04'),('M184','1206653','7A','285.84','3.36E-04'),('M2678','1211630','7D','51.51','4.77E-04'),('M9672','1092948','UM','UM','1.46E-04')])]
T4=[('GYPP','M15616','1080778','3D','280.77','0.004','SLST','Gupta et al. (2007)'),('GYPP','M14494','1694762','6B','65.03','0.01','SLST and MLMM','Marza et al. (2006)'),
 ('GPC/GFeC','M3205','1126883','5B','256.49','0.01','MLMM and MTMM','Tadesse et al. (2015)'),('GPC/GFeC','M802','1001832','5A','167.78','0.02','MLMM and MTMM','Wang et al. (2012)'),
 ('GPC/GFeC','M10371','1001902','5B','55.28','0.04','MLMM and MTMM','Tadesse et al. (2015)'),('GPC/GFeC','M1673','1012837','5B','55.76','0.02','MLMM and MTMM','Tadesse et al. (2015)'),
 ('GPC/GFeC','M4208','987806','5B','56.46','0.01','MLMM and MTMM','Tadesse et al. (2015)'),('GPC/GFeC','M15816','1135339','1B','142.36','0.01','MLMM and MTMM','novel')]
def add(src,name,mk,ch,trait,stat,ev,note,sid):
    full,dis=TR[trait]
    rec={"id":f"SX-KJ{len(reps)+1:04d}","name":name,"cls":"MTA","disease":dis,"chr":ch if ch!='UM' else '',"start":None,"end":None,"peak":None,"ref":"RefSeq v1.0","marker":mk,"pve":"","stat":stat,
         "source":src,"grade":"B","curation":"owner-supplied PDF, Dec 2026","evidence":ev,"note":note}
    if not (sid and place(rec,sid,ch)):
        rec['grade']='D'; rec['note']+=" No physical position (marker without a known position on the stated chromosome); awaiting in silico placement."
    if rec['chr']: reps.append(rec)
for env,combo,rows in T3:
    for m,sid,ch,cm,p in rows:
        for t in combo.split('/'):
            add('SX_KUMARJ2018',f"{m} ({sid})",f"{m} / DArTseq {sid}",ch,t,f"P {p}",f"{TR[t][0]} ({t}); multi-trait MTA for {combo} (mvLMM); {env}",
                f"Multi-trait MTA for {combo} detected with mvLMM in the spring wheat reference set of 246 genotypes (Kumar et al. 2018, Table 3), {env}; one record per trait of the combination. DArT consensus map position {ch} {cm} cM; P {p}.",sid)
for combo,m,sid,ch,cm,bp,meth,ref in T4:
    for t in combo.split('/'):
        add('SX_KUMARJ2018',f"{m} ({sid})",f"{m} / DArTseq {sid}",ch,t,f"Bonferroni P {bp}",f"{TR[t][0]} ({t}); most important MTA for {combo} ({meth})",
            f"One of the most important MTAs for {combo} recommended for marker-assisted selection by Kumar et al. (2018, Table 4); detected by {meth}; DArT consensus map {ch} {cm} cM; Bonferroni-corrected P {bp}; earlier report: {ref}.",sid)
STABLE={'M5222':'detected in E1, E2 and the combined environment (stable)','M8503':'detected in E1, E2, E3 and the combined environment (stable)','M2294':'stable in E1, E2, E3 and CE','M7917':'stable in E1, E2, E3 and CE','M3736':'stable in E1, E2, E3 and CE','M3129':'stable in E1, E2, E3 and CE','M7827':'pleiotropic for GFeC and GZnC','M9429':'pleiotropic for GFeC and GZnC'}
K2=[('GFeC',x) for x in [('M1286','1B','86','4.45E-04'),('M1285','1B','103','2.89E-04'),('M1865','2A','08','8.03E-04'),('M1772','2A','17','4.16E-04'),('M2139','2A','90','3.31E-04'),('M2315','2A','114','4.44E-04'),('M2916','2B','49','4.15E-04'),('M3086','2B','76','5.17E-04'),('M3126','2B','87','8.42E-04'),('M2448','2B','108','8.94E-04'),('M5222','3B','55','1.42E-05'),('M5346','3D','96','4.45E-04'),('M6605','5A','49','6.24E-04'),('M6601','5A','49','9.89E-04'),('M6497','5A','92','4.14E-04'),('M7206','5B','03','4.08E-04'),('M7827','5D','25','3.98E-05'),('M7987','6A','76','2.47E-07'),('M7959','6A','79','9.64E-04'),('M9140','6B','09','1.74E-04'),('M8658','6B','56','1.58E-07'),('M9429','6D','46','1.95E-04'),('M9986','7A','41','2.60E-07'),('M10645','7D','135','2.25E-04')]]+\
   [('GZnC',x) for x in [('M985','1B','100','1.19E-04'),('M2360','2B','75','1.89E-09'),('M2777','2B','86','1.73E-08'),('M3149','2B','75','7.36E-04'),('M3995','3A','41','7.47E-04'),('M3860','3A','62','2.23E-04'),('M4896','3B','24','6.84E-08'),('M4452','3B','49','7.76E-04'),('M7827','5D','25','9.74E-04'),('M8503','6A','85','4.42E-11'),('M9407','6D','47','9.75E-04'),('M10450','7B','82','6.87E-04')]]+\
   [('Yield',x) for x in [('M2294','2A','104','3.88E-04'),('M3129','2B','100','5.71E-04'),('M3736','2D','147','4.78E-04'),('M7333','5B','15','8.41E-04'),('M7917','6A','07','4.68E-04'),('M8938','6B','04','8.14E-04'),('M9273','6D','46','6.26E-04')]]
for t,(m,ch,cm,p) in K2:
    s=STABLE.get(m,'')
    add('SX_KAURH2023',m,m,ch,t,f"P {p}",f"{TR[t][0]} ({t}); combined environments (E1+E2+E3), BLINK"+(f"; {s}" if s else ""),
        f"MTA for {TR[t][0]} ({t}) in 161 wheat-Aegilops substitution and addition lines (DArTseq, 10,825 SNPs; BLINK), combined data of three environments (Kaur et al. 2023, Table 2). Consensus map position {ch} {cm} cM; P {p}."+(f" {s[0].upper()+s[1:]} (Table 3)." if s else ""),None)
src={"SX_KUMARJ2018":{"citation":"Kumar J, Saripalli G, Gahlaut V, Goel N, Meher PK, Mishra KK, Mishra PC, Sehgal D, Vikram P, Sansaloni C, Singh S, Sharma PK, Gupta PK (2018) Genetics of Fe, Zn, β-carotene, GPC and yield traits in bread wheat (Triticum aestivum L.) using multi-locus and multi-traits GWAS. Euphytica 214:219. https://doi.org/10.1007/s10681-018-2284-2","url":"https://doi.org/10.1007/s10681-018-2284-2","short":"Kumar et al. (2018)"},
     "SX_KAURH2023":{"citation":"Kaur H, Sharma P, Kumar J, Singh VK, Vasistha NK, Gahlaut V, Tyagi V, Verma SK, Singh S, Dhaliwal HS, Sheikh I (2023) Genetic analysis of iron, zinc and grain yield in wheat-Aegilops derivatives using multi-locus GWAS. Molecular Biology Reports. https://doi.org/10.1007/s11033-023-08800-y","url":"https://doi.org/10.1007/s11033-023-08800-y","short":"Kaur et al. (2023)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx27.json','w'),ensure_ascii=False,separators=(',',':'))
import collections
print(len(reps),collections.Counter((r['source'],r['grade']) for r in reps),collections.Counter(r['disease'] for r in reps))
