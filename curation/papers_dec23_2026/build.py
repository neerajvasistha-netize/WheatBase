"""Twelve papers supplied by the owner on 23 Dec 2026 (see README.md). One run adds the new records (web/seed_sx30.json),
corrects/enriches the existing records of the papers already in the atlas, adds the new trait classes to web/index.html,
and updates the paper entries. Run from a clean checkout:  python3 -I curation/papers_dec23_2026/build.py
Positions: Mb. RefSeq v1.0 / v2.1 as stated by each paper; the other assembly and the 13 cultivars come from relift.fix().
Nothing is invented: a value the paper does not give is left blank (see README.md for what was not available)."""
import json,gzip,os,re,sys,copy,collections
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
ROOT=os.path.abspath(os.path.join(HERE,'..','..')); W=ROOT+'/web/'
P=ROOT+'/curation/pangenome_anchors_dec2026'; sys.path.insert(0,P); cwd=os.getcwd(); os.chdir(P); import relift as R; os.chdir(cwd)
import data_tables as T
M=json.load(gzip.open(ROOT+'/data/markerpos_all.json.gz','rt'))
BATCH='loc-2026-12-23a'

# ------------------------------------------------------------------ helpers
def load(fn):
    raw=open(W+fn,encoding='utf-8').read(); d=json.loads(raw)
    compact='": ' not in raw[:600]
    kw={'ensure_ascii':False,**({'separators':(',',':')} if compact else {})}
    assert json.dumps(d,**kw)==raw,'round trip differs: '+fn
    return d,kw
