"""Major genes explorer, batch 5 (30 Dec 2026): gene-reference papers downloaded on 30 Dec 2026 (WheatBase_gene_references_publisher_wise.csv) that had no gene record yet.
1. Adds web/seed_mg06.json (MG-0113 ...): one record per paper, gene and trait.
   Positions: RefSeq v2.1 coordinates from NCBI Gene (GCF_018294505.1, ncbi_positions.json), where the gene is tied to the paper by a GenBank accession quoted in the paper
   (NCBI nucleotide-to-Gene link) or by the gene name used in the paper; the same coordinates as the existing record for a gene that is already in the atlas (Ppo-D1);
   the bread wheat orthologue for a locus mapped in Triticum monococcum (ELF3-A1); chromosome-only records where the paper gives no gene that can be placed.
   RefSeq v1.0 and the 13 cultivar assemblies through relift.fix.
2. Adds PA_ entries for the new sources to web/seed_ab01.json (citations from Crossref, crossref_meta.json); the two rice papers (Wang et al. 2015, ng.3352 and ng.3346) get PA_
   entries as background for the TaGW7 records.
3. Appends the new information to existing records: Vrn-A1 (Zhu et al. 2014: FR-A2 interaction) and the nine TaGW7 records (rice background, Wang et al. 2015).
4. Adds the trait class 'Frost tolerance' (section Abiotic) to the DIS list and registers seed_mg06.json in index.html.
Massa et al. (2007, 10.1007/s00122-007-0514-4) describes the PPO gene family by sequence and gives no chromosome location: no record.
Tools: Python 3.13, NCBI E-utilities (elink, esummary; accessed 30 Dec 2026), Crossref REST, relift.py (anchor-gene liftover).
Run: python3 -I curation/major_genes_update_dec30_2026/add_major_genes_batch5.py"""
import json,gzip,os,sys,re,collections,colorsys,hashlib,html
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); W=os.path.join(ROOT,'web')+'/'
sys.path.insert(0,os.path.join(ROOT,'curation','pangenome_anchors_dec2026'))
import relift as R
NC=json.load(open(os.path.join(HERE,'ncbi_positions.json')))['genes']
META=json.load(open(os.path.join(HERE,'crossref_meta.json')))
for _m in META.values():
    _m['title']=re.sub(r'\s+([\-\u2010\u2011\u2013])',r'\1',html.unescape(_m['title'])); _m['journal']=html.unescape(_m['journal'])
SP="Triticum aestivum (bread wheat)"; SPM="Triticum monococcum (einkorn wheat)"
def initials(g): return ''.join(p[0] for p in re.split(r'[\s.\-]+',g) if p)
def cite(k):
    m=META[k]; au=[f"{f} {initials(g)}" for f,g in m['authors']]
    a=', '.join(au) if len(au)<=3 else ', '.join(au[:3])+', et al.'
    pg=m.get('page'); vol=m.get('volume')
    tail=f"{m['journal']} {vol}"+(f":{pg}" if pg else '')
    return f"{a} ({m['year']}) {m['title']}. {tail}", m['doi'], f"{m['authors'][0][0]} et al. ({m['year']})"
def short(k):
    m=META[k]; return f"{m['authors'][0][0]} et al. ({m['year']})"
# ---------------------------------------------------------------- curation texts
D="30 Dec 2026"
CUR_ACC=(f"curated gene ({D}): gene position from NCBI Gene (IWGSC RefSeq v2.1 annotation, GCF_018294505.1); identity matched through the GenBank accession(s) quoted in the source paper "
         "(NCBI nucleotide-to-Gene link); RefSeq v1.0 position converted from v2.1")
CUR_NAME=(f"curated gene ({D}): gene position from NCBI Gene (IWGSC RefSeq v2.1 annotation, GCF_018294505.1); identity matched to the gene name used in the source paper "
          "(NCBI gene symbol or alias); RefSeq v1.0 position converted from v2.1")
CUR_ORTH=(f"curated gene ({D}): the source paper maps the locus in Triticum monococcum; the record shows the position of the bread wheat orthologue in Chinese Spring (NCBI Gene, IWGSC RefSeq "
          "v2.1 annotation, GCF_018294505.1), matched by gene name; RefSeq v1.0 position converted from v2.1")
CUR_SAME=(f"curated gene ({D}): same gene and position as the existing Ppo-D1 record (IWGSC RefSeq v2.1 annotation); identity matched through the GenBank accessions quoted in the source "
          "paper (NCBI nucleotide-to-Gene link to LOC543131); RefSeq v1.0 position converted from v2.1")
CUR_CHR=(f"curated gene ({D}): chromosome from the source paper; no verifiable RefSeq coordinate could be assigned, so this is a chromosome-only record")
FOOT=f"Added for the Major genes explorer (gene-reference papers downloaded {D})."
n0=0
for f in ('seed_mg01.json','seed_mg02.json','seed_mg03.json'):
    for r in json.load(open(W+f))['reports']: n0=max(n0,int(r['id'][3:]))
