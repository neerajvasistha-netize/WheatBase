# Supplementary-file extraction (owner, Dec 2026)

Source: WheatBase_Supplementary_Atlas.xlsx (owner's ChatGPT extraction from supplementary files only; 329,868 rows, 195 studies).
Cleaned in code (copy: WheatBase_Supplementary_Atlas_CLEANED.xlsx in the owner's Downloads/WheatBase_Extracted_Data):
- removed 244,136 rows with no real trait (NS, table names, PCA axes), 42,610 with missing/shifted chromosome, 6,686 gene-ID lists
- held 20,789 rows of 3 bulk studies for checking (10.1007/s00122-019-03522-x, 10.1093/plphys/kiaf154, 10.1007/s00122-025-04980-2)
- kept 15,647: 1,394 placeable (new study, Mb + RefSeq v1.0/v2.1 + chromosome), 7,835 without usable position (for in silico PCR), 6,418 from studies already in the atlas (skipped by rule)
Imported: web/seed_sx01.json, 1,393 records (SX-00001...), 8 studies (one row dropped: chromosome in locus name contradicts chr). bp values given in Mb columns were converted to Mb.
Positions: v1.0 records lifted to v2.1 (gene anchors), v2.1 records converted to v1.0, all 13 cultivars by relift.py.
Traits: categories mapped to DIS traits; element symbols (Ni, Mn, Cu, ...) to Grain quality, Cd to Cadmium accumulation, FTbegin/FTend to Phenology; other unexplained abbreviations kept under Other agronomic traits.
Citations: DOIs resolve at doi.org; Crossref metadata confirmed for Semagn 2022 and Zapata 2026 (Crossref busy for the rest; titles from the extraction's Folder_Summaries).

## Unplaced loci added (10 Dec 2026, owner: "add all loci, in silico PCR later")
web/seed_sx02.json + seed_sx03.json: 7,832 records (SX-20001...), 48 new studies, grade D, no physical position (start/end/peak null);
the reported position, assembly (if any), cM and markers are kept in the note for in silico placement. 3 rows dropped (chromosome in name contradicts chr).
Trait labels: "Disease: Rust" / "Fungal/viral" rows in the extraction were mostly root or quality abbreviations (SRL, SRT, SDW, SPROT...) and were put under
Other agronomic traits; PM -> Powdery mildew; heat susceptibility index -> Heat stress. Only 30 of these rows carry a marker name, so most need markers from the papers before in silico PCR.
Citations from the extraction's Folder_Summaries (20 studies without a parsed first author are listed by DOI); not yet checked against Crossref. Script: b2.py.

## Bulk studies added (10 Dec 2026, owner's request)
web/seed_sx04-07.json: 12,424 unplaced records (SX-40001...), grade D, from 10.1007/s00122-025-04980-2 (carbon isotope discrimination GWAS; 6,776) and 10.1093/plphys/kiaf154 (5,648).
Not added: 8,365 rows whose trait column held only a chromosome label ("Chr 2B") or a number ("1"): all 6,056 rows of Würschum et al. 2020 (10.1007/s00122-019-03522-x) and 2,309 of kiaf154. These look like whole SNP tables, not loci.
Scripts: b3.py, b4.py.

## REPLACED by the threshold-filtered extraction (10 Dec 2026, evening)
The owner re-ran the extraction with significance thresholds (WheatBase_Supplementary_Atlas.xlsx, 195,915 rows, 175 studies).
All earlier SX records (seed_sx01-07, 21,649 records) were removed and rebuilt from this file (clean.py, build.py):
removed 112,091 rows with no real trait (trait "not named", "GWAS p-value", sheet/chromosome labels, numbers), 41,546 with missing/shifted chromosome,
23,230 from studies already in the atlas, 6,623 gene-ID lists, 18 eQTL rows; 3 rows dropped for chromosome conflict.
Now: web/seed_sx01-03.json, 12,404 records from 49 studies: 1,481 placed (RefSeq v1.0/v2.1 Mb, all assemblies by relift.py), 10,923 unplaced (grade D, for in silico PCR).
Würschum et al. 2020 now contributes its significant loci only (65 rows). 17 studies are listed by DOI (no first author in the extraction). Citations not yet checked against Crossref.

## Citations and kiaf154 threshold (10 Dec 2026, WheatBase_StillToNote.xlsx from the owner)
- Citations of all 49 studies taken from each paper's first page (owner's ChatGPT check): sources, record notes and PA_SX entries updated; no study is listed by DOI any more. All 49 DOIs resolve at doi.org; Crossref titles matched for the 3 it returned (Crossref busy for the rest).
- 10.1093/plphys/kiaf154: paper's threshold -log10(P) >= 3 (29,101 SNPs, 46 traits); all 5,084 records have P <= 0.001, so all pass; the threshold is added to each record's note.
- Trait_reextraction sheet was empty (Task C not yet done).

## Roth et al. 2024 (10.1093/jxb/erad481), from the owner-supplied Dataset S1 (10 Dec 2026)
web/seed_sx04.json: 214 MTA records from the 191 rows typed "associated SNP" in sheet Table_Gene_List_MTA_dist (the 22,013 gene rows and 2,922 background SNP rows are not loci).
Trait per SNP from column D2 (intersection of traits); one record per trait. PH[max] -> Plant height; t[PH[start]], t[PH[stop]] -> Phenology; T[min], lrc, r[max] and multivariate (MV) -> Other agronomic traits (temperature response of stem elongation).
Positions in bp, taken as RefSeq v1.0 (the file's genes carry v1.0 IDs on the same coordinates); lifted to v2.1 and the 13 cultivars. Script: roth.py.

## Unplaced loci placed by marker name (10 Dec 2026)
place_by_marker.py: SNP positions from Roth et al. 2024 Dataset S1 (3,113 SNPs, RefSeq v1.0) added to data/markerpos_all.json.gz; then every unplaced atlas record
(no start/peak) whose locus name or marker matches a marker in the table ON THE SAME CHROMOSOME was given that position (grade C, note "Placed in silico (Dec 2026)").
Placed 7,254 of 21,630 unplaced records (7,184 from this extraction, 70 older). lift_placed.py lifted them to v2.1; relift.py added the 13 cultivars.
SX records re-split into seed_sx01-03, 05-06 (<4 MB each); seed_sx04 = Roth et al. 2024.

## Kumar et al. 2016 (10.3835/plantgenome2015.09.0081), from the owner-supplied supplementary file (10 Dec 2026)
web/seed_sx07.json: 61 QTL (Suppl. Table 2: 185 environment-wise detections; one record per QTL and trait, best-LOD environment, all environments listed).
Physical interval: markers of the paper's own genetic map (Suppl. Table 1) inside each LOD-2 interval, looked up in data/markerpos_all.json.gz on the same chromosome (RefSeq v1.0; outliers >50 Mb from the median dropped); 54 placed (grade C), 7 unplaced (grade D). Script: kumar.py.

## Li et al. 2022 Mol Plant (10.1016/j.molp.2022.01.004), owner-supplied mmc8/12/14/18/19 (10 Dec 2026)
web/seed_sx08.json: 1,600 significant SNPs (Supplemental Table 15, mmc12) for 11 traits. Full names given for PH, HD, MD, TGW, GL, GW, SL, SPS; ET, SN and GT kept as abbreviations (Other agronomic traits) until defined from the article.
Table S15 gives bp positions without naming the assembly: taken as RefSeq v1.0 (flagged in notes, grade B). Not imported: mmc8 (literature QTL overlapping sweeps), mmc14 (QTL-sweep overlaps),
mmc18 (genotypes of known plant-height loci), mmc19 (cloning/expression primers). Script: li2022.py.

## Yang et al. 2022 (10.3389/fpls.2022.899292), owner-supplied Data Sheet 1 (10 Dec 2026)
web/seed_sx09.json: 16 predicted candidate TF genes from Table S11 (genes in previously reported QTL and selective regions; the study maps no loci itself). Other tables (TF catalogue, diversity, haplotypes, dN/dS, network) are not loci. Script: yang2022.py.

## Xu et al. 2022 (10.3389/fpls.2022.939544), owner-supplied Table_1.XLSX (10 Dec 2026)
web/seed_sx10.json: 40 significant SNP regions for radicle length from Table S3 (-log10P > 3.5, four environments); positions in Mb taken as RefSeq v1.0. Other sheets (accessions, qPCR primers, RNA-seq, proteome, KEGG) are not loci. Script: xu2022.py.

## Liu et al. 2019 Mol Breeding (10.1007/s11032-019-1040-1), owner-supplied ESM 7-9 (10 Dec 2026)
web/seed_sx11.json: 138 QTL (198 rows of Suppl. Tables 4-5 grouped by trait, linkage group and flanking markers; best-LOD environment, all listed). 74 placed from flanking markers in the marker table (grade C), 64 unplaced (grade D). Paper was already in the atlas with 4 marker records (seed_dx04); the QTL table is new information. ESM 9 (comparison with earlier studies) not imported. Script: liu2019.py.

## Juliana et al. 2022 (10.3389/fpls.2022.903819), owner-supplied Data Sheets 1-2 (10 Dec 2026)
web/seed_sx12.json: grain Zn/Fe MTAs from Tables S4 (Bonferroni-significant), S5/S7/S9 (significant in several datasets) with effects from S6/S8/S10; one record per marker and trait, best P. Positions in bp taken as RefSeq v1.0 (not named in the tables). Data Sheet 2 (LD matrices) not loci. Script: juliana2022.py.

## Zanke et al. 2015 (10.3389/fpls.2015.00644), owner-supplied Data Sheet 1 zip (10 Dec 2026)
web/seed_sx13.json: 659 TGW MTAs (SSR and 90K SNP; -log10P > 3.0; Supplemental Files 10A/B, 11A/B), one record per marker with best environment; 404 placed via the marker table (grade C), 255 unplaced. Replaces the 6 earlier records of this study in seed_sx06.
Not imported: Kiseleva et al. 2025 (ijms262211159) is already in the atlas (26 records, seed_dx02); Marcotuli et al. 2022 (fgene.2022.982418) compiles loci of earlier GWAS studies into a consensus/meta map (meta-QTL studies are excluded).
Script: zanke2015.py.

## Dong et al. 2025 TAG (CID) and Suleman et al. 2025 Mol Breeding (plant height), owner-supplied ESM (10 Dec 2026)
web/seed_sx14.json: Dong 2025 Table S3 GWAS-derived CID QTL regions (Other agronomic traits; Dong 2025 already had 23 marker records in seed_dx04, same-name rows dropped) and 371 Suleman 2025 plant-height SNPs (ESM 2 'Table S5'), positions taken as RefSeq v1.0. Script: dong_suleman.py.

## Liu et al. 2018 (fpls.2018.01584) and Schulthess et al. 2017 (jxb/erx214), owner-supplied (10 Dec 2026)
web/seed_sx15.json: 182 spike-trait SNPs of Liu 2018 (Suppl. Tables 9-13, Mb on RefSeq v1.0) and Schulthess 2017 markers associated with grain yield and a second trait (Tables S4-S9; one record per marker and trait; placed via the marker table, unplaced ones grade D; rows duplicating the 2 earlier records in seed_dx01 dropped). Script: liu_schulthess.py.

## Ma et al. 2023 (fpls.2023.1138696), owner-supplied (10 Dec 2026)
web/seed_sx16.json: 273 QTL x environment rows of Supplementary Table S2 (14 yield-related traits), placed from flanking AX markers via the marker table (unplaced ones grade D). The 2 earlier summary records of this paper in seed_dx01 were replaced. Tables S4-S7 (genes in intervals) and S3 (KASP) not imported as loci. Script: ma2023.py. Also: last 'Cadmium accumulation' trait labels in seed_ab01 changed to 'Cadmium Toxicity'.

## Xu et al. 2022 TAG, Guan et al. 2020 TAG, Peng et al. 2018 FPS (10 Dec 2026)
- seed_sx17.json: Xu 2022 (s00122-021-03971-3), 141 QTL x environment rows from ESM2 Tables S7/S9; all grade D (own markers; primers from Table S3 kept in notes for in silico PCR). Script xu2022tag.py.
- seed_sx18.json: Guan 2020 (s00122-020-03622-z), 5 stable TGW QTL on 4B placed from the paper's own map (Table S2, RefSeq v1.0 positions of markers inside each CI) plus 9 putative candidate genes (Table S8). Script guan2020.py.
- seed_sx19.json: Peng 2018 (fpls.2018.01196), 332 QTNs from Supplementary Table S4 (bp taken as RefSeq v1.0); source columns differ by model, values kept as given in notes. Script peng2018.py.
- seed_sx20.json: Zapata et al. 2026 TAG (s00122-026-05247-0), 206 heterotic/dominance associations (hQTL/dQTL) for GY, HD, PH and leaf rust from ESM1 Tables S4-S7 (RefSeq v2.1). Table S3 MTAs were already in seed_sx06 (SX_004). Script zapata2026.py.
- seed_sx21.json: Jernigan et al. 2018 FPS (fpls.2018.00271), all 105 end-use quality MTAs of Suppl. Table 4, placed via the marker table; the 5 earlier records of this paper (dx02/dx03) replaced. Script jernigan2018.py.
- seed_sx22.json: Liu et al. 2018 Mol Breeding (s11032-017-0759-9), 147 SNPs for PH, GPC, TKW and SSV from ESM1 Tables S2-S5; the table positions are not chromosome coordinates, so SNPs were placed via the marker table; the 13 earlier records replaced. Script liu2018mb.py.
- seed_sx23.json: Liu et al. 2024 FPS (fpls.2024.1356687), 153 quality QTL of Table S2, placed from flanking AX markers. Script liu2024.py.
- seed_sx24.json: Fan et al. 2022 Front Genet (fgene.2022.978880), 82 additive QTL (Tables S6 QTLNetwork, S7 ICIMapping), placed from the paper's own Wheat55K map with physical positions (Table S2); 3 same-name earlier records in dx01 replaced; epistatic tables not imported. Script fan2022.py.
- seed_sx25.json: Wan et al. 2026 Genes (genes17050567), 218 QTL x environment rows for plant height and five internode lengths (Table S2, RefSeq v2.1 intervals as given). Script wan2026.py.
- In silico PCR for Xu et al. 2022 TAG (10 Dec 2026): the study's own primer pairs (ESM2 Table S3, 38 pairs, plus public Xbarc26) were run with curation/marker_insilico_nov2026/epcr.py on the seven D-genome chromosomes of IWGSC RefSeq v1.0 (Ensembl Plants release 60). 35 pairs gave a product on the expected chromosome (0-3 mismatches); public SSRs (Xbarc, Xcfd, Xgwm, Xwmc) were placed from the atlas marker table. 134 of 141 records placed (grade B); 7 records of SSR2433, T2D19, Xcfd19 and Xwmc702 stay grade D. 34 unique products added to data/markerpos_all.json.gz. Hits in xu2022_epcr/, script xu2022_epcr_place.py.
