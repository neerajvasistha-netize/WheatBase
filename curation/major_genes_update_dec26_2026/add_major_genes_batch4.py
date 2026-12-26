"""Major genes explorer, batch 4 (26 Dec 2026): genes and papers supplied by the owner in Downloads/Major_genes (25 papers).
1. Adds web/seed_mg03.json (MG-0068 ...): one record per paper, gene and trait; positions are RefSeq v2.1 coordinates from Ensembl Plants / NCBI Gene (as
   reported to the database), or the IWGSC v1.1 gene model midpoint (liftover cache) for genes given only by a TraesCS ID, or a CDC Stanley position lifted onto
   RefSeq through anchor genes (Rht13); records without a verifiable gene position are chromosome-only. RefSeq v1.0/v2.1 and the 13 cultivars through relift.fix.
2. Adds PA_ entries for the new sources to web/seed_ab01.json (citations from Crossref, crossref_meta.json; Gasperini et al. 2012 from PubMed PMID 22791821).
3. Appends the new information to existing records: Vrn-B3 (Yan et al. 2006), Vrn-A1, Vrn-B1, Ppd-A1, Ppd-B1, Ppd-D1 (allele frequencies, Ma et al. 2022) and the two
   Rht12 records of seed_ex07.json (pointers to the cloned gene).
4. Adds the trait classes 'Paired spikelets' and 'Floret fertility' (section Spike) to the DIS list and registers seed_mg03.json in index.html.
Tools: Python 3.13, Ensembl Plants REST (accessed 26 Dec 2026), NCBI E-utilities Gene (GCF_018294505.1), Crossref REST, relift.py (anchor-gene liftover).
Run: python3 -I curation/major_genes_update_dec26_2026/add_major_genes_batch4.py"""
import json,gzip,os,sys,re,csv,collections,colorsys,hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); W=os.path.join(ROOT,'web')+'/'
sys.path.insert(0,os.path.join(ROOT,'curation','pangenome_anchors_dec2026'))
import relift as R
cache=json.load(gzip.open(os.path.join(ROOT,'curation','liftover_tools','_ref_cache.json.gz'),'rt')); REF=cache['ref']; V21C=cache['v21']
GL={}
def glen(g):
    ch=g[7:9]
    if ch not in GL: GL[ch]={e[0]:e[2] for e in json.load(open(W+f'gb/genes_{ch}.json'))}
    return GL[ch][int(g[-6:])]
META=json.load(open(os.path.join(HERE,'crossref_meta.json')))
for _m in META.values(): _m['title']=re.sub(r'\s+([\-\u2010\u2011\u2013])',r'\1',_m['title'])
SP="Triticum aestivum (bread wheat)"
def initials(g): return ''.join(p[0] for p in re.split(r'[\s.\-]+',g) if p)
def cite(k):
    m=META[k]; au=[f"{f} {initials(g)}" for f,g in m['authors']]
    a=', '.join(au) if len(au)<=3 else ', '.join(au[:3])+', et al.'
    pg=m.get('page'); vol=m.get('volume')
    tail=f"{m['journal']} {vol}"+(f":{pg}" if pg else '')
    return f"{a} ({m['year']}) {m['title']}. {tail}", m['doi'], f"{m['authors'][0][0]} et al. ({m['year']})"
def short(k):
    m=META[k]; return f"{m['authors'][0][0]} et al. ({m['year']})"
SRCK={}   # source key -> meta key
for k in META: SRCK['MG_'+k]=k
# ---------------------------------------------------------------- curation texts
CUR_V21=("curated cloned gene (26 Dec 2026): gene position from the IWGSC RefSeq v2.1 annotation (Ensembl Plants / NCBI Gene GCF_018294505.1), identity matched to the "
         "gene ID or name given in the source paper; RefSeq v1.0 position converted from v2.1")
CUR_V11=("curated cloned gene (26 Dec 2026): position of the IWGSC v1.1 gene model given in the source paper on RefSeq v1.0 (gene midpoint from the v1.1 liftover cache, gene "
         "length from the v1.1 annotation), RefSeq v2.1 from the same cache")
CUR_CHR=("curated gene (26 Dec 2026): chromosome from the source paper; no verifiable RefSeq coordinate could be assigned, so this is a chromosome-only record")
CUR_STAN=("curated cloned gene (26 Dec 2026): the paper gives positions on the CDC Stanley assembly (PGSBv2.2); the gene was lifted onto RefSeq v1.0 and v2.1 through anchor "
          "genes shared between the assemblies (relift module)")
n0=0
for f in ('seed_mg01.json','seed_mg02.json'):
    for r in json.load(open(W+f))['reports']: n0=max(n0,int(r['id'][3:]))
RECS=[]
def mk(name,cls,trait,ch,src,cur,ev,note,start=None,end=None,ref="RefSeq v2.1",asm=None,species=SP,tr_text=None):
    global n0
    n0+=1
    r={"id":f"MG-{n0:04d}","name":name,"cls":cls,"disease":trait,"trait":tr_text or trait,"trait_kind":"named","chr":ch,"start":start,"end":end,"peak":None,"ref":ref,
       "marker":"","pve":"","stat":"","source":src,"grade":"A" if cls=="CG" else "B","curation":cur,"evidence":ev,"note":note,"asm":asm or {},"species":species}
    RECS.append(r); return r