assert n0==112,n0
RECS=[]
def mk(name,cls,trait,ch,src,cur,ev,note,start=None,end=None,ref="RefSeq v2.1",asm=None,species=SP,tr_text=None):
    global n0
    n0+=1
    r={"id":f"MG-{n0:04d}","name":name,"cls":cls,"disease":trait,"trait":tr_text or trait,"trait_kind":"named","chr":ch,"start":start,"end":end,"peak":None,"ref":ref,
       "marker":"","pve":"","stat":"","source":src,"grade":"A" if cls=="CG" else "B","curation":cur,"evidence":ev,"note":note,"asm":asm or {},"species":species}
    RECS.append(r); return r
def v21(name,cls,trait,ch,s,e,ids,src,cur,fn,ex,**kw):
    sh=short(src[3:])
    return mk(name,cls,trait,ch,src,cur,fn,f"{ids} ({ch}:{s:,}-{e:,} bp, RefSeq v2.1). {fn}. {ex} {FOOT} See {sh}.",
              start=round(s/1e6,6),end=round(e/1e6,6),asm={"RefSeq v2.1":{"chr":ch,"flag":"as_reported","start":round(s/1e6,3),"end":round(e/1e6,3)}},**kw)
def chronly(name,cls,trait,ch,src,fn,ex,why,**kw):
    sh=short(src[3:])
    return mk(name,cls,trait,ch,src,CUR_CHR,fn,f"{fn}. {ex} Chromosome-only record: {why}. {FOOT} See {sh}.",**kw)
def ncbi(gid):
    g=NC[gid]; return g['start'],g['end']
# ================================================================ FROST TOLERANCE
FT_="Frost tolerance"
cb=[ncbi(g) for g in ("100037629","123107476","100037619")]
v21("Fr-A2","DG",FT_,"5A",min(a for a,b in cb),max(b for a,b in cb),
    "NCBI LOC100037629 (CBF-A14), LOC123107476 (CBF-A15) and LOC100037619 (CBF-A12)","MG_Zhu2014",CUR_NAME,
    "FR-A2 (FROST RESISTANCE 2) is a locus on chromosome 5A with several tandemly duplicated CBF (C-REPEAT BINDING FACTOR) transcription factor genes; two haplotypes, FR-A2-S and FR-A2-T, differ by two insertion/deletions and ten SNPs within CBF-A12 and CBF-A15, and a higher copy number of CBF-A14 is associated with FR-A2-T and with higher CBF14 transcript levels after cold",
    "In a panel of 65 winter and a panel of 81 spring hexaploid varieties, a model with VRN-A1, FR-A2 and their interaction explained 32.0% (winter) and 20.7% (spring) of the variation in frost tolerance; the interaction was validated in a winter wheat F4:5 population, and more copies of the recessive vrn-A1 allele improved frost tolerance in varieties carrying FR-A2-T but not FR-A2-S (Zhu et al. 2014). The record shows the span of the three CBF genes named in the paper, not the whole locus.")
chronly("Fr-A2","DG",FT_,"5A","MG_Vagujfalvi2003",
    "Fr-A2 is a new frost tolerance locus on the long arm of chromosome 5A of diploid wheat (Triticum monococcum), about 40 cM from the centromere and 30 cM proximal to Fr-A1; the Cbf3 gene mapped at the peak of the frost tolerance QTL and a QTL for expression of the cold-regulated gene Cor14b overlaps it, so the transcriptional activator CBF3 is a candidate for Fr-A2",
    "The winter T. monococcum accession G3116 was significantly more frost tolerant than the spring accession DV92 (Vágújfalvi et al. 2003).",
    "the paper gives genetic (cM) positions on a T. monococcum map and no RefSeq coordinate; the bread wheat CBF genes of the Fr-A2 locus are on the record of Zhu et al. (2014)",species=SPM)
# ================================================================ PHENOLOGY
ELFA=ncbi("123071043")
ELF_EX=("ELF3 and PPD1 interact significantly for heading time (P < 0.0001) and spikelets per spike (P < 0.05); the colinear loci are Eps-D1 of bread wheat (record Eps-D1, TaELF3-D1) and barley eam8 (Alvarez et al. 2016). "
        "The record shows the position of the bread wheat orthologue ELF3-A1 in Chinese Spring, not of the T. monococcum locus.")
ELF_FN=("Eps-Am1 is an earliness per se locus on chromosome 1Am of diploid wheat (Triticum monococcum); a high-density genetic and physical map identified EARLY FLOWERING 3 (ELF3) as a strong candidate gene (GenBank KU570055 for G3116, AC270217.1 for DV92); "
        "the ELF3 proteins of the two parents differ in four amino acids and the DV92 allele (Eps-Am1-l) delays heading")
v21("Eps-Am1 (TaELF3-A1, candidate)","DG","Earliness per se","1A",ELFA[0],ELFA[1],"NCBI LOC123071043 (ELF3-A1, ELF3-like protein 2)","MG_Alvarez2016",CUR_ORTH,
    ELF_FN+"; in tetraploid wheat, lines with a 1Am segment carrying the DV92 allele flowered 6.4 days later than sister lines (P < 0.0001), and Kronos elf3-null mutants (premature stop codons in the A and B copies) flowered 7.2 days earlier (16 C, 16 h light)",
    ELF_EX,species=SPM)
