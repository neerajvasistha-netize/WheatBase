"""Major genes explorer, all traits (26 Dec 2026), third batch.
1. Corrects the generalised trait labels of 14 records in web/seed_mg01.json ('Spike and grain traits (trait not stated)', 'Yield components (trait
   not stated)', 'Grain quality', 'Spike length' for TaGW8-B1, 'Gluten strength and content') from the abstracts of the source papers.
2. Adds cloned genes with a verifiable position and a named trait as web/seed_mg02.json (MG-0046 ...), plus PA_ entries in web/seed_ab01.json.
Positions: NCBI Gene (GCF_018294505.1, IWGSC RefSeq v2.1) for genes found by exact symbol/alias; IWGSC v1.1 gene models (liftover_tools/_ref_cache.json.gz
midpoint, gene length from web/gb/genes_<chr>.json) for genes whose paper gives a TraesCS ID. RefSeq v1.0/v2.1 and the 13 cultivars through relift.fix.
Run: python3 -I curation/major_genes_all_traits_dec26_2026/add_major_genes_batch3.py"""
import json,gzip,os,sys,re
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); W=os.path.join(ROOT,'web')+'/'
sys.path.insert(0,os.path.join(ROOT,'curation','pangenome_anchors_dec2026'))
import relift as R
cache=json.load(gzip.open(os.path.join(ROOT,'curation','liftover_tools','_ref_cache.json.gz'),'rt')); REF=cache['ref']; V21C=cache['v21']
V11TO21={}
for ln in gzip.open(os.path.join(ROOT,'curation','liftover_tools','v11_to_v21_HC.tsv.gz'),'rt'):
    a=ln.split()
    if len(a)>=2: V11TO21.setdefault(a[0],a[1])
GL={}
def glen(g):
    ch=g[7:9]
    if ch not in GL: GL[ch]={e[0]:e[2] for e in json.load(open(W+f'gb/genes_{ch}.json'))}
    return GL[ch][int(g[-6:])]
SP="Triticum aestivum (bread wheat)"
CUR1=("curated cloned gene (Dec 2026): position of the IWGSC v1.1 gene model on RefSeq v1.0 (gene midpoint from the v1.1 liftover cache, gene length from the "
      "v1.1 annotation), RefSeq v2.1 from the same cache; gene identity from the TraesCS ID printed in the source paper")
CUR2=("curated cloned gene (Dec 2026): gene position from the NCBI Triticum aestivum annotation of IWGSC RefSeq v2.1 (GCF_018294505.1), identity checked against the "
      "NCBI gene symbol/alias; RefSeq v1.0 position converted from v2.1")