def v21(name,cls,trait,ch,s,e,ids,src,fn,ex,**kw):
    sh=short(src[3:])
    return mk(name,cls,trait,ch,src,CUR_V21,fn,f"{ids} ({ch}:{s:,}-{e:,} bp, RefSeq v2.1). {fn}. {ex} Added for the Major genes explorer (Major_genes papers, 26 Dec 2026). See {sh}.",
              start=round(s/1e6,6),end=round(e/1e6,6),asm={"RefSeq v2.1":{"chr":ch,"flag":"as_reported","start":round(s/1e6,3),"end":round(e/1e6,3)}},**kw)
V11TO21={}
for ln in gzip.open(os.path.join(ROOT,'curation','liftover_tools','v11_to_v21_HC.tsv.gz'),'rt'):
    a=ln.split()
    if len(a)>=2: V11TO21.setdefault(a[0],a[1])
def v11(name,cls,trait,ch,gid,src,fn,ex,**kw):
    sh=short(src[3:]); L=glen(gid); m1=REF[gid][1]*1e6; m2=V21C[gid][1]*1e6
    assert REF[gid][0]==ch==V21C[gid][0],(gid,REF[gid][0],ch)
    s1=round(m1-(L-1)/2); e1=s1+L-1; s2=m2-(L-1)/2; e2=s2+L-1; g21=V11TO21.get(gid,'')
    return mk(name,cls,trait,ch,src,CUR_V11,fn,f"{gid}{' (v2.1 ID '+g21+')' if g21 else ''} ({ch}:{s1:,}-{e1:,} bp, RefSeq v1.0). {fn}. {ex} Added for the Major genes explorer (Major_genes papers, 26 Dec 2026). See {sh}.",
              start=round(s1/1e6,6),end=round(e1/1e6,6),ref="RefSeq v1.0",asm={"RefSeq v2.1":{"chr":ch,"flag":"ok","start":round(s2/1e6,3),"end":round(e2/1e6,3)}},**kw)
def chronly(name,cls,trait,ch,src,fn,ex,why,**kw):
    sh=short(src[3:])
    return mk(name,cls,trait,ch,src,CUR_CHR,fn,f"{fn}. {ex} Chromosome-only record: {why}. Added for the Major genes explorer (Major_genes papers, 26 Dec 2026). See {sh}.",**kw)
# ================================================================ PLANT HEIGHT
PH="Plant height"
# --- Rht8 (2DS)
fn=("Rht8 is the RNHL-D1 gene (Ribonuclease H-like 1, 808 amino acids) on 2DS; the 1649 CG/T change in the exon causes a frame-shift (RNHL-d1 allele) and a truncated protein; "
    "CRISPR knockout of RNHL-D1 in Fielder lowered plant height and spike length and overexpression raised them")
chronly("Rht8","CG",PH,"2D","MG_Chai2022",fn,
        "Rht8 was mapped to 0.58 cM (STARP2003 to SSR2650) and with 65 recombinant near-isogenic lines to a 107-kb interval (INDEL2005 to SSR2650; 27,237,122-27,344,645 bp on Triticum_aestivum_4.0, Alonge et al. 2020); the interval holds two almost identical open reading frames, RNHL-D1 and RNHL-D1.2 (TraesCSU02G024900, also TraesCSU03G0022100), and only RNHL-D1 carries the variant that separates Rht8 from rht8; the semi-dwarf Rht8 allele is GA-sensitive and does not shorten the coleoptile",
        "the gene is TraesCSU03G0022100 (RefSeq v2.1 scaffold NW_025225570.1, bp 1,864-5,155), which is not placed on a chromosome in RefSeq v1.0 or v2.1")
v21("RNHL-A1","CG",PH,"2A",30896673,30899714,"TraesCS2A03G0118900 (v1.1 ID TraesCS2A02G059900)","MG_Chai2022",
    "A-genome homoeolog of RNHL1 (Rht8); rnhl-a1 single mutants were significantly shorter than the control, and double and triple mutants with rnhl-b1 and rnhl-d1 were much shorter, a dosage effect of the three RNHL1 copies on plant height",
    "Homoeologs of Rht8 (RNHL-D1) tested by Chai et al. (2022).")
v21("RNHL-B1","CG",PH,"2B",44939473,44942587,"TraesCS2B03G0162900 (v1.1 ID TraesCS2B02G073600)","MG_Chai2022",
    "B-genome homoeolog of RNHL1 (Rht8); rnhl-b1 single mutants were significantly shorter than the control, and double and triple mutants were much shorter, a dosage effect of the three RNHL1 copies on plant height",
    "Homoeologs of Rht8 (RNHL-D1) tested by Chai et al. (2022).")