v21("Eps-Am1 (TaELF3-A1, candidate)","DG","Spikelet number per spike","1A",ELFA[0],ELFA[1],"NCBI LOC123071043 (ELF3-A1, ELF3-like protein 2)","MG_Alvarez2016",CUR_ORTH,
    ELF_FN+"; in tetraploid wheat, lines with the 1Am segment carrying the DV92 allele had 1.1 more spikelets per spike than sister lines (P < 0.0001), and Kronos elf3-null mutants had 3.8 fewer spikelets per spike (16 C, 16 h light)",
    ELF_EX,species=SPM)
VR="Vernalization response"
K0=("A spring hexaploid wheat line with no functional VRN2 (vrn2-null) was built from the non-functional vrn-A2 allele present in most polyploid wheats, the vrn-B2 deletion of tetraploid wheat (ZCCT-B1 and two ZCCT-B2 copies) "
    "and a non-functional vrn-D2 allele from Aegilops tauschii accession E1; non-vernalized vrn2-null plants flowered 118 days earlier than the winter control (P < 2.8E-07)")
KE=("Functional VRN-B2 was expressed at higher levels and repressed flowering more strongly than functional VRN-D2 (Kippes et al. 2016).")
KW="the paper describes the alleles by sequence and GenBank accession (KM489155, KM489156, KM503042, KM503043 link to Aegilops tauschii genes) and gives no Chinese Spring RefSeq coordinate"
chronly("VRN-A2 (ZCCT-A1, ZCCT-A2)","CG",VR,"5A","MG_Kippes2016",K0+"; the vrn-A2 component carries mutations in the CCT domain of the ZCCT genes",KE,KW)
chronly("VRN-B2 (ZCCT-B1, ZCCT-B2)","CG",VR,"5B","MG_Kippes2016",K0+"; the vrn-B2 component is a deletion that removes ZCCT-B1 and the two ZCCT-B2 copies",KE,KW)
chronly("VRN-D2","CG",VR,"5D","MG_Kippes2016",K0+"; the vrn-D2 component comes from Ae. tauschii E1, whose ZCCT1 protein has a 35-amino-acid deletion in 87.5% of the cloned cDNAs (the other cDNAs keep an intron that gives a premature stop codon)",KE,KW)
BF=("Nucleotide polymorphisms in the A and D copies of the wheat FT gene (VRN3/FT, a PEBP family gene) were associated with heading date in 239 lines (landraces, old and recent cultivars); "
    "polymorphisms in the non-coding intron were strongly associated with the flowering of plants grown without vernalization")
fa=ncbi("123150313"); fd=ncbi("543392")
v21("FT-A1 (Vrn-A3)","DG","Days to heading","7A",fa[0],fa[1],"NCBI LOC123150313 (protein HEADING DATE 3A, FTA)","MG_Bonnin2008",CUR_ACC,
    BF+"; the A copy lies in deletion bin 7AS8-0.45-0.59",
    "GenBank EF428115 to EF428118 (FT-A sequences) link to this gene (Bonnin et al. 2008).",tr_text="Heading date")
v21("TaFT-D1","DG","Days to heading","7D",fd[0],fd[1],"NCBI LOC543392 (protein HEADING DATE 3A, FTD)","MG_Bonnin2008",CUR_ACC,
    BF+"; the D copy lies in deletion bin 7DS4-0.61-1.00",
    "GenBank EF428113 and EF428114 (FT-D sequences) link to this gene (Bonnin et al. 2008).",tr_text="Heading date")
# ================================================================ MALE STERILITY AND FERTILITY RESTORATION
MS="Male sterility"
for nm,ch,ln in (("TaMs45-A","4A","1,483"),("TaMs45-B","4B","1,481"),("TaMs45-D","4D","1,471")):
    chronly(nm,"CG",MS,ch,"MG_Singh2018",
        "TaMs45 is the wheat homolog of maize Ms45 (a strictosidine synthase-like gene required for male fertility; four exons, 1,242-bp coding sequence, 413 amino acids, exon-intron length %s bp for this copy) on chromosome 4L, with the A copy on 4AS in Chinese Spring because of a pericentric inversion; CRISPR-Cas9 mutations in the three homeologs (Fielder and SBC0456D, 47 T0 plants) showed that all three contribute to male fertility, only triple homozygous mutants are male sterile, and a rice Ms45 copy restored fertility"%ln,
        "Each homeolog is called TaMs45-A, TaMs45-B or TaMs45-D in the paper; the three proteins are 99 to 100% identical (Singh et al. 2018).",
        "the paper takes the homeologs from the TGACv1 assembly and gives no RefSeq gene IDs or coordinates")
chronly("Ms2","CG",MS,"4D","MG_Ni2017",
    "Ms2, the dominant male-sterility gene of Taigu genic male-sterile wheat (100% male sterility), was fine mapped to a 0.05-cM interval (Xsdauw27 to Xsdauw29) and identified as PG5 (GenBank KX585234 for the sterile P1593 type, KX585235 for the fertile P1076 type); it encodes a 293-amino-acid orphan protein, an LTR retroelement (Taigu_P1593-1, 582-bp LTRs, 630-bp internal domain) lies in the promoter, and Ms2 also confers male sterility in barley and Brachypodium",
    "Ms2 is on chromosome 4DS and is an orphan gene within the Triticinae; its expression in anthers is associated with the retroelement insertion in the promoter (Ni et al. 2017).",
    "the paper gives markers and GenBank sequences of the Taigu lines and no Chinese Spring RefSeq coordinate")