# source key -> (citation, doi, short, first trait)
SRC={
 "MG_Bednarek2012":("Bednarek J, Boulaflous A, Girousse C, et al. (2012) Down-regulation of the TaGW2 gene by RNA interference results in decreased grain size and weight in wheat. Journal of Experimental Botany 63:5945-5955","10.1093/jxb/ers249","Bednarek et al. (2012)","Kernel size"),
 "MG_Liu2020DA1":("Liu H, Li H, Hao C, et al. (2020) TaDA1, a conserved negative regulator of kernel size, has an additive effect with TaGW2 in common wheat (Triticum aestivum L.). Plant Biotechnology Journal 18:1330-1342","10.1111/pbi.13298","Liu et al. (2020)","Kernel size"),
 "MG_Dobrovolskaya2015":("Dobrovolskaya O, Pont C, Sibout R, et al. (2015) FRIZZY PANICLE drives supernumerary spikelets in bread wheat. Plant Physiology 167:189-199","10.1104/pp.114.250043","Dobrovolskaya et al. (2015)","Supernumerary spikelets"),
 "MG_Tucker2017":("Tucker EJ, Baumann U, Kouidri A, et al. (2017) Molecular identification of the wheat male fertility gene Ms1 and its prospects for hybrid breeding. Nature Communications 8:869","10.1038/s41467-017-00945-2","Tucker et al. (2017)","Male sterility"),
 "MG_Wang2017":("Wang Z, Li J, Chen S, et al. (2017) Poaceae-specific MS1 encodes a phospholipid-binding protein for male fertility in bread wheat. Proceedings of the National Academy of Sciences 114:12614-12619","10.1073/pnas.1715570114","Wang et al. (2017)","Male sterility"),
 "MG_He2008":("He XY, Zhang YL, He ZH, et al. (2008) Characterization of phytoene synthase 1 gene (Psy1) located on common wheat chromosome 7A and development of a functional marker. Theoretical and Applied Genetics 116:213-221","10.1007/s00122-007-0660-8","He et al. (2008)","Yellow pigment content"),
 "MG_Slade2012":("Slade AJ, McGuire C, Loeffler D, et al. (2012) Development of high amylose wheat through TILLING. BMC Plant Biology 12:69","10.1186/1471-2229-12-69","Slade et al. (2012)","Amylose content"),
 "MG_Yang2007":("Yang Y, Zhao XL, Xia LQ, et al. (2007) Development and validation of a Viviparous-1 STS marker for pre-harvest sprouting tolerance in Chinese wheats. Theoretical and Applied Genetics 115:971-980","10.1007/s00122-007-0624-z","Yang et al. (2007)","Pre-harvest sprouting"),
 "MG_Liu2023TPP":("Liu H, Si X, Wang Z, et al. (2023) TaTPP-7A positively feedback regulates grain filling and wheat grain yield through T6P-SnRK1 signalling pathway and sugar-ABA interaction. Plant Biotechnology Journal 21:1159-1175","10.1111/pbi.14025","Liu et al. (2023a)","Thousand grain weight"),
 "MG_Liu2023SPL":("Liu Y, Chen J, Yin C, et al. (2023) A high-resolution genotype-phenotype map identifies the TaSPL17 controlling grain number and size in wheat. Genome Biology 24:196","10.1186/s13059-023-03044-2","Liu et al. (2023b)","Grain number per spike"),
 "MG_Gao2021":("Gao Y, An K, Guo W, et al. (2021) The endosperm-specific transcription factor TaNAC019 regulates glutenin and starch accumulation and its elite allele improves wheat grain quality. The Plant Cell 33:603-622","10.1093/plcell/koaa040","Gao et al. (2021)","Grain gluten content"),
 "MG_Zhang2025":("Zhang Y, Liu H, Wang Y, et al. (2025) TaFT-D1 positively regulates grain weight by acting as a coactivator of TaFDL2 in wheat. Plant Biotechnology Journal 23:2207-2223","10.1111/pbi.70032","Zhang et al. (2025)","Thousand grain weight"),
 "MG_Li2025":("Li S, Liu G, Wu Z, et al. (2025) The TaMYB44-TaMYB1 module regulates grain amylose biosynthesis and flour viscosity in wheat. Plant Communications 6:101461","10.1016/j.xplc.2025.101461","Li et al. (2025)","Amylose content"),
}
# ---- 1. generalised trait labels in seed_mg01.json: id -> (new trait, trait text, evidence/note sentence, sentence to replace)
FIX={
 "MG-0010":("Threshability","Free-threshing character (threshability)","Trait: free-threshing character (threshability); the Q gene also affects glume shape and tenacity, rachis fragility, spike length, plant height and spike emergence time (abstract of Simons et al. 2006).","Major gene for spike and grain morphology; see Simons et al. (2006)."),
 "MG-0016":("Thousand grain weight","Thousand grain weight","RING-type E3 ubiquitin ligase orthologous to rice GW2; haplotype Hap-6A-A is associated with wider grains and higher thousand-grain weight","Major gene for yield and yield components; see Su et al. (2011)."),
 "MG-0035":("Kernel size","Kernel size","Trait: kernel (grain) size; TaGS5-3A-T is associated with larger grain size and higher thousand-kernel weight (abstract of Ma et al. 2016).",None),
 "MG-0036":("Thousand grain weight","Thousand grain weight","Trait: grain weight; the TaGS3-7A-A allele is associated with higher grain weight in the same study (abstract of Yang et al. 2019).",None),
 "MG-0038":("Thousand grain weight","Thousand grain weight","Trait: grain weight; the TaGS3-7A-A allele is associated with higher grain weight in the same study (abstract of Yang et al. 2019).",None),
 "MG-0039":("Kernel size","Kernel size","Trait: kernel size (title and abstract of Yan et al. 2019); TaGW8-B1a gives wider and longer kernels and higher thousand-kernel weight.","Trait class changed from Spike and grain morphology to Spike length (from the trait text; Dec 2026)."),
 "MG-0040":("Thousand grain weight","Thousand grain weight","Trait: 1000-grain weight (abstract of Zhang et al. 2012); haplotype a is associated with higher grain weight.",None),
 "MG-0041":("Thousand grain weight","Thousand grain weight","Trait: thousand-kernel weight (abstract of Hou et al. 2014).",None),
 "MG-0042":("Thousand grain weight","Thousand grain weight","Trait: thousand-kernel weight (abstract of Hou et al. 2014).",None),
 "MG-0043":("Thousand grain weight","Thousand grain weight","Trait: 1,000 grain weight (abstract of Jiang et al. 2011; the associated haplotypes are at TaSus2-2B, the 2A and 2D copies showed no diversity).",None),
 "MG-0044":("Thousand grain weight","Thousand grain weight","Trait: 1,000 grain weight (abstract of Jiang et al. 2011); Hap-H of TaSus2-2B is associated with 4.26 g higher grain weight.",None),
 "MG-0045":("Thousand grain weight","Thousand grain weight","Trait: 1,000 grain weight (abstract of Jiang et al. 2011; the associated haplotypes are at TaSus2-2B, the 2A and 2D copies showed no diversity).",None),
 "MG-0020":("Gluten strength","Gluten strength (dough strength)","Trait: dough and gluten strength, bread-making quality (Payne 1987).",None),
 "MG-0021":("Gluten strength","Gluten strength","Trait: gluten strength (Payne 1987).",None),
 "MG-0022":("Gluten strength","Gluten strength (dough strength)","Trait: dough and gluten strength, bread-making quality (Payne 1987).",None),
 "MG-0031":("Grain protein content","Grain protein content","Trait: grain protein content (NAM gene family studied by Uauy et al. 2006, who cloned NAM-B1 and its homoeologue NAM-A1).",None),
}
mg=json.load(open(W+'seed_mg01.json')); n_fix=0
for r in mg['reports']:
    f=FIX.get(r['id'])
    if not f: continue
    new,tr,sent,old=f
    if r['disease']==new: continue
    r.setdefault('_disease_was',r['disease']); r['disease']=new; r['trait']=tr; r['trait_kind']='named'
    if r['id']=='MG-0016': r['evidence']=sent; r['note']=r['note'].replace(old,'Trait: thousand-grain weight (Su et al. 2011).').replace('RING-type E3 ubiquitin ligase; negative regulator of grain width and weight',sent)
    elif old and old in r['note']: r['note']=r['note'].replace(old,sent)
    else: r['note']=r['note'].rstrip()+' '+sent
    n_fix+=1
