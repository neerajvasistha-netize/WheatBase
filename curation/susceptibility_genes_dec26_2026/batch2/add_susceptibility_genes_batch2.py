"""Susceptibility genes, batch 2 (26 Dec 2026): the genes pasted by the owner (TaEDR1 ... TaVQ22, Mds-1), each added only where the primary paper reports that
silencing, knockdown, knockout, mutation or deletion of the gene raises resistance (or, grade C, that the gene promotes susceptibility, as stated in the abstract).
1. Adds web/seed_mg05.json (SU-0014 ...): one record per paper, disease and gene copy. Chromosomes are those stated in the source papers. Where the paper names the
   IWGSC gene model (TraesCS..02G..) the record is placed at that gene model (RefSeq v1.0 from the v1.1 gene cache, RefSeq v2.1 converted, cultivar assemblies by
   relift.py); all other records are chromosome-only or carry no chromosome (nothing is invented).
2. Adds PA_ entries for the new sources to web/seed_ab01.json (citations from Crossref, crossref_meta_batch2.json).
3. Registers seed_mg05.json in the index.html seed list and extends suBase/suStatus so that copy suffixes such as -4A, -2D and mutant wording group and label correctly.
Genes not added (reasons in README.md): TaDAD2, TaEMB3003; TaMLO, TaCIPK14 and TaSTP13 were added in batch 1. TaMP was added in the third stage (below).
Tools: Python 3.13, Crossref REST API, NCBI E-utilities (PubMed, PMC) and Europe PMC accessed 26 Dec 2026.
Second stage (26 Dec 2026, evening): the full texts and supplements of 43 of the 55 papers were downloaded by the owner and read; chromosomes, gene models and copy numbers
taken from them are applied below (single records split into one record per homoeolog, gene models added). Record ids stay stable: a record keeps the id it had before
(see ALIAS and the id assignment at the end); new records get new ids from SU-0132.
Third stage (26 Dec 2026, night): the owner's table Wheat_Related_Genes_Database-v2.xlsx (curation/susceptibility_genes_dec26_2026/owner_table/) gives details for 12 genes whose papers could not be downloaded:
pathogen effector, resistance source, country, copies, chromosome and gene product. They are applied through OWN below (record fields effector, donor, country, copies, product); TaMP, which had no record, is added from the table
(grade C); TaNAC35 is split into its three copies. DOIs and citations of the table were checked against Crossref (the Mds-1 DOI in the table points to another paper, so the atlas DOI 10.1038/ncomms3070 is kept).
Run: python3 -I curation/susceptibility_genes_dec26_2026/batch2/add_susceptibility_genes_batch2.py   (run it on the current web/seed_mg05.json: record ids are kept by name, source and disease)"""
import json,os,re,sys,gzip,collections,unicodedata
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,'..','..','..')); W=ROOT+'/web/'
sys.path.insert(0,ROOT+'/curation/pangenome_anchors_dec2026')
import relift as R
META=json.load(open(HERE+'/crossref_meta_batch2.json'))
assert not [d for d,m in META.items() if 'error' in m],[d for d,m in META.items() if 'error' in m]
SP="Triticum aestivum (bread wheat)"
def fam(s): return re.sub(r'[^A-Za-z]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode())
def clean(s): return s.replace('\u2010','-').replace('\u2011','-').replace('&amp;','&')
for _m in META.values():
    _m['title']=re.sub(r'\s+([\-\u2010\u2011\u2013])',r'\1',clean(_m['title'])); _m['journal']=clean(_m['journal'])
    _m['authors']=[[clean(f),clean(g)] for f,g in _m['authors']]
taken={'Wang2014','AcevedoGarcia2017','Li2022','He2023','Huai2020'}; KEY={}
for d in sorted(META):
    m=META[d]; k=fam(m['authors'][0][0])+str(m['year']); k0=k; i=0
    while k in taken: i+=1; k=k0+chr(96+i)
    taken.add(k); KEY[d]=k
def initials(g): return ''.join(p[0] for p in re.split(r'[\s.\-]+',g) if p)
def cite(d):
    m=META[d]; au=[f"{f} {initials(g)}" for f,g in m['authors']]
    a=', '.join(au) if len(au)<=3 else ', '.join(au[:3])+', et al.'
    pg=m.get('page'); vol=m.get('volume'); tail=f"{m['journal']} {vol}"+(f":{pg}" if pg else '') if vol else m['journal']
    return f"{a} ({m['year']}) {m['title']}. {tail}", f"{m['authors'][0][0]} et al. ({m['year']})"
# gene positions (RefSeq v1.0 from the IWGSC v1.1 gene cache)
_c=json.load(gzip.open(ROOT+'/curation/liftover_tools/_ref_cache.json.gz','rt')); REF={g:tuple(v) for g,v in _c['ref'].items()}
CUR_CHR=("curated susceptibility gene (26 Dec 2026): chromosome from the source paper (see note); no verifiable RefSeq coordinate could be assigned from the open text, so this is a chromosome-only record")
CUR_NOCHR=("curated susceptibility gene (26 Dec 2026): the source paper (abstract or open text) gives no chromosome, so the record carries no chromosome and no position; nothing was inferred")
CUR_GENE=("curated susceptibility gene (26 Dec 2026): chromosome and gene model {g} (IWGSC RefSeq v1.1 annotation) as named in the source paper; placed at the position of that gene model "
          "(RefSeq v1.0 from the v1.1 gene cache, RefSeq v2.1 converted from RefSeq v1.0, cultivar assemblies by anchor liftover)")
CUR_GENE_BLAST=("curated susceptibility gene (26 Dec 2026): chromosome from the source paper; gene model {g} (IWGSC RefSeq v1.1 annotation) found on 31 Dec 2026 by blastn (Ensembl BLAST) of the paper's own sequence, not named in the paper; placed at the position of that gene model (RefSeq v1.0 from the v1.1 gene cache, RefSeq v2.1 converted from RefSeq v1.0, cultivar assemblies by anchor liftover)")
CUR_TBL=("curated susceptibility gene (26 Dec 2026): chromosome from the owner's table (Wheat_Related_Genes_Database-v2.xlsx); the source paper was not read in full, so this is a chromosome-only record")
n0=13; RECS=[]; PLACED=0
_OLDF=W+'seed_mg05.json'
OLD=json.load(open(_OLDF))['reports'] if os.path.exists(_OLDF) else []
OLDID={}
for _r in OLD: OLDID.setdefault((_r['name'],_r['source'],_r['disease']),_r['id'])
# details from the owner's table (12 genes); keyed by (record-name prefix, key in D). chr_table: the chromosome of the record comes from the table.
OWN={('Mds-1','MDS1'):dict(country='USA',product='Small heat shock protein (hsp16.9)'),
 ('TaHRC','HRC_A'):dict(donor='Sumai 3 (and Fhb1-bearing lines)',country='USA',copies=1,product='Histidine-rich calcium-binding protein (Fhb1 locus)'),
 ('TaLr34','LR34'):dict(donor='Galaxy-13 (CRISPR-edited lines)',country='Pakistan',product='ABC transporter (Lr34/Yr18 locus)'),
 ('TaMP','MP'):dict(effector='Secreted protease from Pst',donor='Wheat knockout lines (TaMP-KO)',country='China',product='Plasma membrane-anchored N-myristoylated protein (TaNO7)'),
 ('TaNAC35','NAC35'):dict(donor='Thatcher + Lr14b (TcLr14b)',country='China',product='NAC transcription factor (1164 bp ORF)'),
 ('TaS3','S3'):dict(donor='Common wheat (compatible host lines)',country='China; Switzerland',product='SUMO-pathway related susceptibility protein'),
 ('TaCAMTA4','CAMTA4_A'):dict(donor='Common wheat (VIGS silenced lines)',country='China',product='Calmodulin-binding transcription activator 4'),
 ('TaMCA1','MCA1'):dict(donor='Common wheat (BSMV-VIGS silenced lines)',country='China',product='Type I metacaspase (homolog of AtMC1)'),
 ('TaCDPK27','CDPK27'):dict(donor='Common wheat (silenced lines)',country='China',product='Calcium-dependent protein kinase 27 (1875 bp ORF, 624 aa)'),
 ('TaClpS1','CLPS1'):dict(donor='Common wheat',country='China',product='Clp protease adaptor subunit S1 (161 aa)'),
 ('TaSDN1','SDN1'):dict(effector='Viral virulence protein (suppressed by GRIK1-SnRK1)',donor='Wheat edited lines',country='China',product='Small RNA degrading nuclease 1'),
 ('TaHA2','HA2'):dict(effector='PstCFEM2',donor='Common wheat',country='China',product='Plasma membrane H+-ATPase 2')}
FULL30={'CDPK27':'The main text was read in full on 30 Dec 2026 (the additional files were not downloaded).','CLPS1':'The main text was read in full on 30 Dec 2026; the additional files (Fig. S1, Fig. S2 and Table S1 of primers) were downloaded and read on 31 Dec 2026 and give no gene models.',
 'MCA1':'The main text was read in full on 30 Dec 2026; the supplementary file (Supplementary Figs 1 to 3 and primers) was downloaded and read on 31 Dec 2026 and gives no gene models.','CAMTA4_A':'The main text and the supplementary datasets were read in full on 30 Dec 2026.',
 'MDS1':'The main text and the supplementary information were read in full on 30 Dec 2026.','SDN1':'The main text and Appendix S1 were read in full on 30 Dec 2026.'}  # fourth stage
FULL31={'S3':'The main text was read in full on 31 Dec 2026 (PDF saved from the owner\'s university access; the supplementary files were not downloaded).',
 'LR34':'The main text was read in full on 31 Dec 2026 (PDF saved from the owner\'s university access; the supplementary files were not downloaded).',
 'MP':'The main text, Methods, Supplementary Data 1 to 5 and the Reporting Summary were read in full on 31 Dec 2026 (files saved from the owner\'s university access; the Supplementary Figures and the Source Data were not downloaded).',
 'NAC35':'The main text was read in full on 31 Dec 2026 (PDF saved from the owner\'s university access).',
 'HRC_A':'The main text and Methods were read in full on 31 Dec 2026 (PDF saved from the owner\'s university access); the Supplementary Information and Supplementary Tables 1 to 6 were downloaded and read the same day.'}  # fifth stage
FULL30.update(FULL31)
_OWNW={'effector':'pathogen effector','donor':'resistance source','country':'country','copies':'number of copies to disrupt','product':'gene product'}
def own(r,dkey):
    for (pre,k),o in OWN.items():
        if k==dkey and r['name'].startswith(pre):
            if r['name']=='TaMP' and r['disease']!='Stripe rust': o={x:v for x,v in o.items() if x!='effector'}
            for f in _OWNW:
                if f in o: r[f]=o[f]
            w=([ 'chromosome'] if o.get('chr_table') else [])+[_OWNW[f] for f in _OWNW if f in o]
            if o.get('chr_table'): r['curation']=CUR_TBL
            r['_own']=" The owner's table (Wheat_Related_Genes_Database-v2.xlsx, 26 Dec 2026) supplies the "+", ".join(w[:-1])+" and "+w[-1]+"; its DOI and citation were checked against Crossref"+(". "+FULL30[dkey] if dkey in FULL30 else " and the paper was not read in full.")
            return
def mk(name,trait,ch,doi,grade,ev,note,gid=None):
    global n0,PLACED
    n0+=1; src="SU_"+KEY[doi]; short=cite(doi)[1]
    r={"id":f"SU-{n0:04d}","name":name,"cls":"SU","disease":trait,"trait":trait,"trait_kind":"named","chr":ch,"start":None,"end":None,"peak":None,"ref":"RefSeq v2.1","marker":"",
       "pve":"","stat":"","source":src,"grade":grade,"curation":CUR_CHR if ch else CUR_NOCHR,"evidence":ev,"asm":{},"species":SP}
    tail=" Added as a Susceptibility gene (26 Dec 2026)."
    if gid and ch and gid in REF and REF[gid][0]==ch:
        c,p=REF[gid]; res=R.L.lift(c,p,p,R.anc,R.v21); p=round(p,6)
        r.update({"marker":gid,"ref":"RefSeq v1.0","peak":p,"curation":CUR_GENE.format(g=gid)})
        r["asm"]={"RefSeq v1.0":{"chr":c,"flag":"as_reported","peak":p}}
        if 'start' in res: r["asm"]["RefSeq v2.1"]={"chr":c,"flag":"converted from RefSeq v1.0","peak":res['start']}
        R.fix(r); PLACED+=1; tail=f" Placed at gene model {gid}."+tail
    elif gid: print('WARNING gene model not usable',gid,name,ch)
    elif ch: tail=" Chromosome-only record."+tail
    r["note"]=f"{ev}. {note}{tail} See {short}.".replace('..','.')
    own(r,_keyname0[doi])
    if '_own' in r: r["note"]=r["note"][:-len(f" See {short}.")]+r.pop('_own')+f" See {short}."
    RECS.append(r); return r
def three(base,items,trait,doi,grade,ev,note,style="par"):
    for ch,gid in items:
        nm=f"{base}-{ch}" if style=="dash" else f"{base} ({ch} copy)"
        mk(nm,trait,ch,doi,grade,ev,note,gid)
PM="Powdery mildew"; SR="Stripe rust"; LR="Leaf rust"; SM="Stem rust"; FHB="Fusarium head blight"
D=dict(EDR1="10.1111/tpj.13599",S3="10.1007/s00299-013-1501-7",MED25="10.1104/pp.15.01784",CAMTA23="10.3390/ijms241210224",DND="10.3390/ijms25031695",POD70="10.1094/PHYTO-01-23-0001-FI",
 CDPK27="10.1186/s12870-023-04140-y",HDT701="10.3390/ijms21072640",MET1="10.3390/jof11120876",SWI3B="10.3390/jof12010068",SWI3D="10.3390/microorganisms13122779",
 PSBP="10.3389/fpls.2024.1452281",MIR397="10.3390/plants12173096",PSIPK1="10.1016/j.cell.2022.06.027",WRKY19="10.1093/plcell/koac001",WRKY27="10.1093/plphys/kiaf257",
 STP3="10.1111/nph.18331",STP6="10.1104/pp.19.00632",SWEET14D="10.1126/sciadv.adv1760",BCAT1="10.1093/plcell/koab049",GW2="10.1111/pbi.14536",BLN1="10.1093/plphys/kiac112",
 RAC6="10.3389/fpls.2020.00716",RBP1="10.1111/mpp.13364",HA2="10.1093/plcell/koag021",TGA13="10.1016/j.plantsci.2025.112758",ELP2="10.1111/mpp.70225",CESA7="10.1007/s44154-025-00244-7",
 NAC1="10.3389/fpls.2015.00108",NAC30="10.1111/jipb.12627",LSD1="10.1016/j.plaphy.2013.07.009",ADF3="10.3389/fpls.2015.01214",MDHAR4="10.1016/j.plaphy.2013.12.015",
 MDAR6="10.1111/ppl.12355",DIR12="10.3389/fpls.2017.00521",ROP10="10.1016/j.plantsci.2021.110937",CLPS1="10.1186/s12870-020-02762-0",MCA1="10.1038/srep26946",
 ZFP8="10.1186/s12870-024-05843-6",LR34="10.1007/s10142-025-01751-6",CSN5_LR="10.1111/mpp.12467",CSN5_SR="10.1111/mpp.13034",NAC35="10.1007/s00438-020-01746-x",
 NAC2122="10.1111/mpp.12089",CAMTA4_A="10.1038/s41598-018-36385-1",CAMTA4_B="10.1093/plphys/kiae443",NPR1="10.1111/nph.16748",MYC4="10.3389/fpls.2022.962973",MKP1="10.1111/pbi.14312",
 RSFS="10.1111/pce.15172",HRC_A="10.1038/s41588-019-0425-8",HRC_B="10.1093/plphys/kiac352",NFXL1="10.1094/MPMI-11-19-0332-R",TIR1="10.1111/jipb.12992",EIF4E="10.1111/pbi.14002",
 PDIL5="10.1111/nph.18002",PP2AC="10.3389/fpls.2018.01437",VQ22="10.1094/PHYTO-02-23-0058-FI",MDS1="10.1038/ncomms3070",SDN1="10.15252/embj.2021110521",IMP="10.1111/pbi.14204")
D['MP']="10.1038/s41477-026-02324-6"
assert all(v in META for v in D.values()),[v for v in D.values() if v not in META]
_keyname0={v:k for k,v in D.items()}
# ============================================================ POWDERY MILDEW (Blumeria graminis f. sp. tritici, Bgt)
three("TaEDR1",[("1A",None),("1B",None),("1D",None)],PM,D['EDR1'],"A","Knock-down of TaEDR1 by virus-induced gene silencing or RNA interference enhanced wheat resistance to powdery mildew; CRISPR/Cas9 modification of all three TaEDR1 homoeologs produced Taedr1 plants that were resistant to powdery mildew and did not show mildew-induced cell death, with no off-target mutations detected",
      "The full text names the three homoeologs TaEDR1-1A (chromosome 1AS, 959 amino acids), TaEDR1-1B (1BL, 963) and TaEDR1-1D (1DL, 962); no gene model is given.",style="dash")
mk("TaS3",PM,None,D['S3'],"B","TaS3 (Triticum aestivum susceptibility), a gene encoding a ubiquitin-like protease 1 (ULP1) family protein, was found exclusively expressed in the susceptible cultivar; transient gene silencing (interference) by biolistic transformation of wheat epidermal cells decreased pathogen penetration by 19%, and overexpression increased susceptibility",
   "The full text gives no chromosome and no gene model, so the record carries no chromosome. The gene was identified from the GeneChip probe set Ta.611.1.A1_at (GenBank EST BG909123, 678 bp) and a second EST (CD873617, 765 bp), extended by 5'RACE to a 2,277-bp sequence (TaS3_long; open reading frame of 381 amino acids, 43.7 kDa); a homolog exists in Triticum urartu (KD179000.1) and the protein localizes to the nucleus in Nicotiana benthamiana. The cultivar was Yumai 13 (susceptible; Hongyou and Chiyacao are resistant). Transient RNAi lowered the relative penetration efficiency to 81.8 ± 3.6% of the control (840 versus 905 cells, P = 0.002) and transient overexpression raised it to 114.3 ± 3.1% (638 versus 712 cells, P = 0.005); both are transient single-cell assays, so the grade stays B.")
for ch in ("5A","5B","5D"):
    mk(f"TaMED25 ({ch} copy)",PM,ch,D['MED25'],"B","Knockdown of TaMED25 by barley stripe mosaic virus-induced gene silencing reduced bread wheat susceptibility to the powdery mildew fungus during the compatible interaction; TaMED25 interacts with the negative regulator TaEIL1 and synergistically activates TaERF1 transcription",
       "The paper identified three homoeoalleles of TaMED25 and mapped them to chromosomes 5A, 5B and 5D.")
evc=("Knockdown of {g} expression by transient or virus-induced gene silencing compromised wheat post-penetration susceptibility to Blumeria graminis f. sp. tritici, whereas transient overexpression enhanced post-penetration susceptibility; "
     "expression of the positive regulators TaSARD1 and TaEDS1 was potentiated by silencing of TaCAMTA2 and TaCAMTA3")
three("TaCAMTA2",[("4A","TraesCS4A02G407100"),("4B","TraesCS4B02G306300"),("4D","TraesCS4D02G304500")],PM,D['CAMTA23'],"B",evc.format(g="TaCAMTA2"),"The paper places the three copies of TaCAMTA2 on chromosomes 4A, 4B and 4D and names their gene models.",style="dash")
three("TaCAMTA3",[("2A","TraesCS2A02G163000"),("2B","TraesCS2B02G188800"),("2D","TraesCS2D02G169900")],PM,D['CAMTA23'],"B",evc.format(g="TaCAMTA3"),"The paper places the three copies of TaCAMTA3 on chromosomes 2A, 2B and 2D and names their gene models.",style="dash")
evd=("Silencing of wheat {g} compromised susceptibility to Blumeria graminis f. sp. tritici, whereas overexpression enhanced susceptibility; "
     "the paper identifies TaDND1 and TaDND2 as wheat susceptibility (S) genes facilitating infection, negatively regulated by the transcriptional corepressor TaTPR1")
three("TaDND1",[("5A","TraesCS5A02G395300"),("5B","TraesCS5B02G400100"),("5D","TraesCS5D02G404600")],PM,D['DND'],"B",evd.format(g="TaDND1"),"The paper names the three TaDND1 copies on chromosomes 5A, 5B and 5D.",style="dash")
three("TaDND2.1",[("3A","TraesCS3A02G316300"),("3B","TraesCS3B02G350500"),("3D","TraesCS3D02G315000")],PM,D['DND'],"B",evd.format(g="TaDND2"),"The paper names the three TaDND2.1 copies on chromosomes 3A, 3B and 3D.",style="dash")
three("TaDND2.2",[("1A","TraesCS1A02G321700"),("1B","TraesCS1B02G334100"),("1D","TraesCS1D02G322000")],PM,D['DND'],"B",evd.format(g="TaDND2"),"The paper names the three TaDND2.2 copies on chromosomes 1A, 1B and 1D.",style="dash")
mk("TaPOD70",PM,None,D['POD70'],"B","Knocking down TaPOD70 (a secretory class III peroxidase) by virus-induced gene silencing increased wheat resistance to Bgt compared with control plants, with reduced hyphal development and enhanced H2O2 production; the paper describes TaPOD70 as a potential susceptibility factor",
   "The abstract does not state the chromosome.")
mk("TaCDPK27",PM,None,D['CDPK27'],"B","Silencing TaCDPK27 (a calcium-dependent protein kinase gene) improved wheat seedling resistance to powdery mildew, with fewer Bgt hyphae on silenced leaves, higher reactive oxygen species, more programmed cell death and inhibited autophagy",
   "The full text states no chromosome and no gene model for TaCDPK27, so the record carries no chromosome.")
three("TaHDT701",[("1A",None),("1B",None),("1D",None)],PM,D['HDT701'],"B","Knockdown of TaHDT701 (a histone deacetylase of the HD2 type), and of its partners TaHDA6 and TaHOS15, by virus-induced gene silencing resulted in enhanced wheat powdery mildew resistance; the TaHDT701-TaHDA6-TaHOS15 complex suppresses defense genes such as TaPR1, TaPR2, TaPR5 and TaWRKY45",
      "The paper mapped three highly homologous TaHDT701 sequences (TaHDT701-A, -B, -D) on chromosomes 1A, 1B and 1D.")
three("TaMET1",[("2A","TraesCS2A02G235900"),("2B","TraesCS2B02G260800"),("2D","TraesCS2D02G241800")],PM,D['MET1'],"B","Silencing of TaMET1 (DNA methyltransferase) led to salicylic acid overaccumulation and enhanced powdery mildew resistance, whereas overexpression compromised resistance to Bgt; TaMET1 epigenetically suppresses the SA biosynthesis activator gene TaSARD1",
      "The paper names the three TaMET1 copies on chromosomes 2A, 2B and 2D.",style="dash")
three("TaSWI3B",[("6A","TraesCS6A02G167800"),("6B","TraesCS6B02G195400"),("6D","TraesCS6D02G156700")],PM,D['SWI3B'],"B","TaSWI3B silencing attenuated wheat powdery mildew susceptibility, whereas overexpression enhanced susceptibility; TaSWI3B (SWI3B subunit of the SWI/SNF chromatin remodeling complex) suppresses TaSARD1 transcription and salicylic acid biosynthesis, and the paper describes it as a susceptibility gene",
      "The paper names the three TaSWI3B copies on chromosomes 6A, 6B and 6D.",style="dash")
three("TaSWI3D",[("4A","TraesCS4A02G261600"),("4B","TraesCS4B02G053000"),("4D","TraesCS4D02G053300")],PM,D['SWI3D'],"B","Silencing of TaSWI3D potentiated wheat powdery mildew resistance, whereas overexpression attenuated resistance to Bgt; TaSWI3D maintains epigenetic suppression of the SA biosynthesis activator TaSARD1",
      "The paper names the three TaSWI3D copies on chromosomes 4A, 4B and 4D.",style="dash")
mk("TaPsbP4A-1",PM,"4A",D['PSBP'],"B","The silencing of TaPsbP4A-1 (a newly identified photosystem II subunit P gene) increased the resistance of common wheat Bainong AK58 to Bgt; TaPsbP4A-1 expression was induced by Bgt",
   "The full text lists TaPsbP4A-1 as TraesCS4A02G101500 (chromosome 4A); the homoeologs are named TaPsbP4B-2 and TaPsbP4D-2.","TraesCS4A02G101500")
mk("tae-miR397",PM,None,D['MIR397'],"C","Overexpression of tae-miR397 in common wheat Bainong207 enhanced susceptibility to powdery mildew at the seedling and adult stages, with faster Bgt spore germination and mycelial growth than in the wild type; the paper concludes that tae-miR397 is a negative regulator of resistance to powdery mildew",
   "Grade C: the evidence is overexpression, not loss of function. The full text predicts the target gene Tae-WIP (wound-induced protein) as TraesCS6A02G134500; the chromosome of the miR397 locus itself is not stated, so none is set.")
three("TaMKP1",[("1A","TraesCS1A02G045300"),("1B","TraesCS1B02G058600"),("1D","TraesCS1D02G046000")],PM,D['MKP1'],"A","CRISPR/Cas9 knock-down mutants of TaMKP1 (MAP kinase phosphatase 1) showed enhanced resistance to powdery mildew (Bgt) and also to stripe rust, and had higher yield than wild type without infection; TaMKP1 interacts directly with TaMPK3/4/6, which are required for MAPK-mediated defence signalling",
      "The paper names the three TaMKP1 homoeologs on chromosomes 1A, 1B and 1D.")
three("TaRsfS",[("5A",None),("5B",None),("5D",None)],PM,D['RSFS'],"A","TaRsfS knockout (TaRsfS-KO) increased wheat resistance to powdery mildew and stripe rust without affecting key agronomic traits, whereas overexpression reduced resistance; TaRsfS interacts with TaOPR1 (jasmonic acid biosynthesis) and reduces JA production",
      "The full text reports three copies of TaRsfS on chromosomes 5AL, 5BL and 5DL, all three mutated by CRISPR-Cas9 in the knockout line; no gene models are given.",style="dash")
# ============================================================ STRIPE RUST (Puccinia striiformis f. sp. tritici, Pst)
three("TaPsIPK1",[("6A",None),("6B",None),("6D",None)],SR,D['PSIPK1'],"A","CRISPR-Cas9 inactivation of the receptor-like cytoplasmic kinase gene TaPsIPK1 in wheat confers broad-spectrum resistance against Pst without impacting important agronomic traits in two years of field tests; the Pst effector PsSpg1 binds TaPsIPK1 and the disruption leads to immune priming without constitutive defense activation",
      "The full text names the three homoeologs TaPsIPK1-6A, TaPsIPK1-6B and TaPsIPK1-6D (all three edited together by three guide RNAs in the knockout line); the chromosomes are taken from these names and no gene models are given in the text.",style="dash")
_ev19="Wheat mutant lines with mutations in all three TaWRKY19 copies conferred strong resistance to Pst by enhancing host ROS accumulation, whereas stable overexpression of TaWRKY19 increased susceptibility to an avirulent Pst race; TaWRKY19 represses TaNOX10 and the three paralogous genes have partially redundant roles"
_n19="The full text names the three paralogs TaWRKY19-2A, TaWRKY19-2B and TaWRKY19-2D; no gene models are given."
mk("TaWRKY19-2A",SR,"2A",D['WRKY19'],"A",_ev19,_n19+" The Cas9 mutants tawrky19-A (2A edited) and tawrky19-AB (2A and 2B edited) were strongly resistant to Pst.")
mk("TaWRKY19-2B",SR,"2B",D['WRKY19'],"A",_ev19,_n19+" The Cas9 mutants tawrky19-B (2B edited) and tawrky19-AB (2A and 2B edited) were strongly resistant to Pst.")
mk("TaWRKY19-2D",SR,"2D",D['WRKY19'],"B","Silencing of all three TaWRKY19 copies by virus-induced gene silencing (two RNAi fragments) increased wheat resistance to Pst, and the abstract reports that mutant lines with mutations in all three TaWRKY19 copies conferred strong resistance; TaWRKY19 represses TaNOX10 and the three paralogous genes have partially redundant roles",
   _n19+" Grade B because the mutants described in the text read carry edits in 2A and 2B, and 2D is supported by silencing of all three copies and by the abstract.")
_ev27="Knockdown (downregulation) of TaWRKY27 in wheat conferred increased resistance to Pst, while overexpression substantially decreased resistance and increased auxin accumulation; TaWRKY27 activates TaACO3 and TaSRG1, which also negatively regulate resistance"
three("TaWRKY27",[("3A","TraesCS3A02G347500"),("3B","TraesCS3B02G379200"),("3D","TraesCS3D02G341100")],SR,D['WRKY27'],"B",_ev27,
      "The full text names three subgenome copies, TaWRKY27-3A (TraesCS3A02G347500), TaWRKY27-3B (TraesCS3B02G379200) and TaWRKY27-3D (TraesCS3D02G341100); the overexpression plants carry the 3D copy.",style="dash")
three("TaSTP3",[("2A","TraesCS2A02G259500"),("2B","TraesCS2B02G282400"),("2D","TraesCS2D02G264200")],SR,D['STP3'],"B","RNA interference (RNAi) of the sugar transporter TaSTP3 in wheat showed that TaSTP3 confers enhanced susceptibility to Pst, and overexpression increased sucrose accumulation and suppressed defense-related genes; TaWRKY19, TaWRKY61 and TaWRKY82 activate TaSTP3",
      "The full text names the three copies TaSTP3-2A (TraesCS2A02G259500), TaSTP3-2B (TraesCS2B02G282400) and TaSTP3-2D (TraesCS2D02G264200); the RNAi lines are TaSTP3-RNAi-5 and -15.",style="dash")
_ev6="Knockdown of the sugar transporter TaSTP6 by barley stripe mosaic virus-induced gene silencing reduced wheat susceptibility to Pst pathotype CYR31, and ABA induces TaSTP6 expression; overexpression in Arabidopsis promoted susceptibility to powdery mildew and glucose accumulation"
three("TaSTP6",[("2A","TraesCS2A02G205500"),("2B","TraesCS2B02G232900"),("2D",None)],SR,D['STP6'],"B",_ev6,
      "The full text names the three copies TaSTP6-2A (TraesCS2A02G205500), TaSTP6-2B (TraesCS2B02G232900) and TaSTP6-2D (TraesCS2D02G230100LC, a low-confidence IWGSC v1.1 model that is not in the gene table used for placement, so the 2D copy is placed on its chromosome only); TaSTP6-2D was used to construct the silencing and expression vectors.",style="dash")
mk("TaSWEET14d",SR,"1D",D['SWEET14D'],"A","Knockout of TaSWEET14d (a Pst-induced SWEET sugar transporter) led to enhanced wheat resistance to Pst, whereas overexpression promoted susceptibility to stripe rust and sugar accumulation in leaves; the wheat repressor TaMYB50 suppresses TaSWEET14d and the effector Pst15882 prevents this repression",
   "The paper gives TaSWEET14d as TraesCS1D02G052700 on chromosome 1D (the subgenome copies on 1A, TraesCS1A02G050400, and 1B, TraesCS1B02G066900, are not expressed).","TraesCS1D02G052700")
three("TaBCAT1",[("4A","TraesCS4A02G059800"),("4B","TraesCS4B02G235400"),("4D","TraesCS4D02G236800")],SR,D['BCAT1'],"A","TaBCAT1 (branched-chain amino acid aminotransferase) is required for yellow (stripe) and stem rust infection; TILLING mutants (Kronos) with premature-stop or splice-acceptor mutations in TaBCAT1-A and TaBCAT1-B supported limited sporulation, and the double mutant displayed an almost completely resistant phenotype to Pst isolate 13/14, with raised salicylic acid and defense-gene expression",
      "The paper names the three homoeologous copies of TaBCAT1 on chromosomes 4A, 4B and 4D.")
mk("TaGW2",SR,None,D['GW2'],"B","TaGW2 (an E3 ubiquitin ligase known to reduce kernel size and weight) knockdown lines showed enhanced resistance to multiple Pst races, whereas overexpression reduced the host defence response and promoted Pst growth; TaGW2 degrades TaSnRK1\u03b3 and TaVPS24",
   "The full text uses the copy TaGW2-6A in its interaction and ubiquitination assays but gives no chromosome for the gene knocked down by RNAi, so none is set.")
for ch,acc in (("4A","AK333112.1"),("5B","OM803180"),("5D","OM803181")):
    mk(f"TaBln1 ({ch} copy)",SR,ch,D['BLN1'],"B","Knockdown of TaBln1 (Blufensin1, a susceptibility factor of basal defense) by virus-induced gene silencing reduced Pst growth and development and enhanced the host defense response; TaBln1 interacts with TaCaM3 and reduces Ca2+ influx",
       f"The paper lists the copies TaBln1-4A (AK333112.1), TaBln1-5B (OM803180) and TaBln1-5D (OM803181); this record is the {ch} copy ({acc}).")
three("TaRac6",[("6A",None),("6B",None),("6D",None)],SR,D['RAC6'],"B","Silencing of TaRac6 (a small G protein) by virus-induced gene silencing enhanced the resistance of wheat Suwon 11 to Pst (CYR31) with fewer uredinia, inhibited hyphal growth and more H2O2; the paper describes TaRac6 as a potential susceptibility factor that negatively regulates the ROS burst",
      "The paper states that the gene has three copies located on 6A, 6B and 6D.")
three("TaRBP1",[("2A",None),("2B",None),("2D",None)],SR,D['RBP1'],"B","Knockdown of TaRBP1 (RNA-binding protein 1) by virus-induced gene silencing conferred strong resistance to Pst by enhancing ROS accumulation and cell death; TaRBP1 stabilizes TaGLTP and negatively regulates stripe rust resistance",
      "The paper found three copies of TaRBP1 (97% sequence similarity) on chromosomes 2A, 2B and 2D.")
mk("TaHA2",SR,None,D['HA2'],"A","CRISPR-Cas9-mediated inactivation of TaHA2 (plasma membrane H+-ATPase) in wheat conferred broad-spectrum resistance against multiple rust pathogens without compromising agronomic traits, whereas overexpression exacerbated apoplastic acidification and Pst susceptibility; the effector PstCFEM2 binds TaHA2",
   "The abstract does not state the chromosome.")
mk("TaTGA13",SR,"3A",D['TGA13'],"A","Virus-induced gene silencing of TaTGA13 (one of 38 wheat TGA transcription factors) enhanced stripe rust resistance, and a Kronos TILLING mutant of the gene (kronos984, premature stop codon at position 238,686,660 on chromosome 3A) was used in the stripe rust assays; the authors state that the VIGS assay and the mutant phenotype confirmed TaTGA13 as a negative regulator of stripe rust resistance, supported by a haplotype analysis of genome-wide association data",
   "The full text gives TaTGA13 as TraesCS3A02G190700 on chromosome 3A; the mutant phenotype is shown in a figure whose data were not in the text read, so the result is taken from the authors' statement.","TraesCS3A02G190700")
three("TaELP2",[("1A","TraesCS1A02G104700"),("1B","TraesCS1B02G116100"),("1D","TraesCS1D02G096900")],SR,D['ELP2'],"B","Transient silencing of TaELP2 (Elongator subunit 2) by virus-induced gene silencing markedly increased wheat resistance to Pst, whereas overexpression had the opposite effect; TaELP2 interacts with TaDCL1 and TaELP3",
      "The paper gives the three TaELP2 gene models as TraesCS1A02G104700, TraesCS1B02G116100 and TraesCS1D02G096900 (chromosomes 1A, 1B and 1D). A Correction to this paper was published (doi 10.1111/mpp.70262).")
three("TaCESA7",[("3A","TraesCS3A02G289900"),("3B","TraesCS3B02G324500"),("3D","TraesCS3D02G289600")],SR,D['CESA7'],"A","Knockdown of the cellulose synthase TaCESA7 by RNA interference and virus-induced gene silencing restricted Pst hyphal spread and promoted ROS accumulation, lignin deposition and PR gene expression, and CRISPR-Cas9-mediated inactivation of TaCESA7 conferred broad-spectrum resistance to Pst without affecting agronomic traits; stable overexpression weakened resistance",
      "The paper lists TaCESA7 A, B and D as TraesCS3A02G289900, TraesCS3B02G324500 and TraesCS3D02G289600.")
mk("TaNAC1",SR,None,D['NAC1'],"B","Knockdown of TaNAC1 (a NAC1 subgroup transcription factor) with barley stripe mosaic virus-induced gene silencing enhanced stripe rust resistance; overexpression in Arabidopsis gave enhanced susceptibility to Pseudomonas syringae DC3000",
   "The abstract and the open text do not state the chromosome.")
mk("TaNAC30",SR,None,D['NAC30'],"B","Silencing of TaNAC30 by virus-induced gene silencing inhibited colonization of the virulent Pst isolate CYR31 and enhanced resistance with increased H2O2 accumulation",
   "The abstract does not state the chromosome.")
mk("TaLSD1",SR,None,D['LSD1'],"B","Knocking down TaLSD1 (a zinc finger negative regulator of programmed cell death) by virus-induced gene silencing increased wheat resistance against Pst with an enhanced hypersensitive response, higher PR1 expression and reduced Pst hyphal growth",
   "The abstract does not state the chromosome.")
three("TaADF3",[("5A",None),("5B",None),("5D",None)],SR,D['ADF3'],"B","Virus-induced silencing of the TaADF3 copies (actin-depolymerizing factor) enhanced wheat resistance to avirulent Pst and reduced susceptibility to virulent Pst, with hindered pathogen penetration and haustoria formation",
      "The paper describes TaADF3 as a three-copy gene located on chromosomes 5AL, 5BL and 5DL.")
mk("TaMDHAR4",SR,None,D['MDHAR4'],"B","Knockdown of TaMDHAR4 (monodehydroascorbate reductase) by virus-induced gene silencing enhanced wheat resistance to Pst by inhibiting sporulation in the compatible interaction, with more necrotic area at infection sites and suppressed hypha elongation",
   "The abstract does not state the chromosome.")
mk("TaMDAR6",SR,"7D",D['MDAR6'],"B","TaMDAR6 (monodehydroascorbate reductase) knocked-down plants showed increased H2O2 production and programmed cell death and significantly reduced initial pathogen development upon Pst infection; the paper concludes that TaMDAR6 contributes to plant susceptibility",
   "The full text places the silenced gene on chromosome 7DL (GenBank KP201873); the other two copies, TaMDAR6-a (7AL) and TaMDAR6-b (7BL), were not silenced by the construct.")
mk("TaDIR1-2",SR,None,D['DIR12'],"B","Knocking down TaDIR1-2 (a lipid transfer protein ortholog of AtDIR1) through virus-induced gene silencing increased wheat resistance to Pst with hypersensitive response, more H2O2 and SA and higher TaPR1, TaPR2, TaPAL and TaNOX expression",
   "The text does not state the chromosome; Supplementary Table S2 gives the silencing fragment as 100% identical to the IWGSC survey-sequence gene TRIAE_5AS_AA1263280.1 (and 93% to TRIAE_5BS_AA1380450.1), which is not a chromosome assignment of the gene, so none is set.")
mk("TaRop10",SR,None,D['ROP10'],"B","Knocking down TaRop10 (a small GTP-binding protein) and TaTrxh9 with BSMV-VIGS showed that they negatively regulate defense signaling in response to Pst infection",
   "The abstract does not state the chromosome.")
three("TaClpS1",[("2A","TraesCS2A02G022700"),("2B",None),("2D",None)],SR,D['CLPS1'],"B","Knockdown of TaClpS1 via virus-induced gene silencing increased wheat resistance against Pst, with more hypersensitive response, ROS and TaPR1/TaPR2 expression and fewer haustoria, shorter infection hyphae and smaller infection area",
      "The paper found six wheat homologs of AtClpS1 on chromosomes 2A, 2B, 2D, 3A, 3B and 3D, with TaClpS1-2A, -2B and -2D clustering as TaClpS1 (the 3A, 3B and 3D homologs, TaClpS1H, fall outside that group and were not studied); the two VIGS fragments were designed to silence all three copies (2A, 2B, 2D); the 2A gene model is TraesCS2A02G022700 (Ensembl Plants, GenBank MW233893) and the text gives no gene models for the 2B and 2D copies.")
three("TaMCA1",[("1A",None),("1B",None),("1D",None)],SR,D['MCA1'],"B","Knockdown of TaMCA1 (a type I metacaspase) via virus-induced gene silencing enhanced plant disease resistance to Pst and H2O2 accumulation",
      "The paper cloned TaMCA1 from Suwon 11 (GenBank KU958719) and, by alignment with the Chinese Spring genome sequence, found three copies located on chromosomes 1A, 1B and 1D; it gives no gene models.")
mk("TaZFP8-5B",SR,"5B",D['ZFP8'],"B","Knocking down the expression of TaZFP8 (a C2H2 zinc finger protein, TaZFP8-5B) by virus-induced gene silencing increased wheat resistance to Pst, whereas overexpression of TaZFP8-5B reduced resistance to stripe rust and rice resistance to Magnaporthe oryzae",
   "The paper gives TaZFP8-5B as TraesCS5B02G229800.","TraesCS5B02G229800")
mk("TaNAC21/22",SR,None,D['NAC2122'],"B","Silencing of the individual gene showed that TaNAC21/22, the NAC transcription factor target of tae-miR164, negatively regulates wheat resistance to stripe rust",
   "The abstract does not state the chromosome; the Plant Biotechnology Journal paper on the miR171a-TaSCL6-1 module (leaf rust) was not used because it does not test TaNAC21/22 loss of function.")
three("TaCSN5",[("2A","TraesCS2A02G504600"),("2B",None),("2D","TraesCS2D02G505300")],SR,D['CSN5_SR'],"B","TaCSN5-RNAi wheat lines showed increased resistance to multiple races of Pst, whereas overexpression of TaCSN5 in wheat significantly increased susceptibility to Pst with decreased SA accumulation; TaCSN5 negatively regulates TaG3NPR1 genes of the SA pathway",
      "The supplementary table of the paper lists the three group 2 copies as TaCSN5-2A (TraesCS2A02G504600), TaCSN5-2B (TraesCS2B01G792000LC, a low-confidence model that is not in the gene table used for placement, so the 2B copy is placed on its chromosome only) and TaCSN5-2D (TraesCS2D02G505300).",style="dash")
three("TaMKP1",[("1A","TraesCS1A02G045300"),("1B","TraesCS1B02G058600"),("1D","TraesCS1D02G046000")],SR,D['MKP1'],"A","CRISPR/Cas9 knock-down mutants of TaMKP1 (MAP kinase phosphatase 1) showed enhanced resistance to stripe rust caused by Pst and also to powdery mildew, and had higher yield than wild type without infection; TaMKP1 interacts directly with TaMPK3/4/6, which are required for MAPK-mediated defence signalling",
      "The paper names the three TaMKP1 homoeologs on chromosomes 1A, 1B and 1D.")
mk("TaMYC4-1B",SR,"1B",D['MYC4'],"A","Knockout of TaMYC4-1BL in Cadenza rendered new resistance to races of stem, leaf and stripe rust pathogens; the gene was upregulated only in susceptible lines in the presence of the pathogens",
   "The paper locates the MYC4 transcription factor on chromosome 1B (TaMYC4-1B, long arm).")
three("TaRsfS",[("5A",None),("5B",None),("5D",None)],SR,D['RSFS'],"A","TaRsfS knockout (TaRsfS-KO) increased wheat resistance to stripe rust and powdery mildew without affecting key agronomic traits, whereas overexpression reduced resistance; TaRsfS interacts with TaOPR1 (jasmonic acid biosynthesis)",
      "The full text reports three copies of TaRsfS on chromosomes 5AL, 5BL and 5DL, all three mutated by CRISPR-Cas9 in the knockout line; no gene models are given.",style="dash")
_evmp_sr=("TaMP (a plasma membrane-anchored N-myristoylated protein, also called TaNO7) relocalizes from the plasma membrane to chloroplasts upon exposure to pathogen-associated molecular patterns; a secreted protease of the rust fungus Puccinia striiformis f. sp. tritici (Pst_SCP) hijacks and promotes this relocalization, increasing wheat susceptibility to rust fungus, and in chloroplasts TaMP promotes the degradation of TaGluTR, a positive regulator of stripe rust resistance; CRISPR-Cas9 inactivation of TaMP-7A in the cultivar Fielder gave two edited lines (TaMP-KO#L3 and TaMP-KO#L11, frameshift deletions) that showed a typical hypersensitive response to the virulent race CYR34, a fungal biomass of about 55% of that in Fielder at 5 days after inoculation and more reactive oxygen species at 24 and 48 hours after inoculation, whereas overexpression lines were more susceptible")
_evmp_lr=("CRISPR-Cas9 inactivation of TaMP-7A (a plasma membrane-anchored N-myristoylated protein that relocalizes to chloroplasts and promotes rust susceptibility) in the cultivar Fielder gave knockout lines (TaMP-KO) that showed reduced urediniospores, more chlorosis around the lesions and a Puccinia triticina (race PKTS) biomass 55% to 70% lower than in Fielder at 8 days after inoculation, whereas TaMPG2A-OE plants developed more urediniospores than Fielder")
_nmp=("The main text names the copy inactivated by CRISPR-Cas9 as TaMP-7A and states that only one copy of TaMP is present in many wheat variety genomes; Supplementary Data 3 (gene sequences used in the study) gives TaMP as TraesCS7A02G074800 (IWGSC RefSeq v1.1 annotation, a high-confidence gene on chromosome 7A), and the record is placed at that gene. Grade A: knockout lines are more resistant. The knockout lines showed no change against Blumeria graminis f. sp. tritici (isolate E09) or Fusarium graminearum. An Author Correction was published (doi 10.1038/s41477-026-02480-9).")
mk("TaMP",SR,"7A",D['MP'],"A",_evmp_sr,_nmp,"TraesCS7A02G074800")
mk("TaMP",LR,"7A",D['MP'],"A",_evmp_lr,_nmp,"TraesCS7A02G074800")
# ============================================================ STEM RUST (Puccinia graminis f. sp. tritici)
three("TaBCAT1",[("4A","TraesCS4A02G059800"),("4B","TraesCS4B02G235400"),("4D","TraesCS4D02G236800")],SM,D['BCAT1'],"A","TaBCAT1 (branched-chain amino acid aminotransferase) is required for yellow (stripe) and stem rust infection, and TaBCAT1 disruption mutants (TILLING lines) had elevated branched-chain amino acid and salicylic acid levels with enhanced defense gene expression; the double mutant (TaBCAT1-A and TaBCAT1-B disrupted) had lesions without sporulation after infection with Pgt isolate UK-01, so that TaBCAT1 disruption reduced susceptibility to both Pst and Pgt",
      "The paper names the three homoeologous copies of TaBCAT1 on chromosomes 4A, 4B and 4D.")
mk("Ta7ANPR1",SM,"7A",D['NPR1'],"A","Knocking out Ta7ANPR1 (an NB-ARC-NPR1 fusion protein gene) enhanced resistance to stem rust; downregulation of all TaNPR1 homologues by virus-induced gene co-silencing, or of the TaG7NPR1 homeologues or Ta7ANPR1 alone, resulted in stem rust resistance, whereas knocking down TaG3NPR1 alone showed no visible change",
   "Chromosome 7A is taken from the gene name Ta7ANPR1 (the three group 7 members are TaG7NPR1 on the homoeologous group 7 chromosomes); the abstract gives no coordinate.")
mk("TaMYC4-1B",SM,"1B",D['MYC4'],"A","Down-regulation of TaMYC4-1B using barley stripe mosaic virus-induced gene silencing (BSMV-VIGS) in the susceptible cultivar Chinese Spring enhanced its resistance to the stem rust pathogen, and knockout of TaMYC4-1BL in Cadenza rendered new resistance to races of stem, leaf and stripe rust",
   "The paper locates the MYC4 transcription factor on chromosome 1B (TaMYC4-1B, long arm).")
# ============================================================ LEAF RUST (Puccinia triticina, Pt)
_evlr=("CRISPR-Cas9 knockout of the homologs of the susceptibility allele TaLr34 (one guide RNA in the conserved exon 11) in the cultivar Galaxy-13: of about 600 immature embryos, 30 regenerated and 21 were transformed T0 plants, and five were edited (editing efficiency 23.8%); three plants (T0-4, T0-9, T0-10) carried homozygous 3-bp deletions in both the A and the D copy (loss of Phe546) and were very resistant, and two plants (T0-1, T0-8) carried a 1-bp deletion in the A copy (frameshift) and were moderately resistant; the T1 lines of the double-deletion plants (T1-4, T1-9, T1-10) were highly resistant (up to 5% leaf area covered) and T1-1 and T1-8 moderately resistant (up to 30%), in glasshouse tests with two leaf rust races (18LRPbTrap-1 and 19LRPbTrap-1) and in field trials from the T1 to the T4 generation (2021 to 2024), without significant differences in agronomic traits or yield")
_nlr=("The full text names two copies of the Lr34 ABC transporter gene, TaLr34-D (TraesCS7D02G080300, chromosome 7D) and TaLr34-A (TraesCS4A02G384800, chromosome 4A; the paper notes that the 4A copy is thought to have been translocated from 7B); the unedited cultivar Galaxy-13 has no natural mutations in either copy. {who}")
mk("TaLr34 (7D copy)",LR,"7D",D['LR34'],"A",_evlr,_nlr.format(who="The D copy was edited only together with the A copy (3-bp deletions in three plants); no plant carried an edit in the D copy alone, so the effect of the D copy by itself was not isolated."),"TraesCS7D02G080300")
mk("TaLr34 (4A copy)",LR,"4A",D['LR34'],"A",_evlr,_nlr.format(who="The A copy was edited in all five plants (a 1-bp deletion alone in two plants, which were moderately resistant, and 3-bp deletions together with the D copy in three plants, which were very resistant)."),"TraesCS4A02G384800")
for _r in RECS[-2:]: _r['copies']=2
for ch,gr in (("2A","A"),("2B","B"),("2D","A")):
    mk(f"TaCSN5-{ch}",LR,ch,D['CSN5_LR'],gr,"Down-regulation of all three TaCSN5 homeologues"+(" or mutations in the homeologues on chromosomes 2A or 2D" if gr=="A" else "")+" resulted in significantly enhanced resistance to leaf rust, with a seven-fold increase in PR1 expression; the paper concludes that the COP9 subunit 5-like gene is a negative regulator of leaf rust resistance",
       f"The paper identified the homeologues on the long arms of group 2 chromosomes (contigs on 2AL, 2BL and 2DL); this record is the {ch} homeologue.")
three("TaNAC35",[("7A",None),("7B",None),("7D",None)],LR,D['NAC35'],"B","BSMV-VIGS of TaNAC35 in the wheat line Thatcher + Lr14b (TcLr14b) gave enhanced resistance (infection type 1) to Puccinia triticina pathotype THTT, which was fully virulent (infection type 4) on control plants, with fewer haustorial mother cells and less mycelial growth",
   "The full text (unigene12520 from RNA-seq; open reading frame of 1,164 bp, 387 amino acids, 96.16% identical to the Aegilops tauschii NAC35-like gene XM_020301342.1) states by BLAST against IWGSC RefSeq v1.0 that the gene has three copies, on chromosomes 7A, 7B and 7D; no gene models are given. The BSMV-VIGS construct was a 250-bp fragment of the 3' end; transcript levels fell by 34%, 71% and 68% at 24, 48 and 120 hours after inoculation. The effect of the fragment on each copy separately was not tested, so the grade stays B.",style="dash")
mk("TaCAMTA4",LR,None,D['CAMTA4_A'],"B","Virus-induced gene silencing-based knockdown of TaCAMTA4 (calmodulin-binding transcription activator) and disease assays verified that silencing of TaCAMTA4 resulted in enhanced resistance to Puccinia triticina race 165; TaCAMTA4 interacts with TaCaM4-1",
   "The full text and the supplementary datasets give no chromosome and no gene model (TaCAMTA4 was obtained by RACE, GenBank KC686696), so the record carries no chromosome.")
mk("TaCAMTA4",LR,"3A",D['CAMTA4_B'],"B","Silencing of TaCAMTA4 increased local H2O2 accumulation and Puccinia triticina resistance in TcLr26 (Lr26 background); TaCAMTA4 binds the TaCAT1 promoter and activates catalase 1, and silencing of TaCAT1 also enhanced resistance",
   "The full text gives TaCAMTA4 as TraesCS3A03G1007300 (IWGSC RefSeq v2.1 annotation, chromosome 3A), which corresponds to the v1.1 gene TraesCS3A02G433300 in the v1.1 to v2.1 gene ID map used here; the record is placed at that gene.","TraesCS3A02G433300")
mk("TaMYC4-1B",LR,"1B",D['MYC4'],"A","Knockout of TaMYC4-1BL in Cadenza rendered new resistance to races of stem, leaf and stripe rust pathogens",
   "The paper locates the MYC4 transcription factor on chromosome 1B (TaMYC4-1B, long arm).")
# ============================================================ FUSARIUM HEAD BLIGHT
mk("TaHRC",FHB,"3B",D['HRC_A'],"A","TaHRC, a gene encoding a putative histidine-rich calcium-binding protein, is the key determinant of Fhb1-mediated resistance to Fusarium head blight; TaHRC encodes a nuclear protein conferring FHB susceptibility and a deletion spanning the start codon of this gene results in FHB resistance (TaHRC-R allele)",
   "TaHRC is the gene underlying the Fhb1 locus, which the full text places on chromosome 3BS (contig Ctg0954b of Chinese Spring); the paper and its supplements give no TraesCS gene model (Supplementary Table 2 names the gene by its GenBank CDS, CBH32655.1). The record is placed at TraesCS3B02G019900, found on 31 Dec 2026 by blastn (Ensembl BLAST, Transcripts database of Chinese Spring, IWGSC) of the paper's own TaHRC-S sequence (GenBank MK450309): the best hit is TraesCS3B02G019900.1 (98.9% identity over 850 bp, with two further hits on the same transcript), a high-confidence IWGSC v1.1 gene on 3B; the homoeologs TraesCS3A02G024900 (94.4%) and TraesCS3D02G021200 (93.3%) agree with the A and D identities given in the paper. TaHRC-S was cloned as a 2,650-bp sequence from the susceptible near-isogenic line (GenBank MK450309) and TaHRC-R as a 2,041-bp sequence (MK450312); the encoded protein has 261 amino acids and the resistant allele has a deletion that removes the start codon. The A and D homoeologs are more than 94% and 93% identical, and TaHRC-S is expressed from the B genome only. In Bobwhite, RNAi (three of ten independent events carried the construct) and CRISPR-Cas9 (19 positive T0 lines; the lines 9427-Mut and 17149-Mut carry different 1-bp insertions that cause a frameshift and an early stop) lowered Fusarium head blight severity in T1 and T2 plants.","TraesCS3B02G019900")["curation"]=CUR_GENE_BLAST.format(g="TraesCS3B02G019900")
mk("TaHRC",FHB,None,D['HRC_B'],"C","Reports that a wild-type allele of TaHRC suppresses the calcium-mediated immune response to Fusarium graminearum infection and facilitates the spread of Fusarium head blight symptoms within a wheat spike",
   "Grade C: only the highlight summary of this paper could be read, so the experimental detail is not recorded.")
three("TaNFXL1",[("7A",None),("7B",None),("7D",None)],FHB,D['NFXL1'],"A","Functional testing using both virus-induced gene silencing and CRISPR-mediated genome editing indicated that TaNFXL1 (a deoxynivalenol-induced transcription factor) represses Fusarium graminearum resistance; DON-induced TaNFXL1 expression was greater in a susceptible genotype than in the resistant genotype Wuhan 1",
      "The full text refers to six TaNFXL1 homeologs and calls TraesCS7B01G434700 a TaNFXL1 homeolog; its annotation table lists the group 7 genes TraesCS7A01G518800, TraesCS7B01G434700 and TraesCS7D01G508800 (IWGSC v1.0 annotation) under NFXL1, which are the three records given here. The other homeologs are not recorded.",style="dash")
mk("TaTIR1",FHB,"1A",D['TIR1'],"B","RNAi-mediated knockdown of the auxin receptor gene TaTIR1 increased Fusarium head blight resistance, and exogenous auxin increased FHB susceptibility; the authors support TaTIR1 knockdown for controlling FHB",
   "The full text names the primer target gene as TraesCS1A01G091300 (IWGSC v1.0 annotation, chromosome 1A), which is not in the gene table used for placement, so the record is chromosome-only. A Correction to this paper was published (doi 10.1111/jipb.13870).")
# ============================================================ VIRUSES
WY="Wheat yellow mosaic virus"; BY="Barley yellow dwarf virus"
for ch,gid in (("3A","TraesCS3A02G521500"),("3B","TraesCS3B02G591300"),("3D","TraesCS3D02G527800")):
    mk(f"TaeIF4E ({ch} copy)",WY,ch,D['EIF4E'],"A","CRISPR/Cas9-guided knockout of the three TaeIF4E homoeoalleles (edited triple mutant aabbdd in cv. Fielder) improved resistance to Wheat yellow mosaic virus in hexaploid wheat without yield penalty",
       "The full text gives the homoeoalleles as TaeIF4E-A (TraesCS3A02G521500), TaeIF4E-B (TraesCS3B02G591300) and TaeIF4E-D (TraesCS3D02G527800); edits at the target site were found in subgenomes 3A, 3B and 3D (three, three and two edited plants).",gid)
three("TaPDIL5-1",[("4A","TraesCS4A02G107900"),("4B","TraesCS4B02G196700"),("4D","TraesCS4D02G197000")],WY,D['PDIL5'],"A","Simultaneous CRISPR/Cas9 editing of the three homoeoalleles of the host factor gene TaPDIL5-1 gave four homozygous triple mutants (aabbdd-1 to -4, cv. Fielder) that stayed green after mechanical inoculation with Wheat yellow mosaic virus, with barely detectable viral RNA and no infection-induced oxidative burst, whereas wild-type plants turned yellow; the triple mutants were also resistant to Chinese wheat mosaic virus",
      "The full text gives the three homoeologs as TaPDIL5-1-4A (TraesCS4A02G107900), TaPDIL5-1-4B (TraesCS4B02G196700) and TaPDIL5-1-4D (TraesCS4D02G197000).",style="dash")
mk("TaSDN1 (D homoeolog)",BY,"2D",D['SDN1'],"A","CRISPR/Cas9 mutation of the TaSDN1-D homoeolog of common wheat (single nucleotide deleted, premature stop codon) gave the TaSDN1-dd mutant with the highest Barley yellow dwarf virus resistance (largest plant height and root length, lowest viral coat protein transcript and protein) and the heterozygous TaSDN1-Dd was more resistant than the wild-type line; SDN1 (small RNA-degrading nuclease 1) degrades viral siRNAs",
   "The paper also reports barley HvSDN1 (VIGS in barley). The Methods list the three wheat homoeologs as TaSDN1-A (TraesCS2A02G510900), TaSDN1-B (TraesCS2B02G538900) and TaSDN1-D (TraesCS2D02G512200); the sgRNA targeted all three, but only a D mutant (TaSDN1-Dd, then TaSDN1-dd) was recovered among 273 T0 plants, so only the D copy has a mutant phenotype and this record is the D copy. The chromosome (2D) is the one in the gene ID the paper ties to TaSDN1-D. TaSDN1-dd also gave substantially higher grain yield per plant than TaSDN1-DD and TaSDN1-Dd under BYDV.","TraesCS2D02G512200")
mk("TaIMP-\u03b11 and TaIMP-\u03b12",BY,None,D['IMP'],"A","Among eight common wheat CRISPR mutants with two to four TaIMP-\u03b11 and TaIMP-\u03b12 genes mutated, the triple mutant \u03b11aaBBDD/\u03b12AAbbdd and the tetra-mutant \u03b11aabbdd/\u03b12AAbbDD displayed strong Barley yellow dwarf virus resistance without negative effects on plant growth under field conditions; the importin-\u03b1 proteins carry the viral 17K protein into the nucleus",
   "The abstract does not state the chromosomes.")
# ============================================================ OTHER PATHOGENS AND PESTS
for ch in ("4D","4B"):
    mk(f"TaPP2Ac-{ch}",  "Sharp eyespot",ch,D['PP2AC'],"B",f"Virus-induced gene silencing (transcriptional knockdown) of TaPP2Ac-{ch} (catalytic subunit of protein phosphatase 2A) significantly increased wheat resistance to Rhizoctonia cerealis (sharp eyespot), with higher PR2 and ROS-scavenging gene expression; TaPP2Ac-4D and TaPP2Ac-4B, but not TaPP2Ac-4A, were induced by infection",
       "The paper places TaPP2Ac-4D on the long arm of chromosome 4D with homologs on 4A and 4B.")
mk("TaVQ22","Sharp eyespot","7D",D['VQ22'],"B","TaVQ22 silencing reduced ROS accumulation and enhanced the resistance of wheat to Rhizoctonia cerealis (called wheat sheath blight in the paper); TaVQ22 interacts with TaWRKY19-2B and inhibits its transcriptional activation",
   "The full text gives TaVQ22 as TraesCS7D02G329300 (chromosome 7D).","TraesCS7D02G329300")
_mds_ev=("Mayetiola destructor susceptibility-1 (Mds-1) on wheat chromosome 3AS encodes a small heat-shock protein and is a major susceptibility gene for infestation by the Hessian fly; silencing of Mds-1 by RNA interference confers immunity to all Hessian fly biotypes, and ectopic expression suppresses resistance mediated by the gene H13")
mk("Mds-1 (3A copy)","Hessian fly","3A",D['MDS1'],"B",_mds_ev,
   "The paper maps Mds-1 to the distal region of 3AS with Chinese Spring nullisomic-tetrasomic, ditelosomic and deletion lines (cDNA and gene from the susceptible cultivar Newton, GenBank JN162442); it gives no gene model.")
_mds_ev2=("Chinese Spring ditelosomic lines missing Mds-1 or either one of its two homoeologs were still susceptible to Hessian fly, so each of the homoeologous genes is able to confer wheat susceptibility; transcripts of all three homoeologs were induced by Hessian fly infestation and by heat stress, and the Mds-1 RNAi strategy also reduced levels of the related transcripts")
for ch,nm,arm in (("3B","HB","distal region of 3BS (CSS contig 3BS_10441917)"),("3D","HD","distal 41% of 3DS (CSS contig 3DS_2601138)")):
    mk(f"Mds-1 ({ch} copy)","Hessian fly",ch,D['MDS1'],"B",_mds_ev2,
       f"The paper calls the {ch[1]}-genome homoeolog of Mds-1 {nm} and maps it to the {arm}; it gives no gene model. The evidence for this copy is the ditelosomic and expression result above, together with the RNAi strategy that also lowered the related transcripts (Supplementary Figs S5 to S8), not a separate silencing of {nm}.")
# ---------------------------------------------------------------------------------------------------- stable ids
# a record keeps the id it had in the earlier version of seed_mg05.json; the first copy of a record that is now split per homoeolog takes the id of the single record
ALIAS={("TaEDR1-1A","EDR1"):"TaEDR1",("TaPsIPK1-6A","PSIPK1"):"TaPsIPK1",("TaWRKY19-2A","WRKY19"):"TaWRKY19",("TaWRKY27-3A","WRKY27"):"TaWRKY27",("TaSTP3-2A","STP3"):"TaSTP3",("TaSTP6-2A","STP6"):"TaSTP6",
       ("TaRsfS-5A","RSFS"):"TaRsfS",("TaCSN5-2A","CSN5_SR"):"TaCSN5",("TaNFXL1-7A","NFXL1"):"TaNFXL1",("TaPDIL5-1-4A","PDIL5"):"TaPDIL5-1",
       ("TaNAC35-7A","NAC35"):"TaNAC35",("TaLr34 (7D copy)","LR34"):"TaLr34 (susceptibility allele homologs)",("Mds-1 (3A copy)","MDS1"):"Mds-1",("TaCSN5-2A","CSN5_LR"):"TaCSN5 (2A homeologue)",("TaCSN5-2B","CSN5_LR"):"TaCSN5 (2B homeologue)",("TaCSN5-2D","CSN5_LR"):"TaCSN5 (2D homeologue)"}
_keyname={KEY[D[k]]:k for k in D}
# ---------------------------------------------------------------------------------------------------- sixth stage (31 Dec 2026)
# Gene models found by comparing the GenBank sequences cited by the papers with the IWGSC v1.1 high-confidence coding sequences
# (map_sequences_to_genes.py, genbank_sequences_31dec2026.fasta, seqmap_hits.json, seqmap_per_chr.json). Nothing here is printed in the papers.
CUR_SEQ=("curated susceptibility gene (26 Dec 2026): {chrpart}; gene model {g} (IWGSC RefSeq v1.1 annotation) not named in the source paper but found on 31 Dec 2026 "
         "by comparing the paper's GenBank sequence with the IWGSC v1.1 coding sequences (see note); placed at the position of that gene model "
         "(RefSeq v1.0 from the v1.1 gene cache, RefSeq v2.1 converted from RefSeq v1.0, cultivar assemblies by anchor liftover)")
_CMP=("On 31 Dec 2026 {src} was compared with the coding sequences of the IWGSC v1.1 high-confidence genes (map_sequences_to_genes.py in the curation folder): "
      "{g} is the best match on {c} ({idn} of the gene sequence matched){extra}. The paper does not name this gene model.")
def _t(src,g,c,idn,extra=""): return _CMP.format(src=src,g=g,c=c,idn=idn,extra=extra)
SEQMAP={
 ("TaHDT701 (1A copy)","HDT701"):("TraesCS1A02G445700",_t("the paper's GenBank sequence MN295033 (TaHDT701-A)","TraesCS1A02G445700","chromosome 1A","99.7%",", no other 1A gene is similar")),
 ("TaHDT701 (1D copy)","HDT701"):("TraesCS1D02G454400",_t("the paper's GenBank sequence MN295035 (TaHDT701-D)","TraesCS1D02G454400","chromosome 1D","98.7%",", no other 1D gene is similar")),
 ("TaHDT701 (1B copy)","HDT701"):(None,"On 31 Dec 2026 the paper's GenBank sequence MN295034 (TaHDT701-B) was compared with the coding sequences of the IWGSC v1.1 high-confidence genes: no 1B gene matches it (the best matches are on 1D, 93.9%, and 1A, 89.7%), so the 1B copy is probably not in the high-confidence gene set and stays chromosome-only."),
 ("TaPP2Ac-4D","PP2AC"):("TraesCS4D02G282100",_t("the paper's GenBank cDNA MG461318 (TaPP2Ac-4D)","TraesCS4D02G282100","chromosome 4D","100%",", no other 4D gene is similar")),
 ("TaPP2Ac-4B","PP2AC"):("TraesCS4B02G283300",_t("the paper's 4D cDNA MG461318 (no 4B sequence was deposited)","TraesCS4B02G283300","chromosome 4B","98.2%",", the only 4B gene with a similar sequence; the sequence of the 4B copy itself was not available, so the assignment rests on the paper's naming of a 4B copy and the high similarity")),
 ("TaCAMTA4","CAMTA4_A"):("TraesCS3A02G433300",_t("the paper's GenBank sequence KC686696","TraesCS3A02G433300","chromosome 3A","98.6%","; the 3D and 3B homoeologs match 87.1% and 86.1%, so the sequence is the A-genome copy; the chromosome is assigned from this comparison, because the paper gives none")),
 ("Mds-1 (3A copy)","MDS1"):("TraesCS3A02G033900",_t("the paper's GenBank sequence JN162442 (cultivar Newton)","TraesCS3A02G033900","chromosome 3A","99.8%","; the 3A region also carries similar small heat shock protein genes, the next best being TraesCS3A02G034500 at 95.8%. The position agrees with the paper's map position on the distal 3AS")),
 ("TaClpS1 (2B copy)","CLPS1"):("TraesCS2B02G031800",_t("the paper's GenBank sequence MW233893 (the 2A copy)","TraesCS2B02G031800","chromosome 2B","95.9%",", no other 2B gene is similar")),
 ("TaClpS1 (2D copy)","CLPS1"):("TraesCS2D02G023900",_t("the paper's GenBank sequence MW233893 (the 2A copy)","TraesCS2D02G023900","chromosome 2D","94.1%",", no other 2D gene is similar. The same gene is listed as TaClpS1 in Supplementary Data 3 of Yang et al. (2026, Nature Plants, 10.1038/s41477-026-02324-6), a later paper that cites this one for TaClpS1")),
 ("TaMCA1 (1A copy)","MCA1"):("TraesCS1A02G215600",_t("the paper's GenBank sequence KU958719 (cultivar Suwon 11)","TraesCS1A02G215600","chromosome 1A","99.9% of the sequence",", no other 1A gene is similar")),
 ("TaMCA1 (1B copy)","MCA1"):("TraesCS1B02G229100",_t("the paper's GenBank sequence KU958719 (the 1A copy)","TraesCS1B02G229100","chromosome 1B","96.9% of the sequence",", no other 1B gene is similar")),
 ("TaMCA1 (1D copy)","MCA1"):("TraesCS1D02G218100",_t("the paper's GenBank sequence KU958719 (the 1A copy)","TraesCS1D02G218100","chromosome 1D","95.2% of the sequence",", no other 1D gene is similar")),
 ("TaMDAR6","MDAR6"):("TraesCS7D02G299500",_t("the paper's GenBank sequence KP201873 (cultivar Suwon 11)","TraesCS7D02G299500","chromosome 7D","98.3%",", the only 7D gene with a similar sequence. The 7A and 7B homoeologs match as well (99.3% and 98.5%), so the sequence alone does not tell the copies apart; the assignment to 7D rests on the paper, which places the silenced gene on 7DL")),
 ("TaNAC35-7A","NAC35"):("TraesCS7A02G318500",_t("the Aegilops tauschii NAC35-like sequence XM_020301342.1, which the paper reports as 96.16% identical to its TaNAC35 (the paper's own sequence was not deposited)","TraesCS7A02G318500","chromosome 7A","94.9%",", the only 7A NAC gene with a similar sequence; the coding sequence is 1,167 bp against the paper's 1,164-bp open reading frame")),
 ("TaNAC35-7B","NAC35"):("TraesCS7B02G219400",_t("the Aegilops tauschii NAC35-like sequence XM_020301342.1, which the paper reports as 96.16% identical to its TaNAC35 (the paper's own sequence was not deposited)","TraesCS7B02G219400","chromosome 7B","95.0%",", the only 7B NAC gene with a similar sequence; the coding sequence is 1,170 bp against the paper's 1,164-bp open reading frame")),
 ("TaNAC35-7D","NAC35"):("TraesCS7D02G315100",_t("the Aegilops tauschii NAC35-like sequence XM_020301342.1, which the paper reports as 96.16% identical to its TaNAC35 (the paper's own sequence was not deposited)","TraesCS7D02G315100","chromosome 7D","99.9%",", the only 7D NAC gene with a similar sequence; the coding sequence is 1,173 bp against the paper's 1,164-bp open reading frame")),
}
def _apply_seq(r,gid,text):
    global PLACED
    had_chr=r['chr']
    if gid:
        c,p=REF[gid]
        if had_chr and had_chr!=c: print('WARNING chromosome mismatch',r['name'],had_chr,gid,c); return
        r['chr']=c; res=R.L.lift(c,p,p,R.anc,R.v21); p=round(p,6)
        r.update({"marker":gid,"ref":"RefSeq v1.0","peak":p,"curation":CUR_SEQ.format(g=gid,chrpart=("chromosome from the source paper" if had_chr else "chromosome assigned from the same sequence comparison, because the paper gives none"))})
        r["asm"]={"RefSeq v1.0":{"chr":c,"flag":"as_reported","peak":p}}
        if 'start' in res: r["asm"]["RefSeq v2.1"]={"chr":c,"flag":"converted from RefSeq v1.0","peak":res['start']}
        R.fix(r); PLACED+=1
    n=r['note']
    if gid:
        if ' Chromosome-only record.' in n: n=n.replace(' Chromosome-only record.',' '+text+f' Placed at gene model {gid}.',1)
        else: n=n.replace(' Added as a Susceptibility gene',' '+text+f' Placed at gene model {gid}. Added as a Susceptibility gene',1)
        n=n.replace(', so the record carries no chromosome.','.')
    else:
        assert ' Chromosome-only record.' in n
        n=n.replace(' Chromosome-only record.',' '+text+' Chromosome-only record.',1)
    assert n!=r['note'],r['name']
    r['note']=n.replace('..','.')
_seq_done=set()
for r in RECS:
    k=(r['name'],_keyname[r['source'][3:]])
    if k in SEQMAP:
        _apply_seq(r,*SEQMAP[k]); _seq_done.add(k)
assert _seq_done==set(SEQMAP),set(SEQMAP)-_seq_done
print('sixth stage: sequence-based placements',sum(1 for k in SEQMAP if SEQMAP[k][0]),'| placed at gene models now',PLACED)
_next=max([int(o['id'][3:]) for o in OLD]+[131]); _used=set(); _new=0
for r in RECS:
    k0=_keyname[r['source'][3:]]; nm=ALIAS.get((r['name'],k0),r['name'])
    oid=OLDID.get((nm,r['source'],r['disease'])) or OLDID.get((r['name'],r['source'],r['disease']))
    if oid and oid not in _used: r['id']=oid; _used.add(oid)
    else: r['id']=None
for r in RECS:
    if r['id'] is None:
        _next+=1; r['id']=f"SU-{_next:04d}"; _new+=1; _used.add(r['id'])
assert len({r['id'] for r in RECS})==len(RECS)
_lost=[o['id'] for o in OLD if o['id'] not in {r['id'] for r in RECS}]
print('ids kept',len(RECS)-_new,'new ids',_new,'old ids no longer used',_lost)
# ---------------------------------------------------------------------------------------------------- write
for r in RECS: assert '\u2014' not in r['note'] and '\u2014' not in r['evidence'] and '\u00c3' not in r['note'],r['id']
used=sorted({r['source'] for r in RECS}); DOIOF={v:k for k,v in KEY.items()}; sources={}
for s in used:
    d=DOIOF[s[3:]]; c,sh=cite(d); sources[s]={"citation":f"{c} https://doi.org/{d}","url":f"https://doi.org/{d}","short":sh}
json.dump({"reports":RECS,"sources":sources},open(W+'seed_mg05.json','w'),ensure_ascii=False,separators=(',',':'))
def keepfmt(fn,d):
    raw=open(fn).read(); compact=raw.count('\n')<5 and ', ' not in raw[:2000]
    json.dump(d,open(fn,'w'),ensure_ascii=False,**({'separators':(',',':')} if compact else {}))
ab=json.load(open(W+'seed_ab01.json')); pa={r['id'] for r in ab['reports']}; cnt=collections.Counter(r['source'] for r in RECS); trs=collections.defaultdict(list)
for r in RECS: trs[r['source']].append(r['disease'])
newpa=0
for s in used:
    if 'PA_'+s in pa:  # existing entry: keep it, only refresh the record count in its note when the copy split changed it
        e=next(x for x in ab['reports'] if x['id']=='PA_'+s)
        if re.fullmatch(r'\d+ susceptibility (?:related )?gene records? \(26 Dec 2026\)',e.get('notes','')):
            e['notes']=f"{cnt[s]} susceptibility gene record{'s' if cnt[s]>1 else ''} (26 Dec 2026)"
        continue
    d=DOIOF[s[3:]]; c,sh=cite(d); tr=collections.Counter(trs[s]).most_common(1)[0][0]
    ab['reports'].append({"id":"PA_"+s,"disease":tr,"type":"Gene","authors":sh,"title":META[d]['title'],"journal":"","link":f"https://doi.org/{d}","check":"S","in_atlas":True,"status":"Added to atlas","assignee":"","where":"",
        "notes":f"{cnt[s]} susceptibility gene record{'s' if cnt[s]>1 else ''} (26 Dec 2026)"}); newpa+=1
keepfmt(W+'seed_ab01.json',ab)
h=open(W+'index.html',encoding='utf-8').read()
if '"seed_mg05.json"' not in h:
    assert h.count('"seed_mg04.json"')==1; h=h.replace('"seed_mg04.json"','"seed_mg04.json","seed_mg05.json"')
OLDB='return s.replace(/[-\\s]?(?:[ABD]1|4[ABD])$/,"");'; NEWB='return s.replace(/[-\\s]?(?:[ABD]1|[1-7][ABD])$/,"");'
if OLDB in h: h=h.replace(OLDB,NEWB)
OLDS=r'if(/CRISPR|TALEN|TILLING|targeted deletion|knock-?out/i.test(t))'
NEWS=r'if(/CRISPR|TALEN|TILLING|targeted deletion|knock(?:ing|ed)?[- ]?out|editing of|mutant lines|mutations? in (?:all|the homeologues)|deletion spanning/i.test(t))'
OLDK=r'if(/knock-?down|silenc|RNAi|VIGS/i.test(t))'
NEWK=r'if(/knock(?:ing|ed)?[- ]?down|silenc|RNAi|VIGS|gene interference|down-?regulation of all/i.test(t))'
for a,b in ((OLDS,NEWS),(OLDK,NEWK)):
    if a in h: h=h.replace(a,b)
# second stage (same day): a gene name that itself ends in D1/A1 (TaLSD1, TaMCA1) must not lose its last letters, so the copy suffix needs a hyphen or space;
# empty chromosomes are left out of the chromosome list; the detail table shows up to 700 characters of evidence
for a_,b_ in ((r'return s.replace(/[-\s]?(?:[ABD]1|[1-7][ABD])$/,"");',r'return s.replace(/[-\s](?:[ABD]1|[1-7][ABD])$/,"");'),
              ('chr:[...new Set(o.L.map(r=>r.chr))].sort()','chr:[...new Set(o.L.map(r=>r.chr))].filter(Boolean).sort()'),
              ('esc((q.evidence||q.note||"").slice(0,300))','esc((q.evidence||q.note||"").slice(0,700))'),
              ('Records without a RefSeq coordinate are placed on their chromosome only.</p>`;','Records without a RefSeq coordinate are placed on their chromosome only, or carry no chromosome where the source paper gives none.</p>`;')):
    if a_ in h: h=h.replace(a_,b_)
a=h.index('const DIS=['); b=h.index('];',a); names=set(re.findall(r'\["([^"]+)","#',h[a:b]))
assert {r['disease'] for r in RECS}<=names,{r['disease'] for r in RECS}-names
open(W+'index.html','w',encoding='utf-8').write(h)
print('new records',len(RECS),'placed at gene models',PLACED,'new PA entries',newpa,dict(collections.Counter(r['disease'] for r in RECS)))
print('grades',dict(collections.Counter(r['grade'] for r in RECS)),'chr set',sum(bool(r['chr']) for r in RECS),'sources',len(used))