chronly("Ms2","CG",MS,"4D","MG_Xia2017",
    "Ms2 was mapped to a 165-kb region with 14 genes; an 1,804-bp TRIM insertion in the promoter, 309 bp upstream of the start codon (582-bp repeats, 5-bp target site duplications ACTAG), causes anther-specific activation of the Ms2 gene (882-bp open reading frame, eight exons) and so male sterility",
    "Ms2 lies on chromosome 4DS, 31.16 cM from the centromere; the orthologs in other species accumulated mutations (Xia et al. 2017).",
    "the paper gives no Chinese Spring RefSeq gene ID or coordinate")
RF="Restorer of fertility"
chronly("Rf1","DG",RF,"1A","MG_Geyer2018",
    "Rf1, the restorer locus on chromosome 1AS first detected in the restorer accession R3, restores fertility in hybrids with Triticum timopheevii cytoplasm (cytoplasmic male sterility); QTL analyses in populations with the restorer lines R3, R113 and L19 showed that Rf1 interacts with a modifier locus on 1BS, which influences both its penetrance and expressivity, and with the restorer locus Rf4 on 6B; Rf1 has higher expressivity than Rf4 but their effects are not additive",
    "The marker haplotype of the Rf1 region (8.17 Mbp) was evaluated in T. timopheevii accessions and in 507 German winter wheat lines, and the restoring Rf1 allele may be derived exclusively from T. timopheevii (Geyer et al. 2018).",
    "the paper gives markers and QTL positions and no gene ID; the gene RFL79 is on the record of Melonek et al. (2021)")
chronly("Rf1","CG",RF,"1A","MG_Melonek2021",
    "Rf1 is RFL79, a pentatricopeptide repeat (PPR) restorer-of-fertility-like gene on chromosome 1A, in a genetic interval of 7.5 to 8.8 cM and 0.8 Mbp between the markers cfn0522096 and cfn0527067 on RefSeq v1.0 (13 genes, 2 of them RFL); RFL79 restored fertility in 96% of transgenic plants with the maize ubiquitin promoter and 62% with its own promoter in CMS Fielder",
    "RFL79 binds and cleaves the mitochondrial orf279 transcript; the other PPR candidates RFL104, RFL164, RFL166, RFL89 and RFL67 did not restore fertility, and RFL79 together with RFL29a restored 93% (Melonek et al. 2021).",
    "the paper gives marker positions on RefSeq v1.0 for the interval but no gene ID for RFL79, which was cloned from restorer lines")
chronly("Rf3","CG",RF,"1B","MG_Melonek2021",
    "Rf3 is RFL29a, a PPR gene on chromosome 1B, in a genetic interval of 22.2 to 22.7 cM and 2.8 Mbp between the markers cfn1249269 and BS00090770 on RefSeq v1.0 (28 genes, 9 of them RFL); RFL29a is present in the Rf3 lines Primepi, R0946E and R0934F, and RFL29a and the Chinese Spring copy RFL29b (TraesCS1B02G038500) both restored fertility in more than 80% of transgenic plants with the maize ubiquitin promoter, with RFL29a giving better penetrance than RFL29b under their own promoters",
    "RFL29a and RFL29b differ by eight amino acid polymorphisms and two extra amino acids in RFL29b; the protein binds and cleaves the mitochondrial orf279 transcript (Melonek et al. 2021).",
    "the paper gives marker positions on RefSeq v1.0 for the interval; RFL29a was cloned from restorer lines and the record keeps the chromosome only")
# ================================================================ PLANT HEIGHT
PH="Plant height"; GY="Grain yield"
EW="the paper gives markers and chromosome arms only"
for nm,ch,fn in (
    ("Rht4","2B","Rht4 was associated with markers on chromosome 2BL (WMC317: a 170-bp band in Burt, Rht4, and a 150-bp band in Vigour 18); lines with the 170-bp allele were on average 15.1 cm shorter than lines with the 150-bp allele in one environment (Canberra 2003), accounting for 30% of the phenotypic variance in height"),
    ("Rht5","3B","Rht5 was linked to markers on chromosome 3BS (BARC102: a 165-bp product in Vigour 18 and a 200-bp product in Marfed M); the genotypes differed by about 30 cm in height and the marker accounted for over 60% of the phenotypic variance"),
    ("Rht8","2D","Rht8 was confirmed as linked to markers on chromosome 2DS (WMS261 and WMC503); the genotypes differed by 6 to 10 cm, accounting for up to 18% of the phenotypic variance"),
    ("Rht9","5A","A population varying for Rht9 (Chuan Mai 18 (Rht8) x Mara (Rht8 Rht9)) revealed a region on chromosome 5AL (marker BARC151) with a small but significant height effect: lines with the Mara allele (220 bp) were on average 5 to 7 cm shorter than lines with the 230-bp allele of Chuan Mai 18 (P < 0.01 over five environments)"),
    ("Rht12","5A","Rht12 was tightly linked to the marker WMC410 on chromosome 5AL, which accounted for up to 43.2 cm in height difference between genotypes and up to 76% of the height variance"),
    ("Rht13","7B","Rht13 was linked to markers on chromosome 7B (WMS577; the abstract places it on 7BS, the results and Figure 2 on 7BL) in the Chuan Mai 18 x Magnif M population; the WMS577 polymorphism accounted for up to 30.2 cm between genotypes and 40% of the phenotypic variance, with no interaction with markers on 2DS")):
    chronly(nm,"DG",PH,ch,"MG_Ellis2005",fn,
        "Linked microsatellite markers were found by screening recombinant inbred or doubled haploid populations that vary for height; the height-reducing effect was repeatable across environments (Ellis et al. 2005).",EW)
