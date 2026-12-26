"""Herbicide traits (26 Dec 2026): Clearfield (imidazolinone) herbicide resistance, Metribuzin tolerance, Herbicide resistance.
Creates web/seed_hb01.json, corrects Xu et al. 2020 (seed_ex19) and Shi et al. 2020 (seed_dx04) records, adds PA_ entries to seed_ab01.json.
Positions: NCBI Gene (GCF_018294505.1, RefSeq v2.1) for the Imi genes; the atlas marker table (RefSeq v1.0) or the papers' own
gene positions for the metribuzin QTL; physical positions printed in the papers for the KASP markers (RefSeq v2.1) and Shi 2020 loci (RefSeq v1.0)."""
import json,os,sys,re
HERE=os.path.dirname(os.path.abspath(__file__)); W=os.path.join(HERE,'..','..','web')+'/'
sys.path.insert(0,os.path.join(HERE,'..','pangenome_anchors_dec2026'))
import relift as R   # loads the anchors (about a minute)
T_CF="Clearfield (imidazolinone) herbicide resistance"; T_MET="Metribuzin tolerance"; T_HR="Herbicide resistance"
SP="Triticum aestivum (bread wheat)"
SRC={
 "HB_PozniakHucl2004":("Pozniak CJ, Hucl PJ (2004) Genetic analysis of imidazolinone resistance in mutation-derived lines of common wheat. Crop Science 44:23-30","10.2135/cropsci2004.0023","Pozniak and Hucl (2004)"),
 "HB_Pozniak2004":("Pozniak CJ, Birk IT, O'Donoughue LS, Menard C, Hucl PJ, Singh BK (2004) Physiological and molecular characterization of mutation-derived imidazolinone resistance in spring wheat. Crop Science 44:1434-1443","10.2135/cropsci2004.1434","Pozniak et al. (2004)"),
 "HB_Bhoite2018":("Bhoite R, Onyemaobi I, Si P, Siddique KHM, Yan G (2018) Identification and validation of QTL and their associated genes for pre-emergent metribuzin tolerance in hexaploid wheat (Triticum aestivum L.). BMC Genetics 19:102","10.1186/s12863-018-0690-z","Bhoite et al. (2018)"),
 "HB_Liu2026":("Liu G, Mullan D, Liu D, Zhang A, Xu L, Liu H, Yan G (2026) Identification of KASP markers and putative genes for herbicide (metribuzin) tolerance in common wheat (Triticum aestivum L.). BMC Plant Biology 26:1728","10.1186/s12870-026-09525-3","Liu et al. (2026)"),
}
SHI="DX_WB_B17_0837"   # Shi et al. (2020), already a source in seed_dx04.json
SHI_CIT={'citation': 'Chaonan Shi, Yueting Zheng, Junyou Geng, Chunyi Liu, He Pei, Yan Ren et al. (2020) Identification of herbicide resistance loci using a genome-wide association study and linkage mapping in Chinese common wheat. The Crop Journal 8:666-675 https://doi.org/10.1016/j.cj.2020.02.004','url':'https://doi.org/10.1016/j.cj.2020.02.004','short':'Shi et al. (2020)'}
CUR_GENE=("curated gene (Dec 2026): gene position from the NCBI Triticum aestivum annotation of IWGSC RefSeq v2.1 (GCF_018294505.1), "
          "identity checked against the NCBI gene alias {al} and the chromosome assignment of the source paper; RefSeq v1.0 position converted from v2.1")
