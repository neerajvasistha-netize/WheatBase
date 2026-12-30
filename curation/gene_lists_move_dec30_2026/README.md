# Round 8 (30 Dec 2026): 186 gene-list records moved out of Grain quality

Round 7 left three groups in the umbrella class Grain quality whose papers list genes, not trait loci. At the owner's word
("yes") each group is now in a class of its own that names one thing.

| Paper | Table | Records | Class now | Section |
|---|---|---|---|---|
| Colasuonno et al. 2017, BMC Genomics 18:122 (source key DX_WB_B22_1047) | Table 2: SNPs located in the sequences of 19 carotenoid biosynthetic and catabolic genes (66 records), and the two Table 4 rows of SNPs that were not significant (2 records) | 68 | Carotenoid pathway gene | Pigmentation |
| Jin et al. 2016, Frontiers in Plant Science (EX_10_3389_FPLS_2016_01032) | Supplementary Table S5: SNP markers retrieved from starch metabolism genes (13 gene families, 67 markers) | 67 | Starch metabolism gene | Quality |
| Zhou et al. 2021, Frontiers in Plant Science (EX_10_3389_FPLS_2020_611605) | Supplementary Table 10: expression values of high-confidence genes of the GlutoPeak QTL cluster 1DS.1 | 51 | Gene in GlutoPeak QTL cluster 1DS.1 | Quality |

The records keep their ids, positions and record type (`cls`: MTA for the first two groups, TG for the third). No new section or menu group was needed:
Pigmentation and Quality already exist.

## What was checked

`match_tables_r8.py` matches every record to its row of the source table from the extracted paper text (`table_match_r8.csv`):
* Colasuonno: all 68 records match a Table 2 row by SNP name or Illumina 90K id. 13 of them match a Table 4 row (regression of the SNPs on yellow index and yellow pigment content); the significant ones are already recorded under Yellow index (9 + 2) and Yellow pigment content, and each note says so. The two Table 4 rows that are not significant (IWB2660, IWB72540) are the same SNPs as two Table 2 rows. Nine Table 2 SNPs have no atlas record (IWB49080aa, IWB42850, IWB33289, IWB14264, IWB42264a, IWB34631a, IWB12814, IWB14395, IWB34923a); they were not added.
* Jin: all 67 records match a Table S5 row (54 by marker name, 13 named by the gene, the first marker row of each gene). The Chromosome column of Table S5 lists the chromosome arms of the gene; the atlas chromosome of every record is among them. The text places the isoamylase 2 marker Kukri_rep_c101946_496 on 1AL, 2.45 cM from the peak marker of QSB.caas.1AL, and the isoamylase 3 marker wsnp_Ex_rep_c66900_65313836 on 5AL, 9.50 cM from the peak marker of QFV.caas.5AL; both notes say so.
* Zhou: all 51 genes of Supplementary Table 10 match an atlas record (50 in Grain quality and one in a GlutoPeak class). The notes give the five expression values of the table (the unit is not stated), the Supplementary Table 11 annotation of the seven genes highly expressed in grain, and, for TraesCS1D02G009900 and TraesCS1D02G015100, that the paper designated them (two low-molecular-weight glutenin subunit genes) as candidate genes of the cluster.

## Two corrections that go beyond the move

* TraesCS1D02G009900 (EXB075881) had been given the class GlutoPeak peak maximum time (PMT) on 24 Dec 2026 from the table row code PMT. The cluster 1DS.1 carries QTL for six parameters (PMT, AM, A1, A2, A3, A4) and the paper does not tie the gene to one of them, so that assignment is withdrawn and the record is in the gene class like the other 50 (the note and the evidence say so). The PMT class holds one record fewer.
* Wording that the page reads: the page decides how a position was obtained by searching a record's note and curation text for "consensus maps", "consensus genetic map", "interpolated on" and similar. A first version of the Colasuonno note contained "consensus maps", which made the page drop those records from Meta-GWAS (1,631 regions instead of 1,628). The note was reworded and `apply_r8.py` now refuses to write any note that contains those words.

## What changed

* 186 records: class, trait wording, evidence and note (a correction paragraph), curation mark "moved out of Grain quality: gene list, not a trait locus (30 Dec 2026)". The earlier class is kept in `_disease_was`.
* index.html: three classes added to `DIS`. The three paper entries were not changed (the Colasuonno paper has no entry; the Jin and Zhou entries stay in Grain quality because the papers also hold real QTL).
* Fast bundles rebuilt from the seed files (160,250 records, unchanged count): core01 to 09, det03 to 26, manifest.json.
* Page check (headless, Playwright): Grain quality 462 to 277 records on the page (185 moved out; the 186th was in the PMT class), the three new classes 68, 67 and 51, GlutoPeak peak maximum time (PMT) one record fewer, Meta-QTL 968 clusters from 12,918 collapsed loci (22,571 records), Meta-GWAS 1,628 regions, identical to round 7; no page errors; the bundle dump equals the seed dump record for record, apart from the four baseline differences of round 7 (cultivar assemblies loaded on demand, runtime duplicate counts, trait_kind and a rejected-PVE flag not stored in the bundles).

## Not changed

* The record type `cls` stays MTA (Colasuonno, Jin) and TG (Zhou).
* One record stays in Grain quality on purpose: EXB075930 ("1DS" in Zhou 2021) is the "QTL cluster" column label of Supplementary Table S11 read as a locus, not a gene. It is not a candidate-gene record and needs a decision (delete, or turn into a record of the cluster itself).
* The classes are in subject sections (Pigmentation, Quality). They could instead be gathered in a separate "Gene lists" section.

## Files

`match_tables_r8.py` (needs the extracted paper texts), `table_match_r8.csv`, `apply_r8.py` (dry run without `--apply`; `--show` prints the notes), `decisions_r8.csv`.

Tools: Python 3.13.18, Playwright for Python 1.63.0 with Chromium 158.0.8127.88, git 2.43.0, poppler pdftotext 24.02.0.