chronly("Rht8","DG",PH,"2D","MG_Korzun1998",
    "Rht8 is on the short arm of chromosome 2D; the microsatellite WMS261 lies 0.6 cM distal to Rht8 (single chromosome recombinant lines with the 2D chromosomes of Ciano 67 and Mara in a Cappelle-Desprez background), and its alleles of 192 bp (Mara), 174 bp (Cappelle-Desprez) and 165 bp (Ciano 67) are distinguished by fragment size",
    "The 192-bp allele reduced plant height by 7 to 8 cm compared with the 174-bp allele, and the 174-bp and 165-bp alleles differed by about 3 cm; a screen of over 100 international varieties showed that the three alleles are all widespread, and a few varieties carried novel variants of over 200 bp (Korzun et al. 1998).",
    "the paper gives the marker WMS261 and genetic distances only")
chronly("Rht8","DG",PH,"2D","MG_Worland1998",
    "The 192-bp allele of the microsatellite WMS261, diagnostic for Rht8, was used to screen over 100 wheat varieties for the worldwide spread of Rht8: it is widespread in southern European wheats and present in many central European wheats, including the Russian varieties Avrora, Bezostaya and Kavkaz",
    "CIMMYT wheats lack Rht8 and carry the 165-bp WMS261 variant, which is associated with promoting height; most UK, German and French wheats carry the 174-bp allele, which may be selected through linkage with the photoperiod-sensitive ppd1 allele (Worland et al. 1998).",
    "the paper gives the marker WMS261 only")
R12=(701183295,701184590); R12ID="TraesCS5A03G1269600 (v1.1 ID TraesCS5A02G543100; TaGA2oxA13)"
BIF=("Rht12b is a dwarfing allele of Rht12, the gibberellin 2-oxidase gene TaGA2oxA13 (TraesCS5A02G543100); it was found as a stable plant height locus overlapping RHT12 in a panel of wheat cultivars, where the dwarfing allele reduced plant height by 5.4 to 8.2 cm, and the effect was validated in a bi-parental mapping population; "
     "the causal variant is SNP-390 (C/A) in the promoter, which raises TaGA2oxA13 expression (a KASP marker identifies Rht12b)")
BIX=("Rht12b together with Rht-D1b, Rht8 and Rht24b was the predominant combination of dwarfing alleles in the tested cultivars; the RHT12 locus arose from a tandem duplication, Rht12b first appears in wild emmer, and its frequency is about 70% (700 of 1,005 accessions) in a worldwide panel (Bian et al. 2023). The position is that of the Rht12 records MG-0073 and MG-0074.")
v21("Rht12","CG",PH,"5A",R12[0],R12[1],R12ID,"MG_Bian2023",CUR_SAME.replace("Ppo-D1 record","Rht12 records (MG-0073)").replace("LOC543131","TraesCS5A02G543100"),BIF,BIX)
v21("Rht12","CG",GY,"5A",R12[0],R12[1],R12ID,"MG_Bian2023",CUR_SAME.replace("Ppo-D1 record","Rht12 records (MG-0073)").replace("LOC543131","TraesCS5A02G543100"),
    "Wheat cultivars carrying the dwarfing allele Rht12b had a higher grain yield than those carrying Rht12a in all environments and in the BLUE value (the difference was not significant in some environments), with no significant difference in thousand kernel weight, kernel number per spike and spike number, and a similar heading date; "+BIF.split('; it was')[0],
    BIX,tr_text="Grain yield (Rht12b compared with Rht12a)")
# ================================================================ POLYPHENOL OXIDASE
PP="Grain polyphenol oxidase activity"
pa1=ncbi("100037533"); pb2=ncbi("123042123"); pd2=ncbi("123050074"); PD1=(575921051,575923576)
v21("Ppo-A1","DG",PP,"2A",pa1[0],pa1[1],"NCBI LOC100037533 (polyphenol oxidase I, chloroplastic; Ppo-A1)","MG_Sun2005",CUR_ACC,
    "The STS marker PPO18, designed from the PPO gene sequence AY596268 (a 191-bp size difference in the intron region: a 685-bp fragment in high-PPO and an 876-bp fragment in low-PPO cultivars), was mapped to chromosome 2AL in a doubled haploid population (Zhongyou 9507 x CA9632); the PPO gene co-segregated with PPO18 and is closely linked to Xgwm312 and Xgwm294, explaining 28 to 43% of the variance in PPO activity across three environments",
    "PPO18 is a co-dominant marker validated in 233 Chinese wheat cultivars and advanced lines; GenBank AY596268 links to this gene (Sun et al. 2005).")