print('generalised MG records relabelled',n_fix)
# ---- 2. new genes
# V21: (name, src, chr, start, end, ids, function text, extra, trait)
V21=[
 ("TaGW2-6B","MG_Bednarek2012","6B",299892022,299909517,"NCBI LOC123137004 (aliases GW2-B, GW2B)","RING-type E3 ubiquitin ligase gene, B-genome homoeologue of TaGW2; RNAi knockdown of TaGW2 decreased grain size-related dimensions and endosperm cell number","Bednarek et al. (2012) analysed TaGW2 homoeologues in the A, B and D genomes (TaGW2-A and -D act in both the division and late grain-filling phases).","Kernel size"),
 ("TaGW2-6D","MG_Bednarek2012","6D",197268563,197277812,"NCBI LOC123144446 (alias GW2D)","RING-type E3 ubiquitin ligase gene, D-genome homoeologue of TaGW2; RNAi knockdown of TaGW2 decreased grain size-related dimensions and endosperm cell number","Bednarek et al. (2012) analysed TaGW2 homoeologues in the A, B and D genomes.","Kernel size"),
 ("TaDA1-A","MG_Liu2020DA1","2A",8319583,8327712,"NCBI LOC123186964 (alias DA1)","Ubiquitin-binding protein gene, conserved negative regulator of kernel size; overexpression decreased kernel size and weight, RNAi increased them; haplotype TaDA1-A-HapI gives larger kernels","TaDA1-A interacts with TaGW2-B and the two have an additive effect on kernel weight (Liu et al. 2020).","Kernel size"),
 ("WFZP-A","MG_Dobrovolskaya2015","2A",71582658,71583950,"NCBI LOC123184775 (alias WFZP-A)","Wheat FRIZZY PANICLE gene, an APETALA2/Ethylene Response Factor transcription factor that drives the supernumerary spikelet trait","Homoeologues of WFZP are on group 2 chromosomes (Dobrovolskaya et al. 2015).","Supernumerary spikelets"),
 ("WFZP-D","MG_Dobrovolskaya2015","2D",69940164,69941624,"NCBI LOC123048754 (alias WFZP-D)","Wheat FRIZZY PANICLE gene, an APETALA2/Ethylene Response Factor transcription factor that drives the supernumerary spikelet trait","Homoeologues of WFZP are on group 2 chromosomes (Dobrovolskaya et al. 2015).","Supernumerary spikelets"),
 ("Ms1","MG_Tucker2017","4B",14866344,14868593,"NCBI LOC123094216 (alias Ms1)","Male fertility gene Ms1 (4BS), encoding a glycosylphosphatidylinositol-anchored lipid transfer protein needed for pollen exine development; Ms1 completely restores fertility to the dominant male-sterile mutant ms1d","Ms1 is proposed for large-scale production of male-sterile female lines for hybrid wheat seed (Tucker et al. 2017).","Male sterility"),
 ("Ms1","MG_Wang2017","4B",14866344,14868593,"NCBI LOC123094216 (alias Ms1)","Male Sterility 1 (Ms1), a Poaceae-specific gene expressed in microsporocytes and essential for microgametogenesis; only the B-subgenome copy is expressed in hexaploid wheat (the A and D copies are epigenetically silenced); the protein binds phospholipids in plastid and mitochondrial membranes","Cloned independently of Tucker et al. (2017).","Male sterility"),
 ("Psy1-A1","MG_He2008","7A",735886118,735890745,"NCBI LOC123149840 (aliases Psy-A1, Psy1)","Phytoene synthase 1 gene Psy-A1 on 7AL; co-segregates with the functional marker YP7A and explains 20-28% of the variance in grain yellow pigment content","Psy-A1 is linked to Xwmc809 on 7AL (5.8 cM); the marker YP7A was validated in 217 Chinese wheat cultivars and lines (He et al. 2008).","Yellow pigment content"),
 ("SBEIIa-A","MG_Slade2012","2A",508101332,508111734,"NCBI LOC543419 (starch branching enzyme IIa)","Starch branching enzyme IIa (SBEIIa) gene; combining TILLING mutations in the A, B and D homoeologues gave bread wheat lines with 47-55% amylose and elevated resistant starch","Slade et al. (2012) combined mutant SBEIIa alleles of the three genomes.","Amylose content"),
 ("SBEIIa-B","MG_Slade2012","2B",451019848,451030577,"NCBI LOC123045387 (starch branching enzyme IIa)","Starch branching enzyme IIa (SBEIIa) gene; combining TILLING mutations in the A, B and D homoeologues gave bread wheat lines with 47-55% amylose and elevated resistant starch","Slade et al. (2012) combined mutant SBEIIa alleles of the three genomes.","Amylose content"),
 ("SBEIIa-D","MG_Slade2012","2D",375318107,375328624,"NCBI LOC123053226 (starch branching enzyme IIa)","Starch branching enzyme IIa (SBEIIa) gene; combining TILLING mutations in the A, B and D homoeologues gave bread wheat lines with 47-55% amylose and elevated resistant starch","Slade et al. (2012) combined mutant SBEIIa alleles of the three genomes.","Amylose content"),
 ("Vp-1B","MG_Yang2007","3B",708262541,708266971,"NCBI LOC542788 (alias Vp-1B)","Viviparous-1 gene on 3BL; the intron insertion (Vp-1Bb) and deletion (Vp-1Bc) alleles increase correctly spliced transcripts and are associated with pre-harvest sprouting tolerance, detected with the STS marker Vp1B3","The Vp1B3 marker was validated in 89 white-grained Chinese cultivars and lines (Yang et al. 2007).","Pre-harvest sprouting"),
]
# V1: (name, src, chr, TraesCS v1.1 ID, function text, extra, trait)
V1=[
 ("TaTPP-7A","MG_Liu2023TPP","7A","TraesCS7A02G180800","Trehalose-6-phosphate phosphatase gene expressed in developing grains; overexpression increased thousand-kernel weight and yield and changed starch synthesis and senescence-related gene expression","Candidate located at 135.0 Mb on CS RefSeq v1.0 by GWAS (Wmc17 region of 7AS) and BSR-seq (Liu et al. 2023a).","Thousand grain weight"),
 ("TaFT-D1","MG_Zhang2025","7D","TraesCS7D02G111600","FLOWERING LOCUS T-like PEBP gene (TaFT-D1); a one-bp InDel in exon 3 is associated with grain weight, knockout reduced grain size and weight, and the TaFT-D1(G) allele is correlated with greater thousand-grain weight and earlier heading","TaFT-D1 interacts with TaFDL2 (Zhang et al. 2025).","Thousand grain weight"),
 ("TaSPL17-A","MG_Liu2023SPL","7A","TraesCS7A02G246500","SQUAMOSA promoter-binding-like transcription factor gene identified by GWAS of 27 spike morphology traits; knockout lines were scored for grain number per spike and thousand-grain weight; TaSPL17 positively controls grain size and number","The B and D homoeologues (TraesCS7B02G144900, TraesCS7D02G245200) are barely expressed during spikelet and floret initiation (Liu et al. 2023b).","Grain number per spike"),
 ("TaSPL17-A","MG_Liu2023SPL","7A","TraesCS7A02G246500","SQUAMOSA promoter-binding-like transcription factor gene identified by GWAS of 27 spike morphology traits; knockout lines were scored for grain number per spike and thousand-grain weight; TaSPL17 positively controls grain size and number","The B and D homoeologues (TraesCS7B02G144900, TraesCS7D02G245200) are barely expressed during spikelet and floret initiation (Liu et al. 2023b).","Thousand grain weight"),
 ("TaNAC019-A","MG_Gao2021","3A","TraesCS3A02G077900","Endosperm-specific NAC transcription factor gene; triple knock-out of the three TaNAC019 homoeologues lowered gluten and starch contents and flour processing quality; it activates HMW-glutenin genes","Homoeologues TaNAC019-B and -D are TraesCS3B02G092800 and TraesCS3D02G078500 (Gao et al. 2021).","Grain gluten content"),
 ("TaNAC019-B","MG_Gao2021","3B","TraesCS3B02G092800","Endosperm-specific NAC transcription factor gene; triple knock-out of the three TaNAC019 homoeologues lowered gluten and starch contents and flour processing quality; the elite allele TaNAC019-BI is associated with flour processing quality","TaNAC019-B is expressed at higher levels than the A and D copies (Gao et al. 2021).","Grain gluten content"),
 ("TaNAC019-D","MG_Gao2021","3D","TraesCS3D02G078500","Endosperm-specific NAC transcription factor gene; triple knock-out of the three TaNAC019 homoeologues lowered gluten and starch contents and flour processing quality","Homoeologue of TaNAC019-A and -B (Gao et al. 2021).","Grain gluten content"),
 ("TaMYB44-A","MG_Li2025","4A","TraesCS4A02G006100","MYB transcription factor gene that binds the TaWx-7A promoter and represses it; knockout of TaMYB44-A/B/D increases grain amylose content, total starch content and swelling power","Located on 4AS (Li et al. 2025).","Amylose content"),
 ("TaMYB44-B","MG_Li2025","4B","TraesCS4B02G299000","MYB transcription factor gene that binds the TaWx-7A promoter and represses it; knockout of TaMYB44-A/B/D increases grain amylose content, total starch content and swelling power","Located on 4BL (Li et al. 2025).","Amylose content"),
 ("TaMYB44-D","MG_Li2025","4D","TraesCS4D02G297900","MYB transcription factor gene that binds the TaWx-7A promoter and represses it (TaMYB44-4D was the Y1H hit); knockout of TaMYB44-A/B/D increases grain amylose content, total starch content and swelling power","Located on 4DL (Li et al. 2025).","Amylose content"),
]
mg2=[]; k=max(int(r['id'][3:]) for r in mg['reports'])
def mk(name,trait,ch,s,e,ref,src,cur,ev,note,asm):
    global k
    k+=1
    return {"id":f"MG-{k:04d}","name":name,"cls":"CG","disease":trait,"chr":ch,"start":round(s,6),"end":round(e,6),"peak":None,"ref":ref,"marker":"","pve":"","stat":"",
            "source":src,"grade":"A","curation":cur,"evidence":ev,"note":note,"asm":asm,"species":SP}
