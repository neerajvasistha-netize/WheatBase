"""Adds the second batch of named major genes (Dec 2026) to web/seed_mg01.json and web/seed_ab01.json.
Positions: Ensembl Plants (RefSeq v1.0/v1.1 gene models) for genes with a published TraesCS ID,
NCBI GCF_018294505.1 (RefSeq v2.1) for genes found by exact NCBI symbol/alias/description."""
import json,gzip,os
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','web')+'/'
c=json.load(gzip.open(os.path.join(W,'..','curation','liftover_tools','_ref_cache.json.gz'),'rt'))['v21']
CUR1="curated cloned gene (Dec 2026): gene model position from Ensembl Plants (IWGSC RefSeq v1.0 / v1.1 annotation), identity checked against the published gene ID or the Ensembl gene name"
CUR2="curated cloned gene (Dec 2026): gene position from the NCBI Triticum aestivum annotation of IWGSC RefSeq v2.1 (GCF_018294505.1), identity checked against the NCBI gene symbol/alias; RefSeq v1.0 position converted from v2.1"
SRC={
 "MG_Ford2018":("Ford BA, Foo E, Sharwood R, et al. (2018) Rht18 semidwarfism in wheat is due to increased GA 2-oxidaseA9 expression and reduced GA content. Plant Physiology 177:168-180","10.1104/pp.18.00023","Ford et al. (2018)","Plant height"),
 "MG_Zhang2023":("Zhang J, Li C, Zhang W, et al. (2023) Wheat plant height locus RHT25 encodes a PLATZ transcription factor that interacts with DELLA (RHT1). Proceedings of the National Academy of Sciences 120:e2300203120","10.1073/pnas.2300203120","Zhang et al. (2023)","Plant height"),
 "MG_Ma2016":("Ma L, Li T, Hao C, et al. (2016) TaGS5-3A, a grain size gene selected during wheat improvement for larger kernel and yield. Plant Biotechnology Journal 14:1269-1280","10.1111/pbi.12492","Ma et al. (2016)","Spike and grain morphology"),
 "MG_Yang2019":("Yang J, Zhou Y, Zhang Y, et al. (2019) Cloning, characterization of TaGS3 and identification of allelic variation associated with kernel traits in wheat (Triticum aestivum L.). BMC Genetics 20:98","10.1186/s12863-019-0800-6","Yang et al. (2019)","Spike and grain morphology"),
 "MG_Yan2019":("Yan X, Zhao L, Ren Y, et al. (2019) Genome-wide association study revealed that the TaGW8 gene was associated with kernel size in Chinese bread wheat. Scientific Reports 9:2702","10.1038/s41598-019-38570-2","Yan et al. (2019)","Spike and grain morphology"),
 "MG_Zhang2012":("Zhang L, Zhao YL, Gao LF, et al. (2012) TaCKX6-D1, the ortholog of rice OsCKX2, is associated with grain weight in hexaploid wheat. New Phytologist 195:574-584","10.1111/j.1469-8137.2012.04194.x","Zhang et al. (2012)","Yield and yield components"),
 "MG_Hou2014":("Hou J, Jiang Q, Hao C, et al. (2014) Global selection on sucrose synthase haplotypes during a century of wheat breeding. Plant Physiology 164:1918-1929","10.1104/pp.113.232454","Hou et al. (2014)","Yield and yield components"),
 "MG_Jiang2011":("Jiang Q, Hou J, Hao C, et al. (2011) The wheat (T. aestivum) sucrose synthase 2 gene (TaSus2) active in endosperm development is associated with yield traits. Functional & Integrative Genomics 11:49-61","10.1007/s10142-010-0188-x","Jiang et al. (2011)","Yield and yield components"),
}
# (name, source, chr, start, end, id text, evidence, extra note)
V1=[
 ("Rht18 (GA2oxA9)","MG_Ford2018","6A",413732327,413735532,"TraesCS6A02G221900","Gibberellin 2-oxidase gene GA2oxA9; the dominant Rht18 allele raises its expression in elongating tissue, lowering bioactive GA and plant height (GA-sensitive semidwarf)","Gene ID TraesCS6A01G221900 as in Ford et al. (2018, Fig. 4). Same gene as Rht24 (TaGA2ox-A9, record MG-0029): Rht18 and Rht24 are different alleles of GA2oxA9 and are not allelic in mapping studies."),
 ("Rht25 (TaPLATZ-A1)","MG_Zhang2023","6A",145651357,145654637,"TraesCS6A02G156600","PLATZ transcription factor that interacts with the DELLA protein RHT1; loss-of-function and natural Rht25b alleles reduce plant height",""),
 ("TaGS5-3A","MG_Ma2016","3A",384197972,384201035,"TraesCS3A02G212900","Serine carboxypeptidase orthologous to rice GS5; the TaGS5-3A-T allele gives larger kernels and higher thousand-kernel weight and was selected during wheat improvement","Gene ID as in the funRiceGenes/FunPlantGenes entry for TaGS5-3A (TraesCS3A01G212900)."),
 ("TaGS3-4A","MG_Yang2019","4A",733693080,733695651,"TraesCS4A02G474000","Atypical G-protein gamma subunit orthologous to rice GS3; allelic variation associated with kernel size and weight","One of the three wheat GS3 homoeologues listed by Yang et al. (2019, Fig. 2). 4AL carries the B-genome homoeologue (4AL/7BS translocation)."),
 ("TaGS3-7A","MG_Yang2019","7A",7598040,7600527,"TraesCS7A02G017700","Atypical G-protein gamma subunit orthologous to rice GS3; allelic variation associated with kernel size and weight","One of the three wheat GS3 homoeologues listed by Yang et al. (2019, Fig. 2)."),
 ("TaGS3-7D","MG_Yang2019","7D",6483046,6485989,"TraesCS7D02G015000","Atypical G-protein gamma subunit orthologous to rice GS3; allelic variation associated with kernel size and weight","One of the three wheat GS3 homoeologues listed by Yang et al. (2019, Fig. 2)."),
]
V21=[
 ("TaGW8-B1","MG_Yan2019","7B",227778461,227784113,"NCBI LOC123159884 (aliases GW8-B1, GW8-B1a, GW8-B1b)","SQUAMOSA promoter-binding-like (SPL) transcription factor orthologous to rice GW8/OsSPL16; the TaGW8-B1a allele (no 276-bp intron InDel) gives wider, heavier kernels",""),
 ("TaCKX6-D1","MG_Zhang2012","3D",107232991,107237194,"NCBI LOC123074281 (alias CKX6-D1)","Cytokinin oxidase/dehydrogenase gene orthologous to rice OsCKX2 (Gn1a); haplotypes associated with grain weight",""),
 ("TaSus1-7A","MG_Hou2014","7A",118886158,118891487,"NCBI LOC123151259 (sucrose synthase 1, alias ss1)","Sucrose synthase 1 (first step from sucrose to starch in the endosperm); haplotypes associated with thousand-kernel weight and selected during breeding","The 7D homoeologue was not added: NCBI lists two 7D sucrose synthase 1 genes and neither carries a TaSus1 alias."),
 ("TaSus1-7B","MG_Hou2014","7B",71507922,71513229,"NCBI LOC543390 (sucrose synthase 1, alias Ss1)","Sucrose synthase 1 (first step from sucrose to starch in the endosperm); haplotypes associated with thousand-kernel weight and selected during breeding",""),
 ("TaSus2-2A","MG_Jiang2011","2A",125763398,125769410,"NCBI LOC123187938 (sucrose synthase 2)","Sucrose synthase 2, active in endosperm development; TaSus2-2B haplotype Hap-H is associated with higher thousand-kernel weight","Homoeologues mapped to 2A, 2B and 2D by Jiang et al. (2011)."),
 ("TaSus2-2B","MG_Jiang2011","2B",179143648,179149729,"NCBI LOC542972 (sucrose synthase 2)","Sucrose synthase 2, active in endosperm development; TaSus2-2B haplotype Hap-H is associated with higher thousand-kernel weight","Homoeologues mapped to 2A, 2B and 2D by Jiang et al. (2011)."),
 ("TaSus2-2D","MG_Jiang2011","2D",121414262,121420723,"NCBI LOC123052082 (sucrose synthase 2)","Sucrose synthase 2, active in endosperm development; TaSus2-2B haplotype Hap-H is associated with higher thousand-kernel weight","Homoeologues mapped to 2A, 2B and 2D by Jiang et al. (2011)."),
]
mg=json.load(open(W+'seed_mg01.json')); ab=json.load(open(W+'seed_ab01.json'))
have={r['name'] for r in mg['reports']}
k=max(int(r['id'][3:]) for r in mg['reports'])
cnt={}
def add(rec):
    global k
    if rec['name'] in have: return
    k+=1; rec['id']=f"MG-{k:04d}"; mg['reports'].append(rec); cnt[rec['source']]=cnt.get(rec['source'],0)+1