chronly("Rht8","CG",PH,"2D","MG_Dong2026",
    "Rht8 encodes RNHL1 (ribonuclease H-like 1); RNHL1 forms nuclear condensates by liquid-liquid phase separation through its disordered regions IDR1 and IDR3 and interacts with TaEIL1; the RNHL1-TaEIL1 condensates bind and repress TaERF1, TaERF1 represses the gibberellin biosynthesis gene TaGA3ox2, and loss-of-function rnhl1 and taeil1 mutants are dwarf",
    "The paper describes the mechanism by which the cloned Rht8 gene controls plant height.",
    "the paper gives no genomic coordinates; the gene is the Rht8 gene RNHL-D1 of Chai et al. (2022), which has no RefSeq chromosome position")
chronly("Rht8","DG",PH,"2D","MG_Gasperini2012",
    "Rht8 on chromosome 2DS is a GA-sensitive semi-dwarfing gene; fine mapping with 3,104 F2 plants reduced the interval from 20.5 cM to 1.29 cM; the shorter internodes result from reduced cell elongation, not from defective gibberellin biosynthesis or signalling, and Rht8 plants show reduced sensitivity to brassinosteroids; the Xgwm261 192-bp allele marks Rht8",
    "The Rht8 interval is syntenic with 3.3 Mb of rice chromosome 4 and 2 Mb of Brachypodium chromosome 5.",
    "the paper gives genetic (cM) positions and markers only")
# --- Rht12 (5AL)
v21("Rht12","CG",PH,"5A",701183295,701184590,"TraesCS5A03G1269600 (v1.1 ID TraesCS5A02G543100)","MG_Buss2020",
    "GA 2-oxidase gene (called GA2oxidaseA13 here and TaGA2ox-A14 by Sun et al. 2019) in the Rht12 region of 5A; tall overgrowth suppressor mutants of the Rht12 dwarf carry loss-of-function mutations in this gene, showing that increased GA2oxidaseA13 expression causes the Rht12 dwarfism; Rht12 is dominant and does not shorten the coleoptile",
    "Rht12, Rht18 and Rht14 share the same height-reducing mechanism, increased expression of GA 2-oxidase genes; some overgrowth mutants were semi-dwarf and taller than the Rht12 dwarf, a new source of useful dwarfism (Buss et al. 2020).")
v21("Rht12","DG",PH,"5A",701183295,701184590,"TraesCS5A03G1269600 (v1.1 ID TraesCS5A02G543100; written TraesCS5A01G543100 in the paper)","MG_Sun2019",
    "Rht12, a dominant GA-responsive dwarfing gene from the gamma-ray mutant Karcagi 522M7K on 5AL, was mapped by bulked segregant RNA-Seq, the 660K SNP array and new SSR markers to an 11.21-Mb terminal region of 5AL closely linked to the SSR marker Xw5ac207, with a 10.73-Mb fragment deleted in all dwarfing plants; the GA 2-beta-dioxygenase gene TaGA2ox-A14 in the remaining 483-kb region is expressed more strongly in dwarfs",
    "Rht12 shortens stem cells and lowers the bioactive GA components. The record shows the candidate gene, not the whole mapped region (Sun et al. 2019).")
# --- Rht13 (7BL)
r=chronly("Rht13","CG",PH,"7B","MG_Borrill2022",
    "Rht13 is an autoactive NB-LRR gene (1,272 amino acids, Rx, NB-ARC and LRR domains) on 7BL; the semi-dwarf allele Rht-B13b carries a G to A point mutation (S240F) that makes the protein autoactive and up-regulates pathogenesis-related genes including class III peroxidases; Rht13 is GA-sensitive",
    "Fine mapping placed Rht13 in a 0.1-cM interval between the BAC markers 7J15.144I10_2_2 and 127M17.134P08_3 (713,736,286-715,594,271 bp on CDC Stanley, 1.86 Mb); the mutation is at 7B:714,391,008 on CDC Stanley (PGSBv2.2 gene TraesSTA7B03G04247610, 714,387,145-714,393,191 bp)","")
# lift Stanley -> RefSeq
st=collections.defaultdict(list)
for g,(ch,p) in R.T['Stanley'].items(): st[ch].append((g,(ch,p)))
a1=R.L.lift('7B',714.387145,714.393191,st,R.ref); a2=R.L.lift('7B',714.387145,714.393191,st,R.v21)
assert a1.get('chr')=='7B' and 'start' in a1 and 'start' in a2,(a1,a2)
sh=short('Borrill2022')
r.update({"curation":CUR_STAN,"ref":"RefSeq v1.0","start":round(a1['start'],6),"end":round(a1['end'],6),
  "asm":{"RefSeq v2.1":{"chr":"7B","flag":"ok","start":round(a2['start'],3),"end":round(a2['end'],3)},"Stanley":{"chr":"7B","flag":"as_reported","start":714.387145,"end":714.393191}}})