for nm,src,ch,s,e,ids,fn,ex,tr in V21:
    sh=SRC[src][2]
    mg2.append(mk(nm,tr,ch,s/1e6,e/1e6,"RefSeq v2.1",src,CUR2,fn,
        f"{ids} ({ch}:{s:,}-{e:,} bp, RefSeq v2.1). {fn}. {ex} Added for the Major genes explorer (all traits, 26 Dec 2026). See {sh}.",
        {"RefSeq v2.1":{"chr":ch,"flag":"as_reported","start":round(s/1e6,3),"end":round(e/1e6,3)}}))
for nm,src,ch,gid,fn,ex,tr in V1:
    sh=SRC[src][2]; L=glen(gid); m1=REF[gid][1]*1e6; m2=V21C[gid][1]*1e6
    assert REF[gid][0]==ch==V21C[gid][0],gid
    s1=round(m1-(L-1)/2); e1=s1+L-1; s2=m2-(L-1)/2; e2=s2+L-1
    g21=V11TO21.get(gid,'')
    mg2.append(mk(nm,tr,ch,s1/1e6,e1/1e6,"RefSeq v1.0",src,CUR1,fn,
        f"{gid}{' (v2.1 ID '+g21+')' if g21 else ''} ({ch}:{s1:,}-{e1:,} bp, RefSeq v1.0). {fn}. {ex} Added for the Major genes explorer (all traits, 26 Dec 2026). See {sh}.",
        {"RefSeq v2.1":{"chr":ch,"flag":"ok","start":round(s2/1e6,3),"end":round(e2/1e6,3)}}))