for nm,src,ch,s,e,gid,fn,extra in V1:
    v=c[gid]; sh=SRC[src][2]
    add({"id":"","name":nm,"cls":"CG","disease":SRC[src][3],"chr":ch,"start":round(s/1e6,6),"end":round(e/1e6,6),"peak":None,"ref":"RefSeq v1.0","marker":"","pve":"","stat":"","source":src,"grade":"A","curation":CUR1,"evidence":fn,
         "note":f"{gid} ({ch}:{s:,}-{e:,} bp, RefSeq v1.0). {fn}. {extra+' ' if extra else ''}Named in the owner's major-gene sheet (Dec 2026). See {sh}.",
         "asm":{"RefSeq v2.1":{"chr":v[0],"flag":"ok","start":round(v[1],3),"end":round(v[1],3)}}})
for nm,src,ch,s,e,ids,fn,extra in V21:
    sh=SRC[src][2]
    add({"id":"","name":nm,"cls":"CG","disease":SRC[src][3],"chr":ch,"start":round(s/1e6,6),"end":round(e/1e6,6),"peak":None,"ref":"RefSeq v2.1","marker":"","pve":"","stat":"","source":src,"grade":"A","curation":CUR2,"evidence":fn,
         "note":f"{ids} ({ch}:{s:,}-{e:,} bp, RefSeq v2.1). {fn}. {extra+' ' if extra else ''}Named in the owner's major-gene sheet (Dec 2026). See {sh}.",
         "asm":{"RefSeq v2.1":{"chr":ch,"flag":"as_reported","start":round(s/1e6,3),"end":round(e/1e6,3)}}})
pa={r['id'] for r in ab['reports']}
for src,(cit,doi,sh,tr) in SRC.items():
    mg['sources'].setdefault(src,{"citation":f"{cit} https://doi.org/{doi}","url":f"https://doi.org/{doi}","short":sh})
    if 'PA_'+src not in pa and cnt.get(src):
        title=cit.split(') ',1)[1]
        n=cnt[src]
        ab['reports'].append({"id":"PA_"+src,"disease":tr,"type":"Gene","authors":sh,"title":title,"journal":"","link":f"https://doi.org/{doi}","check":"S","in_atlas":True,"status":"Added to atlas","assignee":"","where":"","notes":f"{n} cloned gene record{'s' if n>1 else ''}"})
for f,d in (('seed_mg01.json',mg),('seed_ab01.json',ab)):
    raw=open(W+f).read(); compact=raw.count('\n')<5 and ', ' not in raw[:2000]
    json.dump(d,open(W+f,'w'),ensure_ascii=False,**({'separators':(',',':')} if compact else {}))
print(cnt, k)