v21("Ppo-A1","DG",PP,"2A",pa1[0],pa1[1],"NCBI LOC100037533 (polyphenol oxidase I, chloroplastic; Ppo-A1)","MG_He2007",CUR_ACC,
    "The complete genomic sequences of the PPO genes on chromosomes 2A (Ppo-A1) and 2D (Ppo-D1) and their allelic variants were characterized by in silico cloning and experimental validation; both genes have an open reading frame of 1,731 bp encoding a precursor of 577 amino acids (about 64 kD), and the two haplotypes on 2A share 99.6% sequence identity (95.2% on 2D)",
    "GenBank EF070147 to EF070150 hold the sequences (EF070148 links to this gene); the QTL analysis with the new STS markers in this paper was done for the 2D gene (He et al. 2007).")
v21("Ppo-A1","CG",PP,"2A",pa1[0],pa1[1],"NCBI LOC100037533 (polyphenol oxidase I, chloroplastic; Ppo-A1)","MG_Sun2011",CUR_ACC,
    "Ppo-A1, a major PPO gene on chromosome 2A, is regulated by allele-specific alternative splicing: expression of the Ppo-A1b allele is regulated by alternative splicing of pre-mRNAs, resulting from a 191-bp insertion in intron 1 and one C/G SNP in exon 2; eight mRNA isoforms were identified in developing grains, only the constitutively spliced isoform b encodes a full-length protein, and the other seven have premature termination codons with potential nonsense-mediated mRNA decay",
    "Differences in expression of Ppo-A1a and Ppo-A1b were confirmed by PPO activity assays and whole-grain staining, direct evidence that alternative splicing in the coding region of Ppo-A1 influences grain PPO activity (Sun et al. 2011).")
HEP=("Louise and Penawawa were polymorphic at each of the five kernel PPO loci (PPO-A1, PPO-A2, PPO-B2, PPO-D1 and PPO-D2; three novel alleles were isolated from Louise) and all five genes were mapped in the Louise x Penawawa mapping population; six QTL for kernel PPO activity were found, four on chromosome 2B and two on 2D, and the Penawawa allele gave higher PPO activity in all cases")
v21("PPO-B2","DG",PP,"2B",pb2[0],pb2[1],"NCBI LOC123042123 (polyphenol oxidase, chloroplastic; PPO-B2)","MG_Beecher2012",CUR_ACC,
    HEP+"; PPO-B2 maps to the long arm of chromosome 2B and is the site of a novel QTL, in a 0.7-cM interval between Xiwa4866 and PPO-B2, and the third and fourth QTL on 2B each accounted for 12 to 13% of the variation",
    "GenBank HQ228150 (PPO-B2a, a previously described allele) and JN632508 (PPO-B2c, a new allele from Louise) link to this gene; no QTL was found on chromosome 2A (Beecher et al. 2012).")
v21("PPO-D2","DG",PP,"2D",pd2[0],pd2[1],"NCBI LOC123050074 (polyphenol oxidase, chloroplastic; PPO-D2)","MG_Beecher2012",CUR_ACC,
    HEP+"; PPO-D2 lies on the long arm of 2D, 10.7 cM from PPO-D1, and the QTL at PPO-D2 (a 0.2- to 0.4-cM interval) explained 11% (Genesee 2007) and 7% (combined average) of the variation",
    "GenBank HQ228152 (PPO-D2a) links to this gene (Beecher et al. 2012).")
v21("Ppo-D1","DG",PP,"2D",PD1[0],PD1[1],"TraesCS2D03G1045900 (v1.1 ID TraesCS2D02G468200; NCBI LOC543131, polyphenol oxidase I, chloroplastic)","MG_He2007",CUR_SAME,
    "Two complementary dominant STS markers, PPO16 and PPO29, developed from the Ppo-D1 haplotypes (a 713-bp fragment in low-PPO and a 490-bp fragment in high-PPO cultivars), were mapped to chromosome 2DL in the Zhongyou 9507 x CA9632 doubled haploid population and in nullisomic-tetrasomic lines; the PPO gene co-segregated with them and is closely linked to Xwmc41, explaining 9.6 to 24.4% of the variance in PPO activity across environments; the two Ppo-D1 haplotypes share only 95.2% sequence identity",
    "GenBank EF070149 and EF070150 hold the two haplotype sequences (He et al. 2007).")
v21("Ppo-D1","DG",PP,"2D",PD1[0],PD1[1],"TraesCS2D03G1045900 (v1.1 ID TraesCS2D02G468200; NCBI LOC543131, polyphenol oxidase I, chloroplastic)","MG_Beecher2012",CUR_SAME,
    HEP+"; the QTL at PPO-D1 spans 2.7 cM between Xgwm608 and PPO-D1 and explained 11% (Genesee 2007) and 7% (combined average) of the variation",
    "PPO-D1 and PPO-D2 are 10.7 cM apart on the long arm of 2D (Beecher et al. 2012).")