r["note"]=(f"CDC Stanley gene TraesSTA7B03G04247610 (7B:714,387,145-714,393,191 bp on CDC Stanley PGSBv2.2), placed by anchor genes on RefSeq v1.0 at about 7B:{a1['start']:.3f}-{a1['end']:.3f} Mb and on RefSeq v2.1 at about 7B:{a2['start']:.3f}-{a2['end']:.3f} Mb. "
  +r["evidence"]+". "+"Fine mapping placed Rht13 in a 0.1-cM interval between the BAC markers 7J15.144I10_2_2 and 127M17.134P08_3 (713,736,286-715,594,271 bp on CDC Stanley, 1.86 Mb; 1.93 Mb on RefSeq v1.0); flanking SSRs gwm577 and wmc276. "
  "The RefSeq positions are estimates from anchor genes shared by CDC Stanley and Chinese Spring, not a gene model of the reference. Added for the Major genes explorer (Major_genes papers, 26 Dec 2026). See "+sh+".")
r["evidence"]=r["evidence"]+"; position from CDC Stanley"
KH=("Rht13, a GA-responsive dwarfing gene on 7B, was studied in F1 hybrids (line x tester) under drought stress")
for trait,txt,tt in [(PH,"Rht13 lowered plant height by 18 to 25% in the F1 hybrids",None),("Peduncle length","Rht13 shortened the peduncle by 20 to 28% in the F1 hybrids",None),
                     ("Grain yield","Rht13 raised grain yield by 15 to 18% in the F1 hybrids under drought stress","Grain yield under drought stress")]:
    chronly("Rht13","DG",trait,"7B","MG_Khalid2023",KH+"; "+txt,
        "The study used the marker Xwms577-7B for Rht13 and also scored internode length; GA-responsive Rht genes such as Rht13 have a neutral effect on coleoptile length (Khalid et al. 2023).",
        "the paper uses the marker Xwms577-7B and gives no physical position",tr_text=tt)
# --- TB1
v21("TB-B1","CG",PH,"4B",33121434,33122498,"TraesCS4B03G0092100 (v1.1 ID TraesCS4B02G042700; NCBI LOC123094332, transcription factor TB1)","MG_Dixon2020",
    "TEOSINTE BRANCHED1 (TB1) regulates plant height and stem internode length; in a MAGIC population the TB-B1b allele gave plants 4.6% (3.4 +/- 0.91 cm) taller than TB-B1a (P < 0.01)",
    "The study also tested lines that differ in TB1 dosage (Dixon et al. 2020).")
# ================================================================ PAIRED SPIKELETS
PS="Paired spikelets"
TBF=("TEOSINTE BRANCHED1 (TB1) regulates inflorescence architecture in bread wheat; lines with paired spikelets show increased TB1 dosage, which reduces expression of meristem identity genes and alters inflorescence architecture and growth rate, and TB1 interacts with FLOWERING LOCUS T1")
TBX="Allelic diversity of TB1 associates genetically with paired spikelet development in modern cultivars; TB1 is closely linked to Rht-D1 on chromosome 4D (Dixon et al. 2018)."
v11("TB-A1","CG",PS,"4A","TraesCS4A02G271300","MG_Dixon2018",TBF,TBX)
v21("TB-B1","CG",PS,"4B",33121434,33122498,"TraesCS4B03G0092100 (v1.1 ID TraesCS4B02G042700)","MG_Dixon2018",TBF,TBX)
v11("TB-D1","CG",PS,"4D","TraesCS4D02G040100","MG_Dixon2018",TBF,TBX)
# ================================================================ PHENOLOGY
VR="Vernalization response"
chronly("Vrn-D4 (VRN-A1 copy on 5DS)","CG",VR,"5D","MG_Kippes2015",
    "VRN-D4 originated from the insertion of a ~290-kb segment of chromosome arm 5AL, carrying a copy of VRN-A1 with distinctive mutations in its coding and regulatory regions, into the proximal region of 5DS; it gives the spring growth habit of ancient wheats from South Asia (Triticum aestivum ssp. sphaerococcum)",
    "The regulatory mutations of VRN-D4 are shared with other VRN-A1 alleles of reduced vernalization requirement and can be used to modulate the vernalization response (Kippes et al. 2015).",
    "the paper maps VRN-D4 to the proximal region of 5DS and gives border sequences, but the inserted copy has no stable RefSeq gene model")
chronly("VRN2 (ZCCT1, ZCCT2)","CG",VR,"5A","MG_Yan2004",
    "VRN2 was positionally cloned from diploid wheat (Triticum monococcum, chromosome 5Am): a 0.04-cM interval, a 315-kb candidate region and two tandem zinc-finger and CCT-domain genes, ZCCT1 and ZCCT2; VRN2 is a dominant flowering repressor down-regulated by vernalization, and deletion of the genes gives spring habit while RNAi lines flower more than a month earlier",
    "Species of the study: Triticum monococcum (einkorn wheat); 5Am is homoeologous to chromosome 5A of bread wheat (Yan et al. 2004).",
    "the paper gives no RefSeq coordinates for the ZCCT genes")