IMI=[ # name, alias, chr, start, end, LOC, source, evidence, extra
 ("Imi1 (AhasL-D1)","imi1","6D",400469697,400471991,"LOC123145358","HB_PozniakHucl2004",
  "Catalytic subunit of acetohydroxyacid synthase (AHAS, acetolactate synthase) on chromosome 6D; the partially dominant mutant allele FS-4 was redesignated Imi1 and confers resistance to imidazolinone herbicides (Clearfield wheat)",
  "Imi1 was designated for the FS-4 allele carried by BW755 and by mutants 1A, 9A, 10A, 16A and one gene of 15A (allelism tests)."),
 ("Imi1 (AhasL-D1)","imi1","6D",400469697,400471991,"LOC123145358","HB_Pozniak2004",
  "Catalytic subunit of AHAS on 6DL; imazethapyr resistance of TealIMI 10A and BW755 is due to a herbicide-resistant AHAS carrying a Ser-to-Asn substitution near the carboxyl terminus",
  "Chromosome assignment by Chinese Spring aneuploid and deletion lines (ahasL-D1 on 6DL)."),
 ("Imi2 (AhasL-B1)","imi2","6B",573510775,573513053,"LOC123138095","HB_PozniakHucl2004",
  "Catalytic subunit of AHAS; the unique imidazolinone-resistance gene of mutant 11A, designated Imi2 (not allelic to Imi1)",
  "Imi2 was designated for the resistance gene of TealIMI 11A."),
 ("Imi2 (AhasL-B1)","imi2","6B",573510775,573513053,"LOC123138095","HB_Pozniak2004",
  "Catalytic subunit of AHAS on 6BL; imazethapyr resistance of TealIMI 11A is due to a herbicide-resistant AHAS carrying a Ser-to-Asn substitution near the carboxyl terminus",
  "Chromosome assignment by Chinese Spring aneuploid and deletion lines (ahasL-B1 on 6BL)."),
 ("Imi3 (AhasL-A1)","imi3","6A",522769355,522771637,"LOC123128257","HB_PozniakHucl2004",
  "Catalytic subunit of AHAS; the second imidazolinone-resistance gene of mutant TealIMI 15A, designated Imi3; resistance of 15A is dominant and additive with Imi1",
  "The 6A position follows the NCBI gene alias imi3; Pozniak et al. (2004) mapped the three AHAS genes to 6AL, 6BL and 6DL."),
]
def asm_v21(ch,s,e,iv):
    res=R.L.lift(ch,min(s,e),max(s,e),R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
    if 'start' in res: o.update({'start':res['start'],'end':res['end']} if iv else {'peak':res['start']})
    if R.beyond('RefSeq v2.1',o.get('chr'),o.get('start'),o.get('end'),o.get('peak')): o={'chr':None,'flag':'unmapped'}
    return o
def rec(name,cls,trait,ch,s,e,ref,marker,pve,stat,src,grade,cur,ev,note,asm=None):
    return {"id":"","name":name,"cls":cls,"disease":trait,"chr":ch,"start":s,"end":e,"peak":None,"ref":ref,"marker":marker,"pve":pve,"stat":stat,
            "source":src,"grade":grade,"curation":cur,"evidence":ev,"note":note,"asm":asm if asm is not None else {},"species":SP}
out=[]
# 1. Clearfield genes
for nm,al,ch,s,e,loc,src,ev,ex in IMI:
    sh=SRC[src][2]
    out.append(rec(nm,"CG",T_CF,ch,round(s/1e6,6),round(e/1e6,6),"RefSeq v2.1","","","",src,"A",CUR_GENE.format(al=al),ev,
      f"NCBI {loc} (alias {al}; {ch}:{s:,}-{e:,} bp, RefSeq v2.1). {ev}. {ex} Naming follows Pozniak and Hucl (2004); later Spanish papers (Jimenez et al. 2016; Dominguez-Mendez et al. 2017) number the genes differently. See {sh}.",
      {"RefSeq v2.1":{"chr":ch,"flag":"as_reported","start":round(s/1e6,3),"end":round(e/1e6,3)}}))
# 2. Bhoite 2018 QTL (ITMI Synthetic W7984 x Opata RILs; SSR flanking markers placed from the atlas marker table, RefSeq v1.0)
CURM="auto (marker positions from the atlas marker table, RefSeq v1.0; placed in silico, Dec 2026)"
B=[ # QTL, trait measure, flank, chr, start, end, LOD, R2, note
 ("Qcci.uwa.1AS","CCI reduction (SPAD chlorophyll content index)","Xgwm136/Xgwm33","1A",7.612,11.023,"3.4","10","Position 12.3 cM; 1-LOD interval 3.9-17.3 cM; additive -0.6 (tolerant-parent allele increases tolerance)."),
 ("Qsns.uwa.1AS","Senescence score (1-10)","Xgwm136/Xgwm33","1A",7.612,11.023,"3.0","8","Position 12.3 cM; additive -0.5."),
 ("Qcci.uwa.2DS","CCI reduction (SPAD chlorophyll content index)","Xgwm210/Xgwm484","2D",50.633,50.633,"4.7","13","Position 21.1 cM; additive +0.7. Only Xgwm484 could be placed on 2D (Xgwm210 resolves to 2A in the marker table), so the QTL is shown at that marker."),
 ("Qsns.uwa.2DS","Senescence score (1-10)","Xgwm210.2/Xgwm484","2D",50.633,50.633,"7.3","20","Position 22.1 cM; additive +0.9. Only Xgwm484 could be placed on 2D, so the QTL is shown at that marker."),
 ("Qcci.uwa.4AL.1","CCI reduction (SPAD chlorophyll content index)","Xbarc170/Xbarc343","4A",607.888,697.588,"5.8","19","Position 52.6 cM; additive -0.8; validated with Xbarc343 in two RIL populations."),
 ("Qsns.uwa.4AL.1","Senescence score (1-10)","Xbarc170/Xbarc343","4A",607.888,697.588,"6.1","17","Position 52.8 cM; additive -0.8."),
 ("Qcci.uwa.4AL.2","CCI reduction (SPAD chlorophyll content index)","Xbarc343/Xgwm350","4A",697.588,697.588,"4.0","12","Position 61.9 cM; additive -0.7. Xgwm350 lies beyond the end of 4A in the marker table, so the QTL is shown at Xbarc343 only."),
 ("Qsns.uwa.4AL.2","Senescence score (1-10)","Xbarc170/Xgwm350","4A",607.888,607.888,"3.4","10","Position 61.9 cM; additive -0.6. Xgwm350 lies beyond the end of 4A in the marker table, so the QTL is shown at Xbarc170 only."),
]
for nm,meas,fl,ch,s,e,lod,r2,nt in B:
    iv=e!=s
    out.append(rec(nm,"QTL",T_MET,ch,s,e,"RefSeq v1.0",fl,r2,"LOD "+lod,"HB_Bhoite2018","C",CURM,"trait as reported: pre-emergent metribuzin tolerance, "+meas,
      f"QTL for metribuzin tolerance reported by Bhoite et al. (2018) in the ITMI Synthetic W7984 x Opata RIL population (CIM, LOD >= 3); trait: {meas}; flanking markers {fl}. {nt} Marker positions from the atlas marker table (RefSeq v1.0); placed in silico. Source: Table 2.",
      {"RefSeq v2.1":asm_v21(ch,s,e,iv)}))
# 3. Liu 2026 KASP markers (RefSeq v2.1 positions printed in Table 5)
for nm,dart,s,e,g,dist in (("H803 (KASP)","DArT 1074803",141868582,141869141,"TraesCS2A03G0371200","2,092 bp"),("H912 (KASP)","DArT 2262912",142719172,142720248,"TraesCS2A03G0372800","404 bp")):
    out.append(rec(nm,"MTA",T_MET,"2A",round(s/1e6,6),round(e/1e6,6),"RefSeq v2.1",dart,"","","HB_Liu2026","A",
      "auto (physical position printed in Table 5 of the source, IWGSC RefSeq v2.1; Dec 2026)","trait as reported: metribuzin tolerance",
      f"KASP marker {nm.split()[0]} (from {dart}) for metribuzin tolerance on 2AS, validated in 20 contrasting RILs, 36 cultivars and their parents; nearest gene {g} ({dist} from the SNP); position {s:,}-{e:,} bp on IWGSC RefSeq v2.1 (Table 5). Both KASP markers lie 0.85 Mb apart near a cluster of IgA Fc receptor-like genes.",
      {"RefSeq v2.1":{"chr":"2A","flag":"as_reported","start":round(s/1e6,3),"end":round(e/1e6,3)}}))
# 4. Shi 2020 loci (positions in Mb as printed in the abstract; RefSeq v1.0, as for the three MTAs already in the atlas)
CURS="auto (physical interval printed in the abstract of the source, Chinese Spring RefSeq v1.0; Dec 2026)"
for nm,cls,ch,s,e,pv,stt,nt in (
 ("gHR-1B","QTL","1B",517,580,"","GWAS","GWAS locus (329 significant SNPs overall, PVE 11.3-27.6%, 15 of them in several environments mainly on 1B, 2D, 5B, 5D, 6D and 7D)."),
 ("gHR-5B","QTL","5B",467,587,"","GWAS","GWAS locus (329 significant SNPs overall, PVE 11.3-27.6%)."),
 ("gHR-7D","QTL","7D",46,52,"","GWAS","GWAS locus (329 significant SNPs overall, PVE 11.3-27.6%)."),
 ("qHR-1B","QTL","1B",554,566,"7.44-8.28","linkage","QTL from linkage mapping in a bi-parental population (PVE 7.44-8.28%); its physical position overlaps gHR-1B."),
):
    out.append(rec(nm,cls,T_HR,ch,float(s),float(e),"RefSeq v1.0","",pv,"",SHI,"B",CURS,"trait as reported: resistance to the herbicides carfentrazone-ethyl and tribenuron-methyl (phytotoxicity of wheat seedlings)",
      f"Herbicide resistance locus reported by Shi et al. (2020): {nt} Resistance to carfentrazone-ethyl and tribenuron-methyl was scored in 697 accessions (three panels) with the wheat 90K and 660K SNP arrays. Interval {s}-{e} Mb as printed in the abstract.",
      {"RefSeq v2.1":asm_v21(ch,float(s),float(e),True)}))
# --- ids, 13 cultivars
seen={r['id'] for f in os.listdir(W) if f.startswith('seed_') for r in (json.load(open(W+f)).get('reports',[]) if f.endswith('.json') else [])}
assert not any(i.startswith('HB-') for i in seen)
for k,r in enumerate(out,1): r['id']=f"HB-{k:04d}"
ch=0
for r in out: ch+=bool(R.fix(r))
print('records',len(out),'cultivar lifts',ch)
sources={k:{"citation":f"{c} https://doi.org/{d}","url":f"https://doi.org/{d}","short":sh} for k,(c,d,sh) in SRC.items()}
sources[SHI]=SHI_CIT
json.dump({"reports":out,"sources":sources},open(W+'seed_hb01.json','w'),ensure_ascii=False,separators=(',',':'))
# --- Xu et al. 2020 (already in the atlas, seed_ex19): trait, positions, R2 and LOD corrected
XU={ # id: (measure, chr, start, end, grade, flank, r2, lod, note)
 "EXB029295":("visual score","6A",416.654584,416.658623,"B","DArT 3957857/3955024","10.83","3.05","Interval: candidate gene TraesCS6A01G222800 (phenylalanine ammonia-lyase; 6A:416,654,584-416,658,623, RefSeq v1.0), which overlaps DArT 3957857 (Table 3)."),
 "EXB029301":("reduction of chlorophyll content","6A",416.654584,416.658623,"B","DArT 3957857/3955024","11.45","5.49","Interval: candidate gene TraesCS6A01G222800 (6A:416,654,584-416,658,623, RefSeq v1.0), which overlaps DArT 3957857 (Table 3); same marker interval as QVS.UWA.6AL and QMCC.UWA.6AL."),
 "EXB029303":("mean chlorophyll content (SPAD) under metribuzin","6A",416.654584,416.658623,"B","DArT 3957857/3955024","8.37","3.22","Interval: candidate gene TraesCS6A01G222800 (6A:416,654,584-416,658,623, RefSeq v1.0), which overlaps DArT 3957857 (Table 3)."),
 "EXB029296":("reduction of chlorophyll content","2A",611.34,611.35615,"B","DArT 1209099 or 1089521 / 1095535","11.39","3.63","Interval: DArT 1095535 (2A:611.34 Mb in the atlas marker table) to the end of candidate gene TraesCS2A01G367800 (cytochrome P450; 2A:611,347,900-611,356,150, RefSeq v1.0), 8,144 bp from the marker (Table 3). The paper names the QTL 2AS although the gene lies at 611 Mb."),
 "EXB029297":("reduction of chlorophyll content","3A",517.99636,574.346,"B","DArT 2253468 / 1091514 or 4988938","9.06","3.91","Interval from the three candidate genes of Table 3 (TraesCS3A01G289400, 3A01G300400 and 3A01G329100; 3A:517,996,360-574,342,550, RefSeq v1.0) to DArT 2253468 (3A:574.346 Mb in the atlas marker table)."),
 "EXB029298":("reduction of chlorophyll content","3B",487.203293,487.22491,"B","DArT 4397950/3034325","7.65","2.87","Interval: candidate gene TraesCS3B01G303100 (ion transport protein; 3B:487,203,293-487,224,910, RefSeq v1.0), which overlaps DArT 3034325 (Table 3). The atlas marker table places DArT 3034325 on 3A, so the paper's own 3B gene position is used."),
 "EXB029299":("reduction of chlorophyll content","4A",None,None,"D","DArT 1765928/995180","8.62","2.6","No physical position: the paper's own gene table puts the two flanking markers on 4A at 4.78 Mb (DArT 995180, TraesCS4A01G007400) and at 717.30 Mb (DArT 1765928, TraesCS4A01G452300), which cannot bound an 11.75 cM interval. Awaiting a physical position."),
 "EXB029300":("reduction of chlorophyll content","5A",575.323152,576.949,"B","DArT 1101715/1017299","11.06","5.27","Interval: candidate gene TraesCS5A01G377600 (5A:575,323,152-575,328,643, RefSeq v1.0; 1,677 bp from DArT 1101715) to DArT 1017299 (5A:576.949 Mb in the atlas marker table)."),
 "EXB029302":("mean chlorophyll content (SPAD) under metribuzin","2D",None,None,"D","DArT 3064546/1219191","8.94","3.3","No physical position: Table 2 gives chromosome 2D, Table 3 of the paper lists the QTL as Qmcc.uwa.2AS, and DArT 3064546 lies on 2A (779.9 Mb) in the atlas marker table. Awaiting a physical position."),
}
ex=json.load(open(W+'seed_ex19.json')); n=0
for r in ex['reports']:
    x=XU.get(r['id'])
    if not x: continue
    meas,chh,s,e,gr,fl,r2,lod,nt=x
    r.setdefault('_disease_was',r['disease']); r['disease']=T_MET
    r['trait']="metribuzin tolerance ("+meas+")"; r['trait_kind']='named'
    r['marker']=fl; r['pve']=r2; r['stat']="LOD "+lod; r['chr']=chh; r['grade']=gr
    r['evidence']="trait as reported: metribuzin tolerance, scored as "+meas
    r['curation']="owner-supplied extraction workbook, Dec 2026 | trait, R2, LOD and position corrected from Tables 2 and 3 of the source (26 Dec 2026)"
    base=r['note'].split(' Position as reported:')[0]
    r['note']=base+f" Trait: metribuzin tolerance, scored as {meas}; flanking markers {fl}; R2 {r2}%, LOD {lod}. {nt} Source: Tables 2 and 3."
    if s is not None:
        r['start'],r['end'],r['peak']=s,e,None; r['asm']={"RefSeq v2.1":asm_v21(chh,s,e,e!=s)}; R.fix(r)
    n+=1
json.dump(ex,open(W+'seed_ex19.json','w'),ensure_ascii=False,separators=(',',':') if open(W+'seed_ex19.json').read().count('\n')<5 else None)
print('Xu records corrected',n)
# --- Shi 2020 MTAs (seed_dx04): trait label
dx=json.load(open(W+'seed_dx04.json')); m=0
for r in dx['reports']:
    if r['id'] in ('DX-11927','DX-11928','DX-11929'):
        r.setdefault('_disease_was',r['disease']); r['disease']=T_HR
        r['evidence']="trait as reported: resistance to carfentrazone-ethyl and tribenuron-methyl (herbicide phytotoxicity of wheat seedlings)"
        r['note']=r['note']+" Trait: herbicide resistance (carfentrazone-ethyl and tribenuron-methyl), stated in the title and abstract of the source (26 Dec 2026)."
        m+=1
json.dump(dx,open(W+'seed_dx04.json','w'),ensure_ascii=False,separators=(',',':') if open(W+'seed_dx04.json').read().count('\n')<5 else None)
print('Shi MTAs relabelled',m)
# --- papers list
ab=json.load(open(W+'seed_ab01.json')); pa={r['id']:r for r in ab['reports']}
cnt={}
for r in out: cnt[r['source']]=cnt.get(r['source'],0)+1
for src,(cit,doi,sh) in SRC.items():
    tr=T_CF if src.startswith('HB_Poz') else T_MET
    if 'PA_'+src not in pa:
        ab['reports'].append({"id":"PA_"+src,"disease":tr,"type":"Gene" if tr==T_CF else "QTL","authors":sh,"title":cit.split(') ',1)[1],"journal":"","link":f"https://doi.org/{doi}","check":"S","in_atlas":True,"status":"Added to atlas","assignee":"","where":"","notes":f"{cnt[src]} records"})
if 'PA_'+SHI not in pa:
    ab['reports'].append({"id":"PA_"+SHI,"disease":T_HR,"type":"QTL","authors":"Shi et al. (2020)","title":"Identification of herbicide resistance loci using a genome-wide association study and linkage mapping in Chinese common wheat. The Crop Journal 8:666-675","journal":"","link":"https://doi.org/10.1016/j.cj.2020.02.004","check":"S","in_atlas":True,"status":"Added to atlas","assignee":"","where":"","notes":"4 locus records and 3 marker records"})
pe=pa.get('PA_EX_10_3389_FPLS_2020_573439')
if pe: pe['disease']=T_MET
raw=open(W+'seed_ab01.json').read(); compact=raw.count('\n')<5
json.dump(ab,open(W+'seed_ab01.json','w'),ensure_ascii=False,**({'separators':(',',':')} if compact else {}))
print('done')