cl=0
for r in mg2: cl+=bool(R.fix(r))
print('new gene records',len(mg2),'cultivar lifts',cl)
sources={key:{"citation":f"{c} https://doi.org/{d}","url":f"https://doi.org/{d}","short":sh} for key,(c,d,sh,tr) in SRC.items()}
json.dump({"reports":mg2,"sources":sources},open(W+'seed_mg02.json','w'),ensure_ascii=False,separators=(',',':'))
# seed_mg01: write back in its original format
raw=open(W+'seed_mg01.json').read(); compact=raw.count('\n')<5 and ', ' not in raw[:2000]
json.dump(mg,open(W+'seed_mg01.json','w'),ensure_ascii=False,**({'separators':(',',':')} if compact else {}))
# papers list
ab=json.load(open(W+'seed_ab01.json')); pa={r['id'] for r in ab['reports']}; cnt={}
for r in mg2: cnt[r['source']]=cnt.get(r['source'],0)+1
for src,(cit,doi,sh,tr) in SRC.items():
    if 'PA_'+src in pa: continue
    ab['reports'].append({"id":"PA_"+src,"disease":tr,"type":"Gene","authors":sh,"title":cit.split(') ',1)[1],"journal":"","link":f"https://doi.org/{doi}","check":"S","in_atlas":True,"status":"Added to atlas","assignee":"","where":"","notes":f"{cnt[src]} cloned gene record{'s' if cnt[src]>1 else ''}"})
raw=open(W+'seed_ab01.json').read(); compact=raw.count('\n')<5 and ', ' not in raw[:2000]
json.dump(ab,open(W+'seed_ab01.json','w'),ensure_ascii=False,**({'separators':(',',':')} if compact else {}))
# register the seed file in index.html (fallback seed list)
h=open(W+'index.html',encoding='utf-8').read()
if '"seed_mg02.json"' not in h:
    assert h.count('"seed_hb01.json"')==1
    h=h.replace('"seed_hb01.json"','"seed_hb01.json","seed_mg02.json"'); open(W+'index.html','w',encoding='utf-8').write(h)
print('done',cnt)