RECS[-1]["species"]="Triticum monococcum (einkorn wheat)"
for nm,ch,gA in (("VRN-A2 (ZCCT-A1, ZCCT-A2)","5A","A"),("VRN-B2 (ZCCT-B1, ZCCT-B2)","5B","B")):
    chronly(nm,"CG",VR,ch,"MG_Distelfeld2009",
        "VRN2 loci of tetraploid wheat carry two tandem ZCCT genes (ZCCT1 and ZCCT2 named by genome, ZCCT-%s1 and ZCCT-%s2); different ZCCT genes are functional in different genomes, and non-functional vrn2 alleles carry arginine mutations at CCT-domain positions 16, 35 or 39; natural variation includes duplication of a functional ZCCT-B2 and deletions or duplications of the whole VRN-B2 locus; the effect on vernalization requirement is partially dominant"%(gA,gA),
        "Species of the study: tetraploid wheat (Triticum turgidum); the VRN2 locus is on group 5 chromosomes (Distelfeld et al. 2009).",
        "the paper gives no RefSeq coordinates for the ZCCT genes")
    RECS[-1]["species"]="Triticum turgidum (tetraploid wheat)"
v21("Eps-D1 (TaELF3-D1, candidate)","DG","Earliness per se","1D",496596601,496601441,"NCBI LOC123183422 (ELF3-D1)","MG_Zikhali2016",
    "Eps-D1 on 1DL, an early-heading earliness per se factor of Spark and Cadenza, was delimited to a subtelomeric deletion that contains MOT1, FTSH4 and TaELF3-D1; TaELF3-D1 (EARLY FLOWERING 3-D1) is proposed as the more likely candidate because near-isogenic lines with the deletion have lower TaELF3 and altered TaGIGANTEA expression",
    "First direct fine mapping of an earliness per se effect in bread wheat; Eps-D1 is possibly a homologue of Eps-B1 on 1BL. The record shows the candidate gene, not the whole deletion (Zikhali et al. 2016).")
chronly("TaFT-D1","DG","Days to heading","7D","MG_Ma2022",
    "Alleles vrn-D3a and vrn-D3b of Vrn-D3 (TaFT-D1, the D-genome copy of VRN3/FT) were scored with markers in 149 eastern US soft winter and 32 Korean winter wheats: vrn-D3a was carried by 10.1% of the soft winter and 46.9% of the Korean winter genotypes, vrn-D3b by 89.9% and 53.1%; Vrn-D3 together with Ppd-B1 and Ppd-D1 contributed to the variation in heading date of the soft winter wheats",
    "Early maturity in the Korean winter wheats came from the one-copy vrn-A1 allele together with vrn-D3a, Ppd-B1a and Ppd-D1a (Ma et al. 2022).",
    "the paper uses the designation Vrn-D3 (the D-genome copy of VRN3/FT, TaFT-D1) with markers and gives no physical position; the cloned TaFT-D1 gene of Zhang et al. (2025) is record MG-0059",tr_text="Heading date")
# ================================================================ GRAIN AND SPIKE
GW7=[("TaGW7-A1","2A",139740617,139746023,"TraesCS2A03G0367000 (v1.1 ID TraesCS2A02G176000)"),("TaGW7-B1","2B",190072020,190077273,"TraesCS2B03G0488200 (v1.1 ID TraesCS2B02G202300)"),
     ("TaGW7-D1","2D",130713880,130719328,"TraesCS2D03G0384600 (v1.1 ID TraesCS2D02G183400)")]
GWF=("TaGW7 encodes a homologue of the TONNEAU1-recruiting motif (TRM) protein of rice OsGW7/OsGL7; CRISPR/Cas9 mutation of TaGW7-B1 or TaGW7-D1, alone or together, increased grain width and weight and reduced grain length, in a dosage-dependent way")
for nm,ch,s,e,ids in GW7:
    for trait in ("Grain width","Grain length","Thousand grain weight"):
        v21(nm,"CG",trait,ch,s,e,ids+"; Ensembl Plants description: protein LONGIFOLIA 1","MG_Wang2019",GWF,"The homoeologs are named TaGW7-A1, -B1 and -D1 in the paper (Wang et al. 2019).")
TNF=("TON1b is a core component of the TON1-TRM-PP2A complex for microtubule organisation and division plane positioning; intragenic overexpression of durum TdTON1b in endosperm under the 1Dx5 promoter (Cre-lox, marker-free Svevo lines) increased grain length, grain weight, spikelet number and total starch without lowering grain number per spike")
TNX=("The experiments were done in durum wheat (Triticum turgidum ssp. durum, TdTON1b = TRITD5Av1G116910 and TRITD5Bv1G096040); the record shows the bread wheat homoeolog listed in the paper (D'Attilia et al. 2026).")
for nm,ch,kind,x in (("TaTON1b-5A","5A","v21",(336124986,336128283,"TraesCS5A03G0427900 (v1.1 ID TraesCS5A02G156800; NCBI LOC123103251, protein TONNEAU 1b)")),("TaTON1b-5B","5B","v11","TraesCS5B02G155000"),("TaTON1b-5D","5D","v11","TraesCS5D02G162200")):
    for trait in ("Grain length","Thousand grain weight"):
        if kind=="v21": v21(nm,"CG",trait,ch,x[0],x[1],x[2],"MG_DAttilia2026",TNF,TNX,species="Triticum turgidum ssp. durum (durum wheat)")
        else: v11(nm,"CG",trait,ch,x,"MG_DAttilia2026",TNF,TNX,species="Triticum turgidum ssp. durum (durum wheat)")