# ================================================================ GRAIN WEIGHT, YIELD AND DORMANCY
TG="Thousand grain weight"
HAN=("TaTGW6-A1, the bread wheat ortholog of rice TGW6 (an intronless open reading frame of 987 bp on chromosome 3AL, three SNPs defining the haplotypes TaTGW6-A1a and TaTGW6-A1b), was isolated; the dCAPS marker TaTGW6-A1-CAPS mapped 18 cM from BobWhite_c47304_56 in the Zhou 8425B/Chinese Spring RIL population")
HAW="the paper gives the gene as a 3AL sequence and a genetic position only, with no RefSeq coordinate"
chronly("TaTGW6-A1","DG",TG,"3A","MG_Hanif2016",
    HAN+"; association analysis in 242 Chinese and foreign cultivars showed a significant association with thousand grain weight, and the TaTGW6-A1a allele associated with higher TGW has a cumulative frequency of about 80%, so it was positively selected in breeding",
    "The paper names TaTGW6-A1 as a gene for improving yield potential in conjunction with its marker (Hanif et al. 2016).",HAW)
chronly("TaTGW6-A1","DG",GY,"3A","MG_Hanif2016",
    HAN+"; a QTL for yield at the TaTGW6-A1 locus explained 17.4% of the phenotypic variance in average yield over four environments",
    "The same gene is associated with thousand grain weight in 242 cultivars (Hanif et al. 2016).",HAW,tr_text="Yield (average over four environments)")
PM_FN=("Seed dormancy QTL 4A-1 on chromosome 4AL explains 5 to 40% of the genetic variance in dormancy; transcriptomic analysis of near-isogenic lines identified PM19-A1 and PM19-A2 (membrane protein PM19, AWPM-19 family) as candidate genes; "
       "in four independent transgenic T3 lines with an RNAi hairpin against PM19-A2, three lines silenced the target gene and grain dormancy decreased in lines 2, 3 and 4 but not in line 1, so PM19 genes are positive regulators of grain dormancy")
PM_EX=("Shorinola et al. (2017; see the TaMKK3-A (Phs-A1) records) later showed that TaMKK3-A, not PM19, is the major gene of the same locus, and TaMKK3-A and PM19 lie within 1.2 Mb of each other.")
p1=ncbi("123082534"); p2=ncbi("123082535")
v21("PM19-A1","DG","Seed dormancy","4A",p1[0],p1[1],"NCBI LOC123082534 (membrane protein PM19L, PM19-A1)","MG_Barrero2015",CUR_NAME,
    PM_FN+"; PM19-A1 (Chr4AL_7123764) is highly expressed in dormant genotypes during grain maturation and carries seven SNPs (three amino acid changes) and an 18-bp promoter deletion in the non-dormant parents",PM_EX)
v21("PM19-A2","DG","Seed dormancy","4A",p2[0],p2[1],"NCBI LOC123082535 (membrane protein PM19L, PM19-A2)","MG_Barrero2015",CUR_NAME,
    PM_FN+"; PM19-A2 (Chr4AL_7174272) carries several promoter deletions, an 89-bp deletion in the 3' UTR, one non-synonymous SNP and a 12-bp in-frame deletion in the non-dormant parents",PM_EX)
# ---------------------------------------------------------------- relift the cultivars
cl=0
for r in RECS: cl+=bool(R.fix(r))
print('new gene records',len(RECS),'cultivar lifts',cl)
ALLOWED=('Frost tolerance','Earliness per se','Spikelet number per spike','Vernalization response','Days to heading','Male sterility','Restorer of fertility','Plant height','Grain yield',
         'Grain polyphenol oxidase activity','Thousand grain weight','Seed dormancy')
for r in RECS:
    assert r['disease'] in ALLOWED,r['disease']
    assert 'Ã' not in r['note'] and '\u2014' not in r['note'] and '\u2014' not in r['evidence'] and '\u2013' not in r['note'],r['id']
    if r['asm']: assert 'RefSeq v1.0' in r['asm'],(r['id'],r['name'],list(r['asm']))
# ---------------------------------------------------------------- sources and paper entries
used=sorted({r['source'] for r in RECS}); sources={}
for s in used:
    c,d,sh=cite(s[3:]); sources[s]={"citation":f"{c} https://doi.org/{d}","url":f"https://doi.org/{d}","short":sh}
json.dump({"reports":RECS,"sources":sources},open(W+'seed_mg06.json','w'),ensure_ascii=False,separators=(',',':'))
ab=json.load(open(W+'seed_ab01.json')); pa={r['id'] for r in ab['reports']}; cnt=collections.Counter(r['source'] for r in RECS); trs=collections.defaultdict(list)
for r in RECS: trs[r['source']].append(r['disease'])
for s in used:
    if 'PA_'+s in pa: continue
    c,d,sh=cite(s[3:]); tr=collections.Counter(trs[s]).most_common(1)[0][0]
    ab['reports'].append({"id":"PA_"+s,"disease":tr,"type":"Gene","authors":sh,"title":META[s[3:]]['title'],"journal":"","link":f"https://doi.org/{d}","check":"S","in_atlas":True,"status":"Added to atlas","assignee":"","where":"",
        "notes":f"{cnt[s]} gene record{'s' if cnt[s]>1 else ''} in the Major genes explorer (gene-reference papers, {D})"})