def save(fn,d,kw): open(W+fn,'w',encoding='utf-8').write(json.dumps(d,**kw))
def mb(x): return round(x,4)
def put_v1(r,ch,s,e=None):
    iv=e is not None and e!=s; r['chr']=ch; r['ref']='RefSeq v1.0'
    if iv: r['start'],r['end'],r['peak']=s,e,None
    else: r['start'],r['end'],r['peak']=None,None,s
    res=R.L.lift(ch,s,e if iv else s,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
    if 'start' in res: o.update({'start':res['start'],'end':res['end']} if iv else {'peak':res['start']})
    r['asm']={'RefSeq v1.0':{'chr':ch,'flag':'as_reported',**({'start':s,'end':e} if iv else {'peak':s})},'RefSeq v2.1':o}
    R.fix(r)
def put_v21(r,ch,s,e=None):
    iv=e is not None and e!=s; r['chr']=ch; r['ref']='RefSeq v2.1'
    if iv: r['start'],r['end'],r['peak']=s,e,None
    else: r['start'],r['end'],r['peak']=None,None,s
    r['asm']={'RefSeq v2.1':{'chr':ch,'flag':'as_reported',**({'start':s,'end':e} if iv else {'peak':s})}}
    R.fix(r)
def NEW(id,name,cls,dis,ch,marker,pve,stat,src,grade,evid,note,trait,species,country,locx=None,cur='owner-supplied PDF (Dec 2026); values transcribed from the paper\'s tables',kind='named'):
    r={"id":id,"name":name,"cls":cls,"disease":dis,"chr":ch,"start":None,"end":None,"peak":None,"ref":"","marker":marker,"pve":pve,"stat":stat,
       "source":src,"grade":grade,"curation":cur,"evidence":evid,"note":note,"trait":trait,"trait_kind":kind,"country":country,"species":species}
    if locx: r['locx']=copy.deepcopy(locx)
    return r
def unplaced(r,ref,why):
    r['ref']=ref; r['grade']='D'; r['note']+=' '+why; return r
def fmtp(x):  # keep the paper's printing
    return x
SP_BREAD='Triticum aestivum (bread wheat)'; SP_DURUM='Triticum turgidum subsp. durum (durum wheat)'
def site(**k): return k

# ------------------------------------------------------------------ locations (stated in each paper)
LOC={}
LOC['SX_ABDOLMALAKI2026']={'n':1,'exact':True,'sites':[site(site='College of Agriculture, Isfahan University of Technology',locality='Isfahan',country='Iran',iso2='IR',lat=32.7177,lon=51.5259,years='2023–24',season='winter to spring',trial='pot experiment under controlled ambient conditions',conf='stated',
  quote='under controlled ambient environmental conditions at the College of Agriculture, Isfahan University of Technology, Isfahan, Iran (32.7177° N, 51.5259° E), from winter 2023 to spring 2024',where='Methods')],'aff':'Iran','batch':BATCH}
SHQ='Field trials were conducted at three locations representing diverse agroclimatic conditions: Punjab Agricultural University, Ludhiana (E1, E2; 30.9020° N, 75.8083° E); Borlaug Institute for South Asia, Ludhiana (E3, E4; 30.9897° N, 75.7410° E); and Sher-e-Kashmir University of Agricultural Sciences and Technology of Kashmir (E5, E6; 32.6529° N, 74.8071° E).'
LOC['SX_SHARMA2026YR']={'n':3,'exact':False,'sites':[
  site(site='Punjab Agricultural University',locality='Ludhiana',admin='Punjab',country='India',iso2='IN',lat=30.9020,lon=75.8083,years='2020–21, 2021–22',trial='field',env='E1; E2 (PAU1, PAU2)',conf='stated',quote=SHQ,where='Materials and Methods 2.2'),
  site(site='Borlaug Institute for South Asia',locality='Ludhiana',admin='Punjab',country='India',iso2='IN',lat=30.9897,lon=75.7410,years='2020–21, 2021–22',trial='field',env='E3; E4 (BISA1, BISA2)',conf='stated',quote=SHQ,where='Materials and Methods 2.2'),
  site(site='Sher-e-Kashmir University of Agricultural Sciences and Technology of Kashmir',locality='Srinagar',admin='Jammu and Kashmir',country='India',iso2='IN',lat=32.6529,lon=74.8071,years='2020–21, 2021–22',trial='field',env='E5; E6 (SKUAST1, SKUAST2)',conf='stated',quote=SHQ,where='Materials and Methods 2.2',coord_note='Coordinates as printed in the paper.')],'aff':'India','batch':BATCH}
ZHQ='陕西省杨凌区(34.27°N,108.08°E)以及河南省的驻马店(33.01°N,114.01°E)、南阳(33.01°N,114.05°E)、濮阳(35.70°N,115.48°E)'
zs=lambda loc,adm,lat,lon,yrs,env: site(locality=loc,admin=adm,country='China',iso2='CN',lat=lat,lon=lon,years=yrs,trial='field',env=env,conf='stated',quote=ZHQ,where='PDF p. 3, section 1.1',coord_note='Quote reassembled from the PDF text layer; coordinates as printed in the paper.')
LOC['SX_ZHANGX2026SPIKE']={'n':4,'exact':False,'sites':[zs('Yangling','Shaanxi',34.27,108.08,'2023, 2024','E1 (2024 early sowing); E2 (2024 late sowing); E5 (2023)'),zs('Zhumadian','Henan',33.01,114.01,'2023, 2024','E3 (2024 early sowing); E4 (2024 late sowing); E6 (2023)'),
  zs('Nanyang','Henan',33.01,114.05,'2023','E7'),zs('Puyang','Henan',35.70,115.48,'2023','E8')],'aff':'China','batch':BATCH}
LOC['SX_CAO2026DROUGHT']={'n':1,'exact':True,'sites':[site(site='Oasis Ecological Agriculture Corps Key Laboratory, College of Agriculture, Shihezi University',locality='Shihezi',admin='Xinjiang',country='China',iso2='CN',years='2025',trial='laboratory germination test (PEG-6000)',conf='stated',
  quote='The germination experiment was conducted in the Oasis Ecological Agriculture Corps Key Laboratory, College of Agriculture, Shihezi University, in 2025.',where='Materials and Methods 2.2')],'aff':'China','batch':BATCH}
LVQ1='Field trials were conducted at the Scientific Research and Education Center (SREC) of Henan Agricultural University in Xingxiang (35.15° N, 113.80° E), Jiaozuo (35.19° N, 113.21° E), and Shunyi (40.23° N, 116.56° E) during the 2015–2016 growing season'
LVQ2='in Zhengzhou (34.76° N, 113.65° E) from 2017 to 2020; and in Luohe (33.58° N, 114.02° E) and Zhumadian (32.98° N, 114.02° E, including Xiping and Suiping) from 2017 to 2018, as well as in Yuanyang (35.11° N, 114.15° E) from 2018 to 2020.'
lv=lambda loc,adm,lat,lon,yrs,q: site(locality=loc,admin=adm,country='China',iso2='CN',lat=lat,lon=lon,years=yrs,trial='field',conf='stated',quote=q,where='Experimental Procedures, association panel')
LOC['SX_LV2026METABOLITE']={'n':7,'exact':False,'sites':[lv('Xinxiang','Henan',35.15,113.80,'2015–16',LVQ1),lv('Jiaozuo','Henan',35.19,113.21,'2015–16',LVQ1),lv('Shunyi (Beijing)','Beijing',40.23,116.56,'2015–16',LVQ1),
  lv('Zhengzhou','Henan',34.76,113.65,'2017–2020',LVQ2),lv('Luohe','Henan',33.58,114.02,'2017–18',LVQ2),lv('Zhumadian','Henan',32.98,114.02,'2017–18',LVQ2),lv('Yuanyang','Henan',35.11,114.15,'2018–2020',LVQ2)],'aff':'China','batch':BATCH}
CAIQ='in two field experiments (2022–2023 and 2023–2024) at the Jiangsu Academy of Agricultural Sciences in Nanjing (NJ) (32.03°N, 118.87°E) and in three polytunnel experiments (2021–2022, 2022–2023, and 2023–2024) at the Luhe Experimental Station (LH), Nanjing (32.48°N, 118.63°E).'
LOC['Y26_jcj202609013']={'n':2,'exact':False,'sites':[site(site='Jiangsu Academy of Agricultural Sciences',locality='Nanjing',admin='Jiangsu',country='China',iso2='CN',lat=32.03,lon=118.87,years='2022–23, 2023–24',trial='field',env='NJ',conf='stated',quote=CAIQ,where='Materials and Methods 2.2'),
  site(site='Luhe Experimental Station',locality='Nanjing (Luhe)',admin='Jiangsu',country='China',iso2='CN',lat=32.48,lon=118.63,years='2021–22, 2022–23, 2023–24',trial='polytunnel',env='LH',conf='stated',quote=CAIQ,where='Materials and Methods 2.2')],'aff':'China','batch':BATCH}

SRC={
 'SX_ABDOLMALAKI2026':('Abdolmalaki Z, Soorni A, Mehrabi R, Talebi R, Shirvani M, Majidi MM (2026) Genome-wide association mapping reveals the genetic architecture of cadmium accumulation and tolerance in a diverse Wheat (Triticum aestivum L.) germplasm. BMC Plant Biology','https://doi.org/10.1186/s12870-026-10465-1','Abdolmalaki et al. (2026)','Iran','169 Iranian bread wheat accessions'),
 'SX_SHARMA2026YR':('Sharma D, Shafi S, Jan F, Sathishkumar R, Kaur J, Mhatre D et al. (2026) Multi-Environment Genomics Resolves Stable Adult-Plant Stripe Rust Resistance Loci and Defence-Associated Haplotypes in Diverse Wheat Germplasm. Plant, Cell & Environment','https://doi.org/10.1111/pce.71120','Sharma et al. (2026)','India','5,618 accessions (35K Axiom array)'),
 'SX_ZHANGX2026SPIKE':('Zhang X, Sun S, Guo X, Chen J, He J, Zhang A et al. (2026) Genome-Wide Association Analysis and Candidate Gene Prediction of Spike Architecture in Wheat. Journal of Triticeae Crops 46(11):1468-1481','https://doi.org/10.7606/j.issn.1009-1041.2026.11.06','Zhang et al. (2026)','China','339 Huang-Huai accessions'),
 'SX_CAO2026DROUGHT':('Cao M, Liu Y, Su H, He Y, Li Z, Jin Y et al. (2026) Germplasm Evaluation and Genome-Wide Association Analysis of 265 Wheat Accessions Reveal Candidate Genes for Drought Resistance. Agriculture 16:2734','https://doi.org/10.3390/agriculture16242734','Cao et al. (2026)','China','265 wheat accessions'),
 'SX_LV2026METABOLITE':('Lv G, Liu Y, Zhang B, Shen R, Yu M, Wu Y et al. (2026) Comparative Genome-Wide Association Studies of Metabolites and Grain-Related Traits in Common Wheat. Plant Biotechnology Journal 24:5911-5926','https://doi.org/10.1111/pbi.70755','Lv et al. (2026)','China','349 accessions (association panel) and 138 RILs'),
}
SOURCES={k:{'citation':v[0],'url':v[1],'short':v[2]} for k,v in SRC.items()}

# ------------------------------------------------------------------ 1. cadmium (Abdolmalaki et al. 2026), 42 tabulated MTAs, RefSeq v1.0
TR_CD={'straw':('Straw cadmium (Cd)','straw Cd concentration','Straw','Table 2'),'grain':('Grain cadmium (Cd)','grain Cd concentration','Grain','Table 3'),
       'AFgs':('Cadmium accumulation factor, grain (AFgs)','grain Cd accumulation factor (AFgs, grain Cd / DTPA-extractable soil Cd)','AFgs','Table 4'),
       'TFgs':('Cadmium translocation factor, straw to grain (TFgs)','Cd translocation factor from straw to grain (TFgs, grain Cd / straw Cd)','TFgs','Table 5')}
MODEL={('grain',5,'SNP'):'BLINK',('grain',10,'SNP'):'BLINK',('grain',5,'Silico'):'BLINK',('grain',10,'Silico'):'SUPER',('AFgs',5,'SNP'):'BLINK',('AFgs',10,'SNP'):'FarmCPU',
       ('AFgs',5,'Silico'):'FarmCPU',('AFgs',10,'Silico'):'BLINK',('TFgs',5,'SNP'):'BLINK',('TFgs',10,'SNP'):'BLINK',('straw',10,'SNP'):'BLINK',('TFgs',10,'Silico'):'MLMM'}
NEWREC=[]; cnt=collections.Counter()
def nid(p,n=3):
    cnt[p]+=1; return f"{p}{cnt[p]:0{n}d}"
cd_n=0
for tk,mg,sysm,mk,ch,bp,p,maf in T.CD:
    dis,tfull,lab,tab=TR_CD[tk]; mdl=MODEL.get((tk,mg,sysm)); name=mk if sysm=='SNP' else 'SilicoDArT '+mk.replace(',','')
    r=NEW(nid('SX-CD'),name,'MTA',dis,ch,name,'',f'P {p}','SX_ABDOLMALAKI2026','B',f'{tfull}; {mg} mg Cd kg-1 soil'+(f'; {mdl}' if mdl else ''),
      f"Marker-trait association (nominal threshold P <= 1E-4) for {tfull} at {mg} mg Cd kg-1 soil in 169 Iranian bread wheat accessions (pot experiment, Isfahan University of Technology, 2023-24; BLUPs; GAPIT3) (Abdolmalaki et al. 2026, {tab}). "
      +f"Marker: {'DArTseq SNP' if sysm=='SNP' else 'SilicoDArT'} {mk}; position {ch} {bp:,} bp (RefSeq v1.0 as tabulated); MAF {maf}."+(f" Detected with the {mdl} model." if mdl else '')
      +" The paper reports 57 MTAs in all; the 15 for the straw accumulation factor (AFss) are shown only in its Figure 9 and are not tabulated.",
      f"{tfull} ({lab}_{mg})",SP_BREAD,'Iran',LOC['SX_ABDOLMALAKI2026'])
    put_v1(r,ch,mb(bp/1e6)); NEWREC.append(r); cd_n+=1

# ------------------------------------------------------------------ 2. Sidhu et al. 2026 (RefSeq v2.1): 31 QTL replace the 21 earlier records
TR_SD={'Int2L':('Basal internode 2 length','second basal internode length (Int2 L, cm)'),'Int1DM':('Basal internode 1 diameter','first basal internode diameter (Int1 DM, mm)'),
       'Int2DM':('Basal internode 2 diameter','second basal internode diameter (Int2 DM, mm)'),'Int1FW':('Basal internode 1 fresh weight','first basal internode fresh weight (Int1 FW, g)'),
       'Int2FW':('Basal internode 2 fresh weight','second basal internode fresh weight (Int2 FW, g)')}
TAB_SD={'Int2L':'Table 5','Int1DM':'Table 6','Int2DM':'Table 6','Int1FW':'Table 7','Int2FW':'Table 7'}
dx,kw_dx=load('seed_dx02.json')
old_sidhu=[r for r in dx['reports'] if r['source']=='DX_WB_B35_1696']; assert len(old_sidhu)==21
SD_LOCX=copy.deepcopy(old_sidhu[0]['locx'])
sd_n=0; sd_un=0
for tk,qn,gch,gcm,mks,envs,models,prev in T.SIDHU:
    dis,tfull=TR_SD[tk]; r2=[m[4] for m in mks]; pv=f"{min(r2):g}" if min(r2)==max(r2) else f"{min(r2):g}-{max(r2):g}"
    lead=mks[0]; pick=next((m for m in mks if m[1]==gch),None)
    note=(f"QTL for {tfull} identified with the dataset pooled from all environments in 181 spring wheat genotypes (Sidhu et al. 2026, {TAB_SD[tk]}); GWAS with TASSEL and GAPIT, -log10(P) >= 3.5; QTL = SNPs significant in at least one model of each platform within a 4.67 cM LD-decay window. "
      +f"Genetic position {gch} {gcm:g} cM. Markers (physical chromosome and position in RefSeq v2.1, P, R2 %): "+'; '.join(f"{m[0]} ({m[1]} {m[2]:g} Mbp, P {m[3]}, R2 {m[4]:g})" for m in mks)
      +f". Environments in which the QTL was also significant individually: {envs}. Models: {models}."+(' Reported earlier for internode traits (marked * in the paper).' if prev else ''))
    r=NEW(nid('SX-SD'),qn,'QTL',dis,gch,'; '.join(m[0] for m in mks),pv,f"P {lead[3]} (lead marker)",'DX_WB_B35_1696','B',f"{tfull}; pooled environments; {envs}",note,tfull,SP_BREAD,'Canada',SD_LOCX,
      cur='owner-supplied PDF (Dec 2026); Tables 5-7 of the paper (replaces the 21 earlier records without a trait)')
    if pick: put_v21(r,gch,pick[2]); r['marker']='; '.join(m[0] for m in mks)
    else:
        r['ref']='RefSeq v2.1'; r['grade']='D'; r['note']+=f" Not placed: the physical position of the lead marker is on {lead[1]}"+(' (unassigned, Un)' if lead[1]=='Un' else '')+f" ({lead[2]:g} Mbp), not on the QTL's genetic chromosome {gch}."; sd_un+=1
    NEWREC.append(r); sd_n+=1

# ------------------------------------------------------------------ 3. Sharma et al. 2026 (RefSeq v2.1, Table 3: 30 stable MTAs)
shr=json.load(open(HERE+'/sharma_rows.json')); ENVL={'PAU1':'PAU Ludhiana 2020-21','PAU2':'PAU Ludhiana 2021-22','BISA1':'BISA Ludhiana 2020-21','BISA2':'BISA Ludhiana 2021-22','SKUAST1':'SKUAST Kashmir 2020-21','SKUAST2':'SKUAST Kashmir 2021-22','CE':'combined environment'}
sh_n=0
for x in shr:
    envs=', '.join(x['env']); evl='; '.join(ENVL.get(e,e) for e in x['env'])
    r=NEW(nid('SX-SH'),x['snp'],'MTA','Stripe rust',x['chr'],x['snp'],x['pve'],f"P {x['p']}",'SX_SHARMA2026YR','B',f"adult-plant stripe rust severity (modified Cobb's scale); {envs}; {x['models']}",
      f"Stable MTA for adult-plant stripe rust resistance (Pst pathotype mixture; modified Cobb's scale severity) in 5,618 wheat accessions genotyped with the 35K Axiom array (20,337 SNPs), six environments over 2020-21 and 2021-22 at Ludhiana (PAU, BISA) and Kashmir (SKUAST) (Sharma et al. 2026, Table 3). "
      f"Position {x['chr']} {x['pos']:,} bp (RefSeq v2.1); P {x['p']}; PVE {x['pve']}%; models {x['models']}; detected in {evl}. The paper reports 55 stable MTAs; the other 25 are in its Table S4, which was not supplied.",
      "adult-plant stripe rust resistance (severity)",SP_BREAD,'India',LOC['SX_SHARMA2026YR'])
    put_v21(r,x['chr'],mb(x['pos']/1e6)); NEWREC.append(r); sh_n+=1

# ------------------------------------------------------------------ 4. Zhang et al. 2026 (RefSeq v2.1): 77 stable spike QTL
zh=json.load(open(HERE+'/zh_rows.json')); ZE={'E1':'2024 Yangling early sowing','E2':'2024 Yangling late sowing','E3':'2024 Zhumadian early sowing','E4':'2024 Zhumadian late sowing','E5':'2023 Yangling','E6':'2023 Zhumadian','E7':'2023 Nanyang','E8':'2023 Puyang','E9':'BLUE across the eight environments'}
ZT={'QSl':('Spike length','spike length (SL)'),'QSd':('Spike density','spikelet density (SD)'),'QSn':('Spikelet number per spike','spikelet number per spike (SNS)')}
zh_n=0
def rng(a,b,f='{:g}'):
    return f.format(a) if a==b else f.format(a)+'-'+f.format(b)
for x in zh:
    dis,tfull=ZT[x['q'][:3]]; envs=x['env'].split(','); ne=len(envs)
    stat='P '+(x['p1'] if x['p1']==x['p2'] else f"{x['p1']} to {x['p2']}")
    extra=''
    if x['q']=='QSl.nwafu-4A.1': extra=' The paper highlights this QTL: stable in seven environments, mean PVE 5.23%, co-located with QSd.nwafu-4A and not overlapping a plant-height QTL.'
    r=NEW(nid('SX-ZX'),x['q'],'QTL',dis,x['chr'],'',rng(x['pve1'],x['pve2'],'{:.2f}'),stat,'SX_ZHANGX2026SPIKE','B',f"{tfull}; stable QTL detected in {ne} environments ({x['env']}); MLM",
      f"Stable QTL (detected in at least four of the eight environments and the BLUE, -log10(P) >= 4, MLM) for {tfull} in 339 Huang-Huai wheat accessions genotyped with a 21K SNP chip (Zhang et al. 2026). "
      f"Interval {x['chr']} {x['s']:g}"+('' if x['s']==x['e'] else f"-{x['e']:g}")+f" Mb (RefSeq v2.1); P {x['p1']}"+('' if x['p1']==x['p2'] else f" to {x['p2']}")+f"; PVE {rng(x['pve1'],x['pve2'],'{:.2f}')}%; environments {x['env']} (E1 {ZE['E1']}; E2 {ZE['E2']}; E3 {ZE['E3']}; E4 {ZE['E4']}; E5 {ZE['E5']}; E6 {ZE['E6']}; E7 {ZE['E7']}; E8 {ZE['E8']}; E9 {ZE['E9']})."+extra,
      tfull,SP_BREAD,'China',LOC['SX_ZHANGX2026SPIKE'])
    if x['s']==x['e']: put_v21(r,x['chr'],x['s'])
    else: put_v21(r,x['chr'],x['s'],x['e'])
    NEWREC.append(r); zh_n+=1

# ------------------------------------------------------------------ 5. Cao et al. 2026 (RefSeq v1.0): 13 multi-trait SNPs -> 29 records
TR_CA={'SL':('Shoot length (drought coefficient)','shoot length (SL)'),'GI':('Germination index (drought coefficient)','germination index (GI)'),
       'GR':('Germination rate (drought coefficient)','germination rate (GR)'),'GP':('Germination potential (drought coefficient)','germination potential (GP)'),
       'SDW':('Shoot dry weight (drought coefficient)','shoot dry weight (SDW)'),'SFW':('Shoot fresh weight (drought coefficient)','shoot fresh weight (SFW)'),
       'RFW':('Root fresh weight (drought coefficient)','root fresh weight (RFW)')}
ca_n=0
for tr,ch,bp,p,pv in T.CAO:
    tl=[t.strip() for t in tr.split(',')]
    for t in tl:
        dis,tfull=TR_CA[t]
        r=NEW(nid('SX-CA'),f"chr{ch}&{bp}",'MTA',dis,ch,f"chr{ch}&{bp}",'',f"-log10(P) > 4 (FarmCPU)",'SX_CAO2026DROUGHT','B',f"{tfull} (drought coefficient); 20% PEG-6000 germination stage; multi-trait SNP ({', '.join(tl)})",
          f"Multi-trait SNP associated with the drought coefficients (value under 20% PEG-6000 / value under control) of {', '.join(TR_CA[x][1] for x in tl)} at the germination stage in 265 wheat accessions (RNA-seq-derived SNPs, FarmCPU; Cao et al. 2026, Table 5); one record per trait. "
          f"Position {ch} {bp:,} bp (RefSeq v1.0). Table 5 gives, for the SNP, the P value ({p}) and PVE ({pv}%) of its most strongly associated trait only, so no per-trait P or PVE is entered. The 13 multi-trait SNPs of Table 5 involve seven of the 11 traits measured; the full list of 132 MTAs (116 unique SNPs) is in the paper's Table S1, not supplied.",
          tfull,SP_BREAD,'China',LOC['SX_CAO2026DROUGHT'])
        put_v1(r,ch,mb(bp/1e6)); NEWREC.append(r); ca_n+=1

# ------------------------------------------------------------------ 6. Lv et al. 2026 (RefSeq v1.0): loci with Mb intervals in the main text
TR_LV={'roundness':('Grain roundness','grain roundness'),'dst':('Dough stability time','dough stability time'),'length':('Grain length','grain length')}
lv_n=0
for t,ch,s,e,mt in T.LV:
    dis,tfull=TR_LV[t]
    r=NEW(nid('SX-LV'),f"{tfull} locus {ch} {s:g}-{e:g} Mb",'QTL',dis,ch,'','','p < 0.0001 (GWAS)','SX_LV2026METABOLITE','C',f"{tfull}; co-localised with {mt}",
      f"Genomic region associated with {tfull} in the association panel (349 accessions, 660K array; pGWAS, genome-wide threshold p < 0.0001) that co-maps with SNPs for {mt} (Lv et al. 2026, main text). Interval {ch} {s:g}-{e:g} Mb (RefSeq v1.0). The paper's supplementary tables of all trait-associated SNPs were not supplied, so only the regions named with an interval in the main text are entered.",
      tfull,SP_BREAD,'China',LOC['SX_LV2026METABOLITE'])
    put_v1(r,ch,s,e); NEWREC.append(r); lv_n+=1

# ------------------------------------------------------------------ 7. Gupta et al. 2020 supplement (durum): 44 peaks; existing 4 enriched, 40 added
gp=json.load(open(HERE+'/gupta_rows.json'))
def norm(k): return re.sub(r'[^a-z0-9]','',k.lower())
def gp_vals(cols):
    d={c:v for c,v in cols}; lod=[float(d[i]) for i in (0,2,4,6) if i in d]; var=[float(d[i]) for i in (1,3,5,7) if i in d]
    al=float(d[8]) if 8 in d else None; av=float(d[9]) if 9 in d else None
    per=[]
    for k,(i,j) in enumerate(((0,1),(2,3),(4,5),(6,7)),1):
        if i in d: per.append(f"PhEnv{k} LOD {d[i]}"+(f", variance {d[j]}%" if j in d else ''))
    if al is not None: per.append(f"across environments LOD {al}"+(f", variance {av}%" if av is not None else ''))
    allv=[float(d[j]) for j in (1,3,5,7,9) if j in d]; alll=[float(d[i]) for i in (0,2,4,6,8) if i in d]
    return alll,allv,'; '.join(per)
GP_LOCX=copy.deepcopy([r for r in dx['reports'] if r['source']=='DX_WB_B9_0422'][0]['locx'])
existing_gp={r['name']:r for r in dx['reports'] if r['source']=='DX_WB_B9_0422'}
gp_new=0; gp_enr=0; gp_un=0
for page,locus,mk,ch,pos,cols in gp:
    panel='landraces (Table S2)' if page==5 else 'modern lines (Table S3)'
    alll,allv,per=gp_vals(cols)
    stat='LOD '+rng(min(alll),max(alll),'{:.1f}'); pv=rng(min(allv),max(allv),'{:.1f}') if allv else ''
    base=f"Significant QTL {locus} (peak marker {mk}) for days to heading in the durum wheat {panel} of the ICARDA core collection (Gupta et al. 2020, supplementary table; Bonferroni LOD 3.0 for p<0.05, 3.4 for p<0.01); position given in the supplement as {pos} Mb on {ch}; {per}. PhEnv1-4 are the four pheno-environments defined in the paper from the 13 field trials."
    ex=existing_gp.get(mk) if page==6 else None
    if ex is not None:
        ex['pve']=pv; ex['stat']=stat; ex['note']+=' '+base.replace('Significant QTL','Supplementary table entry for QTL',1); gp_enr+=1; continue
    r=NEW(nid('SX-GP'),locus,'QTL','Days to heading',ch,mk,pv,stat,'DX_WB_B9_0422','C','days to heading (DTH); '+panel,base,'Days to heading (DTH)',SP_DURUM,'Morocco; Lebanon; Senegal; Mauritania',GP_LOCX,
      cur='owner-supplied supplement of Gupta et al. 2020 (Dec 2026); peak marker placed from the atlas marker table')
    L=[x for x in M.get(norm(mk),[]) if x[2]=='RefSeq v1.0' and x[0]==ch]
    if len({x[1] for x in L})==1 and L:
        put_v1(r,ch,L[0][1]); r['note']+=f" Physical position from the atlas marker table (RefSeq v1.0, {mk}; {L[0][3]}); the supplement's own position is on a different (durum) assembly."
    else:
        unplaced(r,'RefSeq v1.0','No physical position on this chromosome in the atlas marker table'+(' (gene-named peak)' if not mk.startswith('AX-') else '')+'; the supplement gives only its own position (not RefSeq v1.0), so it is not placed.'); gp_un+=1
    NEWREC.append(r); gp_new+=1

# ------------------------------------------------------------------ 8. Cai et al. 2026 Jianzimai FHB: update QFhb.jaas-7DS, add 2DL and 3BS (RefSeq v2.1)
ad84,kw84=load('seed_ad84.json'); y2=next(r for r in ad84['reports'] if r['id']=='Y6-002')
y2.update({'ref':'RefSeq v2.1','marker':'Xwgrb1544-AX-111124984 (peak AX-109827800)','pve':'6.00-17.69','stat':'LOD 3.46-10.87','grade':'B','donor':'Jianzimai','country':'China','curation':'auto (2026 paper abstract/text, hand-read) | Table 1 and text checked against the PDF, Dec 2026'})
y2['note']=("Jianzimai x Shannong931 (JZM x SN931) RIL population (213 F8 lines, 55K SNP array); type II FHB resistance (percentage of symptomatic spikelets, PSS) in five experiments (field at Nanjing NJ 2022-23 and 2023-24; polytunnel at Luhe LH 2021-22, 2022-23, 2023-24). "
 "Interval 108.14-117.61 Mb on 7DS (RefSeq v2.1; flanking markers Xwgrb1544-AX-111124984), 4.35 cM, peak SNP AX-109827800 at 113.74 Mb. Table 1: LOD/R2 (%) 5.26/9.05 (2021-22 LH), 6.48/9.87 (2022-23 NJ), 3.46/6.00 (2022-23 LH), 9.06/14.11 (2023-24 NJ), 6.36/10.86 (2023-24 LH); mean over the five experiments 10.87/17.69. "
 "The largest and most stable of the three repeatable QTL; 11 QTL were detected in all (2AL, 2DL, 3BS, 4DL, 5AL, 5BS, 5DL, 6BL, 6DL, 7AS, 7DS), the other eight in a single experiment without a tabulated position.")
y2['locx']=copy.deepcopy(LOC['Y26_jcj202609013']); y2['species']=SP_BREAD
put_v21(y2,'7D',108.14,117.61)
y2['marker']='AX-109827800 (flanking Xwgrb1544, AX-111124984)'
CAI2=[('QFhb.jaas-2DL','2D','AX-109875224-AX-109400512',528.39,531.78,'3.11','4.51','21-22 LH 2.95/4.75; 23-24 NJ 2.78/3.82'),
      ('QFhb.jaas-3BS','3B','AX-110951756-AX-109960435',12.80,14.89,'4.56','6.67','22-23 NJ 5.45/8.34; 23-24 NJ 5.3/8.12')]
cai_new=[]
for qn,ch,mkr,s,e,lod,r2,per in CAI2:
    r=NEW(nid('SX-CJ'),qn,'QTL','Fusarium head blight',ch,mkr,r2,f'LOD {lod} (mean)','Y26_jcj202609013','B',f'type II FHB resistance (PSS); mean LOD {lod}, R2 {r2}%',
      f"Repeatable QTL for type II FHB resistance (percentage of symptomatic spikelets) in the Jianzimai x Shannong931 RIL population, detected in two of five experiments (Cai et al. 2026, Table 1). Flanking markers {mkr}; interval {s:g}-{e:g} Mb on {ch} (RefSeq v2.1); mean LOD {lod}, R2 {r2}%; per experiment LOD/R2 (%): {per} (NJ Nanjing field, LH Luhe polytunnel).",
      'type II Fusarium head blight resistance (percentage of symptomatic spikelets, PSS)',SP_BREAD,'China',LOC['Y26_jcj202609013'])
    r['donor']='Jianzimai'; put_v21(r,ch,s,e); NEWREC.append(r); cai_new.append(r)

# ------------------------------------------------------------------ 9. Pan et al. 2026 (PmXP544): RefSeq v2.1 interval stated in the paper
ad73,kw73=load('seed_ad73.json'); ad84_pan=next(r for r in ad84['reports'] if r['id']=='Y6-054')
y=ad84_pan; y['ref']='RefSeq v2.1'; y['marker']='YTU540-019; XWsdau73134.3 (WEW_v1.0 flanks); YTUXP-35'
y['evidence']='"the physical interval of PmXP544 (738.8-739.7 Mb)" on Chinese Spring RefSeq v2.1; 712.0-714.1 Mb on the wild emmer WEW_v1.0 assembly'
y['note']=("Wild emmer (CWI47098) x Langdon, 1,131 F2:3 families; BSR-Seq gave a preliminary interval of 706.5-748.5 Mb on 4AL (2,496 differentially expressed genes), narrowed with markers (YTUXP-35) to 2.1 Mb: 712.0-714.1 Mb on the wild emmer WEW_v1.0 assembly (flanking markers YTU540-019 and XWsdau73134.3), which corresponds to 738.8-739.7 Mb on Chinese Spring RefSeq v2.1 (Pan et al. 2026). "
 "Broad-spectrum resistance to 10 of 14 Bgt isolates; seedling test with isolate E09 in the greenhouse of Yantai University.")
for k in ('start','end','peak'): y[k]=None
y['asm']={}
put_v21(y,'4A',738.8,739.7); y['curation']='auto (2026 paper abstract/text, hand-read) | checked against the full text, Dec 2026'

# ------------------------------------------------------------------ 10. Vasistha et al. 2026 (SH-1989..1998): mixed-model R2LR
sh_,kw98=load('seed_ad98.json')
R2={'1201691':'15.74-22.88','1252901':'11.99-16.30','3022453':'8.80-10.96','1091590':'5.85-9.48'}
for m in ('1127272','1255293','3022538','1104964','1076633','1089553'): R2[m]='7.88-11.00'
SING={'1201691':'single-marker PVE 26.78-35.79% in individual environments and 34.14% combined','1091590':'single-marker PVE 3.61-6.16%'}
va_n=0
for r in sh_['reports']:
    if r['source']=='SH_vasisthankacharyabsravat' and r['marker'] in R2:
        r['pve']=R2[r['marker']]
        r['note']+=(f" Mixed-model R2LR (Table S6 of the paper) {R2[r['marker']]}%; the single-marker PVE values (3.61-35.79% across the ten MTAs) are upper bounds"+(f" ({SING[r['marker']]})" if r['marker'] in SING else '')+"; fitted together the ten MTAs explain 44.86-51.43%. "
                    +('Passes the Bonferroni threshold (p < 4.62E-6).' if r['marker'] in('1252901','1201691','1091590') else ('Passes the Meff-based threshold (p < 3.47E-5; Meff = 1442).' if r['marker'] in ('1127272','3022453') else 'Suggestive (below the Meff-based threshold).')))
        va_n+=1
assert va_n==10

# ------------------------------------------------------------------ 11. Zhao et al. 2019: Table 4 data for the 25 heading/flowering QTL; SSR flanks placed from the marker table
rows=[l.rstrip('\n').split('\t') for l in open(HERE+'/zhao2019_table4.tsv',encoding='utf-8') if l.strip()]
def clean(s): return re.sub(r'\s+',' ',s.replace('( − ','(-').replace('−','-').replace('–','-').replace(' )',')')).strip()
Z4={}
for t in rows:
    t=t[1:] if t[0] in('HD(d)','FD(d)') else t
    q,pop,env,pos,flank,lod,add,pve=t[:8]; Z4[q]=(pop,env,pos,flank,lod,add,pve)
assert len(Z4)==25,len(Z4)
def nums(s): return [float(x) for x in re.findall(r'\d+(?:\.\d+)?',s)]
def ssr_key(f):
    k=re.sub(r'^X','',f.strip()); k=re.sub(r'\.\d+$','',k)
    if re.match(r'^(wPt|me\d|Xme)',k,re.I) or k.lower().startswith('wpt'): return None
    return norm(k)
zh_enr=0; zh_placed=0
for r in dx['reports']:
    if r['source']=='DX_WB_B39_1892' and r['name'] in Z4:
        pop,env,pos,flank,lod,add,pve=Z4[r['name']]; l=nums(lod); p=nums(pve)
        r['marker']='; '.join(flank.split('–')); r['stat']='LOD '+rng(min(l),max(l),'{:g}'); r['pve']=rng(min(p),max(p),'{:g}')
        r['note']+=(f" Table 4 of Zhao et al. (2019): populations {pop} (WL = Weimai 8 x Luohan 2, WY = Weimai 8 x Yannong 19, WJ = Weimai 8 x Jimai 20); environments {env} (E1 2008/09 Tai'an, E2 2009/10 Tai'an, E3 2009/10 Zaozhuang, E4 2009/10 Jining, P = four environments pooled); "
                    f"genetic position {pos} cM; flanking markers {flank}; LOD {clean(lod)}; additive effect {clean(add)} (positive = Weimai 8 allele increases the trait); PVE {clean(pve)}%. LOD and PVE are given as the minimum-maximum over the entries printed in Table 4.")
        # place from SSR flanks (same chromosome, one unambiguous RefSeq v1.0 position)
        pts=[]
        for f in flank.split('–'):
            k=ssr_key(f)
            if not k: continue
            L=sorted({x[1] for x in M.get(k,[]) if x[2]=='RefSeq v1.0' and x[0]==r['chr']})
            if len(L)==1: pts.append((f.strip(),L[0]))
        if pts and not r.get('asm'):
            s_,e_=min(p_[1] for p_ in pts),max(p_[1] for p_ in pts)
            put_v1(r,r['chr'],s_,e_) if e_!=s_ else put_v1(r,r['chr'],s_)
            r['grade']='C'; r['note']+=' Physical position from the SSR flanking marker(s) '+', '.join(f"{a} ({b:g} Mb)" for a,b in pts)+' in the atlas marker table (RefSeq v1.0), same chromosome; '+('interval between the two flanks.' if len(pts)>1 else 'the other flank is a DArT clone without a known position, so a single point is given.')
            zh_placed+=1
        zh_enr+=1
assert zh_enr==25,zh_enr

# ------------------------------------------------------------------ write seed files
import glob
_ids=set()
for _f in glob.glob(W+'seed_*.json'):
    try: _d=json.load(open(_f,encoding='utf-8'))
    except Exception: continue
    if isinstance(_d,dict) and isinstance(_d.get('reports'),list): _ids.update(r['id'] for r in _d['reports'] if r.get('source')!='DX_WB_B35_1696' or not r['id'].startswith('DX-'))
_new=[r['id'] for r in NEWREC]; assert len(set(_new))==len(_new); assert not (_ids&set(_new)),sorted(_ids&set(_new))[:5]
# remove the 21 earlier Sidhu records (replaced by the 31 QTL records above)
dx['reports']=[r for r in dx['reports'] if r['source']!='DX_WB_B35_1696']
save('seed_dx02.json',dx,kw_dx); save('seed_ad84.json',ad84,kw84); save('seed_ad98.json',sh_,kw98)

# papers
ab,kw_ab=load('seed_ab01.json'); PP=ab['papers']
pb=PP['PB005']; pb.update({'authors':'Abdolmalaki Z, Soorni A, Mehrabi R, Talebi R, Shirvani M et al. (2026)','journal':'BMC Plant Biology','in_atlas':True,'status':'Added to atlas','where':'full text; Tables 2-5',
  'notes':f'{cd_n} MTAs added (Tables 2-5: straw Cd, grain Cd, grain accumulation factor, grain translocation factor); the 15 AFss MTAs are only in Fig. 9; citation checked against Crossref'})
PP['PA_DX_WB_B35_1696']['notes']=f'{sd_n} QTL records (Tables 5-7; replaces the 21 earlier records without a trait); citation checked against Crossref'
PP['PA_DX_WB_B39_1892']['notes']='31 records; the 25 heading/flowering QTL carry Table 4 data (flanking markers, LOD, PVE, additive effect); citation checked against Crossref'
PP['PA_DX_WB_B9_0422']['notes']=f'{4+gp_new} records (4 from Table 2 plus {gp_new} peaks from supplementary Tables S2/S3; {gp_un} unplaced); citation checked against Crossref'
def pa(key,dis,typ,authors,title,journal,link,notes):
    PP['PA_'+key]={'id':'PA_'+key,'disease':dis,'type':typ,'authors':authors,'title':title,'journal':journal,'link':link,'check':'S','in_atlas':True,'status':'Added to atlas','assignee':'','where':'owner-supplied PDF','notes':notes}
pa('SX_SHARMA2026YR','Stripe rust','GWAS / Association Mapping','Sharma D, Shafi S, Jan F, Sathishkumar R, Kaur J et al. (2026)','Multi-Environment Genomics Resolves Stable Adult-Plant Stripe Rust Resistance Loci and Defence-Associated Haplotypes in Diverse Wheat Germplasm','Plant, Cell & Environment','https://doi.org/10.1111/pce.71120',f'{sh_n} stable MTAs (Table 3); 25 more in Table S4 (not supplied); citation checked against Crossref')
pa('SX_ZHANGX2026SPIKE','Spike length','GWAS / Association Mapping','Zhang X, Sun S, Guo X, Chen J, He J et al. (2026)','Genome-Wide Association Analysis and Candidate Gene Prediction of Spike Architecture in Wheat','Journal of Triticeae Crops 46(11):1468-1481','https://doi.org/10.7606/j.issn.1009-1041.2026.11.06',f'{zh_n} stable QTL (59 spike length, 11 spikelet density, 7 spikelet number); the DOI is a Chinese (CNKI) DOI, not registered with Crossref; citation from the paper')
pa('SX_CAO2026DROUGHT','Drought stress','GWAS / Association Mapping','Cao M, Liu Y, Su H, He Y, Li Z et al. (2026)','Germplasm Evaluation and Genome-Wide Association Analysis of 265 Wheat Accessions Reveal Candidate Genes for Drought Resistance','Agriculture 16:2734','https://doi.org/10.3390/agriculture16242734',f'{ca_n} records for the 13 multi-trait SNPs (Table 5); the 132 MTAs are in Table S1 (not supplied); citation checked against Crossref')
pa('SX_LV2026METABOLITE','Grain length','GWAS / Association Mapping','Lv G, Liu Y, Zhang B, Shen R, Yu M et al. (2026)','Comparative Genome-Wide Association Studies of Metabolites and Grain-Related Traits in Common Wheat','Plant Biotechnology Journal 24:5911-5926','https://doi.org/10.1111/pbi.70755',f'{lv_n} loci named with a Mb interval in the main text; supplementary Tables S15-S24 not supplied; citation checked against Crossref')
save('seed_ab01.json',ab,kw_ab)
px=ad73['papers']['PX_830d6fedc7']; px.update({'in_atlas':True,'status':'Added to atlas','where':'full text','notes':'PmXP544 placed on RefSeq v2.1 4A 738.8-739.7 Mb (712.0-714.1 Mb on WEW_v1.0); checked against the full text'}); save('seed_ad73.json',ad73,kw73)
cj=ad84['papers']['Y26P_jcj202609013']; cj['notes']='3 loci (QFhb.jaas-7DS updated from Table 1; 2DL and 3BS added); 8 further single-experiment QTL have no tabulated position'; cj['where']='full text; Table 1'
save('seed_ad84.json',ad84,kw84)
# fields (country / donor) of the new sources
fl,kwf=load('seed_fields.json')
for k,v in SRC.items(): fl['sources'][k]={'country':v[3],'donor':v[4]}
save('seed_fields.json',fl,kwf)
# new seed file
seed={'reports':NEWREC,'sources':SOURCES}
json.dump(seed,open(W+'seed_sx30.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))

# ------------------------------------------------------------------ index.html: seed list and trait classes
ix=open(W+'index.html',encoding='utf-8').read()
if '"seed_sx30.json"' not in ix:
    assert ix.count('"seed_sx29.json",')==1; ix=ix.replace('"seed_sx29.json",','"seed_sx29.json","seed_sx30.json",')
used=set(re.findall(r'"(#[0-9a-fA-F]{6})"',ix[ix.index('const DIS=['):ix.index('];',ix.index('const DIS=['))]))
NEWCLS=[('Straw cadmium (Cd)','Micronutrient','grain cadmium (Cd)'),('Cadmium accumulation factor, grain (AFgs)','Abiotic','Cadmium Toxicity'),('Cadmium translocation factor, straw to grain (TFgs)','Abiotic','Cadmium Toxicity'),
 ('Basal internode 2 length','Agronomic','Stem diameter'),('Basal internode 1 diameter','Agronomic','Stem diameter'),('Basal internode 2 diameter','Agronomic','Stem diameter'),('Basal internode 1 fresh weight','Agronomic','Stem diameter'),('Basal internode 2 fresh weight','Agronomic','Stem diameter'),
 ('Shoot length (drought coefficient)','Agronomic','Seedling biomass'),('Shoot fresh weight (drought coefficient)','Agronomic','Seedling biomass'),('Shoot dry weight (drought coefficient)','Agronomic','Seedling biomass'),
 ('Germination potential (drought coefficient)','Phenology','Germination and seedling vigour'),('Germination rate (drought coefficient)','Phenology','Germination and seedling vigour'),('Germination index (drought coefficient)','Phenology','Germination and seedling vigour'),
 ('Root fresh weight (drought coefficient)','Root','Root system architecture'),('Grain roundness','Grain','Grain length'),('Dough stability time','Quality','Dough rheology')]
import colorsys,hashlib
def colour(name):
    h=int(hashlib.md5(name.encode()).hexdigest(),16)
    for k in range(400):
        hue=((h>>3)+k*37)%360/360; c='#%02x%02x%02x'%tuple(int(255*v) for v in colorsys.hls_to_rgb(hue,0.42+((h>>11)%5)*0.03,0.55))
        if c not in used: used.add(c); return c
ins=[]
for nm,sec,_ in NEWCLS:
    if f'["{nm}",' not in ix: ins.append(f'["{nm}","{colour(nm)}","{sec}"]')
if ins:
    j=ix.index('["Hybrid seed set","#7a62c9","Hybridization"]')+len('["Hybrid seed set","#7a62c9","Hybridization"]')
    ix=ix[:j]+','+','.join(ins)+ix[j:]
open(W+'index.html','w',encoding='utf-8').write(ix)
tot=collections.Counter(r['disease'] for r in NEWREC)
print('new records',len(NEWREC),'| cadmium',cd_n,'Sidhu',sd_n,'(unplaced',sd_un,') Sharma',sh_n,'Zhang',zh_n,'Cao',ca_n,'Lv',lv_n,'Gupta new',gp_new,'(unplaced',gp_un,') enriched',gp_enr,'Cai new',len(cai_new),'| Zhao enriched',zh_enr,'placed from SSR flanks',zh_placed,'| Vasistha',va_n)
print(tot)
placed=sum(1 for r in NEWREC if (r.get('asm') or {}).get('RefSeq v2.1',{}).get('peak') is not None or (r.get('asm') or {}).get('RefSeq v2.1',{}).get('start') is not None)
print('placed on v2.1:',placed,'of',len(NEWREC)); print('new classes added to index.html:',len(ins))