chronly("TaMKK3-A (Phs-A1)","CG","Seed dormancy","4A","MG_Torada2016",
    "The seed dormancy locus Phs1 on 4AL was fine mapped within 0.19 cM to a 180-kb BAC region that contains MKK3, two ERF2 genes and one unknown gene; cultivars that differ in dormancy have an amino acid substitution in the kinase domain of the MAP kinase kinase gene MKK3, and transgenic plants modify seed dormancy",
    "MKK3 (TaMKK3-A) is the causal gene of the dormancy locus Phs1, which Shorinola et al. (2016, 2017) call Phs-A1 (Torada et al. 2016).",
    "the TaMKK3-A region lies on an unplaced scaffold (NW_025230995.1, NCBI LOC123175678) in RefSeq v2.1 and is not anchored in v1.0")
chronly("TaMKK3-A (Phs-A1)","DG","Pre-harvest sprouting","4A","MG_Shorinola2016",
    "Phs-A1 on 4AL delays the rate of seed dormancy loss and was delimited to a region 0.3 cM distal to PM19-A1 and PM19-A2; ten genes of the region are orthologous to genes in the syntenic Brachypodium region",
    "Phs-A1 is a major pre-harvest sprouting resistance locus (Shorinola et al. 2016); Shorinola et al. (2017) showed that TaMKK3-A is the causal gene.",
    "the paper gives genetic distances and markers; the locus has no RefSeq coordinate in this record")
chronly("TaMKK3-A (Phs-A1)","CG","Pre-harvest sprouting","4A","MG_Shorinola2017",
    "TaMKK3-A, not PM19, is the major gene at the pre-harvest sprouting resistance locus Phs-A1 in global germplasm; the non-dormant allele of TaMKK3-A is associated with pre-harvest sprouting susceptibility, and TaMKK3-A and PM19 lie within 1.2 Mb of each other",
    "Haplotype analysis of Phs-A1 in a global germplasm collection (Shorinola et al. 2017).",
    "the TaMKK3-A region lies on an unplaced scaffold (NW_025230995.1, NCBI LOC123175678) in RefSeq v2.1 and is not anchored in v1.0")
FL="Floret fertility"
chronly("GNI-A1","CG",FL,"2A","MG_Sakuma2019",
    "GNI1 (GRAIN NUMBER INCREASE 1, GNI-A1 in wheat) encodes an HD-Zip I transcription factor; the QTL on 2AL (LOD 18.71, 61% of the variance) was fine mapped to 5.4 Mbp with 26 putative genes; the reduced-function GNI-A1 allele (N105Y substitution, 105Y) raises the number of fertile florets and grains per spikelet and out-yielded the wild-type allele in the field, while the wild-type allele lowers grain yield potential by acting during rachilla development",
    "GNI1 is the closest wheat homologue of barley Vrs1 and evolved by gene duplication in the Triticeae; RNAi knockdown of GNI1 also increased fertile florets and grains (Sakuma et al. 2019).",
    "the paper gives no gene ID or coordinates for GNI-A1 and the wheat HD-Zip I candidates on 2AL could not be matched with certainty")
chronly("GNI-A1","CG",FL,"2A","MG_Sakuma2024",
    "Allele catalog of GNI-A1 in 252 bread wheat accessions: the reduced-function allele 105Y (N105Y substitution) is common in Asian landraces and the functional allele 105N is the major allele in the European panel; 105Y improved floret fertility and grain size",
    "A catalog of GNI-A1 alleles in a diverse bread wheat collection (Sakuma et al. 2024).",
    "the paper gives no gene ID or coordinates for GNI-A1")
v21("TaCol-B5","CG","Spikelet number per spike","7B",673988570,673990294,"TraesCS7B03G1077800 (v1.1 ID TraesCS7B02G400600; NCBI LOC123162412, zinc finger protein CONSTANS-LIKE 5)","MG_Zhang2022",
    "TaCOL-B5, a CONSTANS-like gene under the QTL QSns.osu-7B on 7BL, was cloned by map-based cloning; constitutive overexpression of the dominant allele (without the B-box region) raised the number of spikelet nodes per spike by 3.5 and grains per spike by 3.4 in transgenic wheat",
    "Allelic variation gives amino acid substitutions that change phosphorylation of TaCOL-B5 by the kinase TaK4; the dominant allele is present in emmer wheat but rare in modern wheat (Zhang et al. 2022).")