for k,tr in (("Wang2015a","Grain width"),("Wang2015b","Grain length")):
    if 'PA_MG_'+k in pa: continue
    c,d,sh=cite(k)
    ab['reports'].append({"id":"PA_MG_"+k,"disease":tr,"type":"Gene","authors":sh,"title":META[k]['title'],"journal":"","link":f"https://doi.org/{d}","check":"S","in_atlas":True,"status":"Added to atlas","assignee":"","where":"",
        "notes":f"Rice paper (no wheat record): rice background added to the notes of the TaGW7 records in the Major genes explorer (gene-reference papers, {D})"})
def keepfmt(fn,d):
    raw=open(fn).read(); compact=raw.count('\n')<5 and ', ' not in raw[:2000]
    json.dump(d,open(fn,'w'),ensure_ascii=False,**({'separators':(',',':')} if compact else {}))
keepfmt(W+'seed_ab01.json',ab)
# ---------------------------------------------------------------- existing records: append information
def append_note(path,pred,text,curtext):
    d=json.load(open(path)); n=0
    for r in d['reports']:
        if pred(r):
            if text in r['note']: continue
            r['note']=r['note'].rstrip()+' '+text; r['curation']=(r.get('curation') or '').rstrip()+' | '+curtext; n+=1
    keepfmt(path,d); return n
n=0
n+=append_note(W+'seed_mg01.json',lambda r:r['id']=='MG-0005',
    "Zhu et al. (2014, Theor Appl Genet 127:1183-1197, https://doi.org/10.1007/s00122-014-2290-2): VRN-A1 and FR-A2 interact for frost tolerance in winter and spring hexaploid panels, and a higher copy number of the recessive vrn-A1 allele improved frost tolerance in varieties carrying the FR-A2-T haplotype but not FR-A2-S (see the Fr-A2 record).",
    f"note updated {D} from Zhu et al. (2014)")
GW=("Rice background: GW7 of rice encodes a TONNEAU1-recruiting motif protein with similarity to C-terminal motifs of the human centrosomal protein CAP350; higher GW7 expression gives more slender grains through more longitudinal and less transverse cell division, and the SBP-domain transcription factor OsSPL16 (GW8) binds the GW7 promoter and represses it (Wang et al. 2015, Nat Genet 47:949-954, https://doi.org/10.1038/ng.3352). "
    "GL7, the Grain Length on Chromosome 7 locus, encodes a protein homologous to Arabidopsis LONGIFOLIA, and a tandem duplication of a 17.1-kb segment raises GL7 expression and grain length (Wang et al. 2015, Nat Genet 47:944-948, https://doi.org/10.1038/ng.3346).")
n+=append_note(W+'seed_mg03.json',lambda r:r['name'].startswith('TaGW7-'),GW,f"note updated {D} from Wang et al. (2015, two Nature Genetics papers on rice GW7 and GL7)")
def fix_text(path,rid,pairs,curtext):
    d=json.load(open(path)); k=0
    for r in d['reports']:
        if r['id']==rid:
            for a,b in pairs:
                for f in ('evidence','note'):
                    if a in r[f]: r[f]=r[f].replace(a,b); k+=1
            if curtext not in (r.get('curation') or ''): r['curation']=(r.get('curation') or '').rstrip()+' | '+curtext
    keepfmt(path,d); return k
n+=fix_text(W+'seed_mg03.json','MG-0084',[("two tandem zinc-finger and CCT-domain genes, ZCCT1 and ZCCT2","two genes, ZCCT1 and ZCCT2, with a putative zinc finger in the first exon and a CCT domain in the second")],
    f"wording checked against the full text of Yan et al. (2004), {D}")
n+=fix_text(W+'seed_mg03.json','MG-0072',[("Rht8 on chromosome 2DS is a GA-sensitive semi-dwarfing gene","Rht8 on chromosome 2DS is a semi-dwarfing gene traditionally classified as GA-sensitive"),
    ("Rht8 plants show reduced sensitivity to brassinosteroids","the reduced elongation is possibly due to a reduced sensitivity to brassinosteroids")],
    f"wording checked against the full text of Gasperini et al. (2012), {D}")
print('existing records updated',n)
# ---------------------------------------------------------------- DIS classes and seed registration
h=open(W+'index.html',encoding='utf-8').read()
a=h.index('const DIS=['); b=h.index('];',a); used_c=set(re.findall(r'"(#[0-9a-fA-F]{6})"',h[a:b])); have=set(re.findall(r'\["([^"]+)","#',h[a:b]))
def colour(name):
    x=int(hashlib.md5(name.encode()).hexdigest(),16)
    for k in range(400):
        hue=((x>>3)+k*37)%360/360; c='#%02x%02x%02x'%tuple(int(255*v) for v in colorsys.hls_to_rgb(hue,0.42+((x>>11)%5)*0.03,0.55))
        if c not in used_c: used_c.add(c); return c
add=''.join(',["%s","%s","%s"]'%(c,colour(c),sec) for c,sec in (('Frost tolerance','Abiotic'),) if c not in have)
h=h[:b]+add+h[b:]
if '"seed_mg06.json"' not in h:
    assert h.count('"seed_mg05.json"')==1
    h=h.replace('"seed_mg05.json"','"seed_mg05.json","seed_mg06.json"')
missing={r['disease'] for r in RECS}-(have|{'Frost tolerance'})
assert not missing,missing
open(W+'index.html','w',encoding='utf-8').write(h)
print('done',dict(cnt))