v21("TaCol-B5","CG","Tiller number","7B",673988570,673990294,"TraesCS7B03G1077800 (v1.1 ID TraesCS7B02G400600; NCBI LOC123162412, zinc finger protein CONSTANS-LIKE 5)","MG_Zhang2022",
    "TaCOL-B5 overexpression promoted tillering, giving 1.3 more spikes per plant and a higher single-plant grain yield in field-grown transgenic wheat",
    "The same gene raises the number of spikelet nodes per spike (Zhang et al. 2022).")
v21("Ppo-D1","DG","Grain polyphenol oxidase activity","2D",575921051,575923576,"TraesCS2D03G1045900 (v1.1 ID TraesCS2D02G468200; NCBI LOC543131, polyphenol oxidase I, chloroplastic)","MG_Nakamaru2025",
    "The null allele ppo-D1d of Ppo-D1 carries a ~3-kb deletion in the 3' UTR and a 73-bp deletion in the third exon, gives low expression and low grain PPO activity in the near-isogenic line of Fukuhonoka, and is selected with a new co-dominant DNA marker",
    "Low grain PPO activity reduces darkening of wheat products (Nakamaru et al. 2025).")
chronly("Ms26","CG","Male sterility",None,"MG_Cigan2017",
    "Ms26 is a conserved anther-expressed cytochrome P450 gene (CYP704B-like); targeted mutation with the homing endonuclease Ems26+ in rice, sorghum and wheat gave male-sterile plants, and in hexaploid wheat mutations in all three genome copies (TaMs26 A, B, D of Fielder) were recovered while single-genome mutants stayed male fertile",
    "The mutants were proposed for the Seed Production Technology system of hybrid seed (Cigan et al. 2017).",
    "the paper names the three wheat copies (A, B, D) but does not give their chromosome or gene IDs")
# ---------------------------------------------------------------- relift the cultivars
cl=0
for r in RECS: cl+=bool(R.fix(r))
print('new gene records',len(RECS),'cultivar lifts',cl)
for r in RECS:
    assert r['disease'] in ('Plant height','Peduncle length','Grain yield','Paired spikelets','Vernalization response','Earliness per se','Days to heading','Grain width','Grain length',
        'Thousand grain weight','Seed dormancy','Pre-harvest sprouting','Floret fertility','Spikelet number per spike','Tiller number','Grain polyphenol oxidase activity','Male sterility'),r['disease']
    assert 'Ã' not in r['note'] and '\u2014' not in r['note'] and '\u2014' not in r['evidence']
# ---------------------------------------------------------------- sources and paper entries
used=sorted({r['source'] for r in RECS}); sources={}
for s in used:
    c,d,sh=cite(s[3:]); sources[s]={"citation":f"{c} https://doi.org/{d}","url":f"https://doi.org/{d}","short":sh}
json.dump({"reports":RECS,"sources":sources},open(W+'seed_mg03.json','w'),ensure_ascii=False,separators=(',',':'))
ab=json.load(open(W+'seed_ab01.json')); pa={r['id'] for r in ab['reports']}; cnt=collections.Counter(r['source'] for r in RECS); trs=collections.defaultdict(list)
for r in RECS: trs[r['source']].append(r['disease'])
for s in used:
    if 'PA_'+s in pa: continue
    c,d,sh=cite(s[3:]); tr=collections.Counter(trs[s]).most_common(1)[0][0]
    ab['reports'].append({"id":"PA_"+s,"disease":tr,"type":"Gene","authors":sh,"title":META[s[3:]]['title'],"journal":"","link":f"https://doi.org/{d}","check":"S","in_atlas":True,"status":"Added to atlas","assignee":"","where":"",
        "notes":f"{cnt[s]} gene record{'s' if cnt[s]>1 else ''} in the Major genes explorer (Major_genes papers, 26 Dec 2026)"})
# Yan 2006 and Ma 2022 paper entries for the information appended to existing records
if 'PA_MG_Ma2022' not in {r['id'] for r in ab['reports']}: pass
def keepfmt(fn,d):
    raw=open(fn).read(); compact=raw.count('\n')<5 and ', ' not in raw[:2000]
    json.dump(d,open(fn,'w'),ensure_ascii=False,**({'separators':(',',':')} if compact else {}))
keepfmt(W+'seed_ab01.json',ab)
# ---------------------------------------------------------------- existing records: append information
def append_note(path,ids,text,curtext):
    d=json.load(open(path)); n=0
    for r in d['reports']:
        if r['id'] in ids:
            if text in r['note']: continue
            r['note']=r['note'].rstrip()+' '+text; r['curation']=(r.get('curation') or '').rstrip()+' | '+curtext; n+=1
    keepfmt(path,d); return n
MA=" (Ma et al. 2022, Plants 11:3116, https://doi.org/10.3390/plants11223116)"
CMA="note updated 26 Dec 2026 from Ma et al. (2022)"
n=0
n+=append_note(W+'seed_mg01.json',{'MG-0005'},"Allele frequencies in 149 eastern US soft winter and 32 Korean winter wheats: winter vrn-A1 with more than two copies 94.0% and 12.5%, with one copy 0.7% and 81.3%; the one-copy vrn-A1 allele explains the earlier heading of the Korean wheats"+MA+".",CMA)
n+=append_note(W+'seed_mg01.json',{'MG-0006'},"Allele frequencies in 149 eastern US soft winter and 32 Korean winter wheats: vrn-B1-Neuse 96.0% and 100%, vrn-B1-AGS2000 0.7% and 0%, null allele 1.3% and 0%; Vrn-B1 and Vrn-D3 are the vernalization genes reported to influence heading date of eastern US soft winter wheat"+MA+".",CMA)
n+=append_note(W+'seed_mg01.json',{'MG-0003'},"Allele frequencies in 149 eastern US soft winter and 32 Korean winter wheats: Ppd-A1a.1 32.9% and 0%, Ppd-A1b 56.4% and 100%"+MA+".",CMA)
n+=append_note(W+'seed_mg01.json',{'MG-0023'},"Allele frequencies in 149 eastern US soft winter and 32 Korean winter wheats: Ppd-B1a-Chinese Spring 12.8% and 6.3%, Ppd-B1a-Sonora 64 6.7% and 3.1%, Ppd-B1b 73.8% and 87.5%, null 5.4% and 3.1%; Ppd-B1 contributed to the variation in heading date of the soft winter wheats"+MA+".",CMA)
n+=append_note(W+'seed_mg01.json',{'MG-0004'},"Allele frequencies in 149 eastern US soft winter and 32 Korean winter wheats: Ppd-D1a 59.7% and 96.9%, Ppd-D1b 16.1% and 0%; Ppd-D1 had the highest genetic diversity in the soft winter wheats and contributed to the variation in heading date"+MA+".",CMA)
n+=append_note(W+'seed_mg01.json',{'MG-0008'},"Yan et al. (2006): transgenic winter wheat carrying the TaFT allele with the promoter retroelement insertion flowered significantly earlier than non-transgenic plants, confirming that TaFT is VRN-B3; in barley, mutations in the first intron of HvFT separate dominant and recessive VRN3 alleles, and the dominant alleles of both species raise FT transcript levels.","note updated 26 Dec 2026 from Yan et al. (2006)")
RH=("Gene cloned: the dominant dwarfing gene Rht12 is the GA 2-oxidase gene TraesCS5A02G543100 (TaGA2ox-A14 of Sun et al. 2019, GA2oxidaseA13 of Buss et al. 2020; RefSeq v2.1 5A:701,183,295-701,184,590 bp); see records for Rht12 (GA2oxidaseA13) and Rht12 (TaGA2ox-A14, candidate).")
n+=append_note(W+'seed_ex07.json',{'EXB084901','EXB084902'},RH,"note updated 26 Dec 2026 from Sun et al. (2019) and Buss et al. (2020)")
print('existing records updated',n)
# ---------------------------------------------------------------- DIS classes and seed registration
h=open(W+'index.html',encoding='utf-8').read()
a=h.index('const DIS=['); b=h.index('];',a); used_c=set(re.findall(r'"(#[0-9a-fA-F]{6})"',h[a:b])); have=set(re.findall(r'\["([^"]+)","#',h[a:b]))
def colour(name):
    x=int(hashlib.md5(name.encode()).hexdigest(),16)
    for k in range(400):
        hue=((x>>3)+k*37)%360/360; c='#%02x%02x%02x'%tuple(int(255*v) for v in colorsys.hls_to_rgb(hue,0.42+((x>>11)%5)*0.03,0.55))
        if c not in used_c: used_c.add(c); return c
add=''.join(',["%s","%s","Spike"]'%(c,colour(c)) for c in ('Paired spikelets','Floret fertility') if c not in have)
h=h[:b]+add+h[b:]
if '"seed_mg03.json"' not in h:
    assert h.count('"seed_mg02.json"')==1
    h=h.replace('"seed_mg02.json"','"seed_mg02.json","seed_mg03.json"')
# Major genes explorer: when several records describe one gene (same name and chromosome), show the one that has a position
OLD='const seen=new Map();L.forEach(r=>{const k=(r.name||"").replace(/\\s+/g,"")+"|"+r.chr;if(!seen.has(k))seen.set(k,r);});'
NEW='const seen=new Map();const hasPos=r=>{const x=co(r,MAIN)||{};return (x.start!=null&&x.start!=="")||(x.peak!=null&&x.peak!=="");};L.forEach(r=>{const k=(r.name||"").replace(/\\s+/g,"")+"|"+r.chr;const p=seen.get(k);if(!p||(!hasPos(p)&&hasPos(r)))seen.set(k,r);});'
if NEW not in h:
    assert h.count(OLD)==1,h.count(OLD)
    h=h.replace(OLD,NEW)
names=have|{'Paired spikelets','Floret fertility'}
missing={r['disease'] for r in RECS}-names
assert not missing,missing
open(W+'index.html','w',encoding='utf-8').write(h)
print('done',dict(cnt))
