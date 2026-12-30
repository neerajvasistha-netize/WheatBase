# Round 5 of the trait specification (30 Dec 2026)

Aim: give each locus that is still in an umbrella class ("Other agronomic traits", "Yield components (trait not stated)", "Grain number (unit not stated)", "Spike and grain traits (trait not stated)", "Grain quality") the single trait its source paper states, using the papers downloaded on 30 Dec 2026. The rules are the owner's: use the trait name the paper gives, not a general label; put every new class in its proper section; each class names one trait only.

## Scope

138 papers that were newly downloaded and match 1,041 records still in an umbrella class (`r5_scope_new.json`, `survey_r5.txt`, `triage_r5.txt`). The PDFs were converted to text with pdftotext (the two copies of a text that some PDFs contain were merged, `merge_texts_r5.py`).

## Method

1. For each paper the locus table was found in the text and its trait headings or trait columns were read (`blocks_r5.py`, settings of each paper in `r5_curated.py`). A trait counts only when the paper prints it for that row or block, and the definition of any abbreviation is quoted from the paper and checked to occur in the paper text (`quote_check_r5.csv`: 15 definitions, all found).
2. A record is matched to a table row by its locus name (or by the pair of flanking markers, or, where the paper names a locus only by chromosome or trait code, by chromosome plus the printed PVE value, accepted only when exactly one trait results). Rows that give another chromosome than the atlas record, or whose own code disagrees with the block heading, are not applied (`blocks_chr_conflict_r5.csv`, `blocks_label_disagree_r5.csv`). Loci the reader could not match are listed in `blocks_unmatched_r5.csv`.
3. The decisions (`blocks_decisions_r5.csv`, audit in `blocks_audit_r5.csv`) were applied to the seed files by `apply_r5.py`: the record keeps its id and gets the first trait; a locus the paper reports for several traits gets one record per trait (`<id>-t2`, `-t3`, ...); a trait that already exists in the atlas for the same locus, class, PVE and p-value is not created again (`duplicates_not_created_r5.csv`, `possible_duplicates_kept_r5.csv`). Each changed record carries "trait specified from the source paper (30 Dec 2026)" in its curation field and its note names the trait as printed.
4. The fast bundles were rebuilt from the seed files (`curation/fastload_dec2026/`).

## Result

* 363 records given a specific trait, from 15 papers.
* 10 records corrected: Li et al. 2022 (Chinese white noodles) had been read in earlier rounds as grain hardness (3 records) and pasta cooked firmness (7 records), but the paper measures the texture of cooked Chinese white noodles, not kernel hardness or pasta (`CORRECT_WHY` in `r5_curated.py`).
* 30 new records (`-tN`) for loci reported for more than one trait, 160,214 to 160,244 records in all.
* 34 new trait classes, each one trait (`trait_to_class_map_r5.csv`; 48 other traits went to classes that already existed). Agronomic (19): Basal internode 1 length, Basal internode 3 length, Basal internode 3 diameter, First internode diameter (peduncle), Second, Third, Fourth and Fifth internode diameter, Flag leaf greenness, Flag leaf weight, Post-anthesis dry matter accumulation per culm, Lamina dry weight per shoot, Stem dry weight per shoot, Lamina partitioning index, Spike partitioning index, Green area per shoot, Stem internode 3 length, Tiller number per plant, Individual plant production. Quality (11): Chinese white noodle adhesiveness, chewiness, cohesiveness, gumminess, hardness, resilience, sensory firmness and springiness, Dried noodle breaking strength, Cooked noodle tensile peak force, Cooked noodle tensile travel. Spike (3): Fertile floret efficiency, Fruiting efficiency at maturity, Spikelet density. Physiology (1): Flag leaf chlorophyll content.
* The papers read: Li 2022 (DX_WB_B30_1473), Godoy 2018 (DX_WB_B26_1266), kernel water-stress GWAS (DX_WB_B32_1531), Yu 2022 internode diameter (DX_WB_B38_1859), Euphytica 222:100 dry-matter partitioning (DX_WB_B35_1715), Euphytica 216:151 starch and amylose-lipid gelatinization (EX_10_1007_S10681_020_02688_6), Crop Sci 58 drought GWAS (DX_WB_B23_1093), Chinese stem-trait GWAS (DX_WB_B27_1294), Hanxuan 10 x Lumai 14 (EX_10_1111_J_1744_7909_2006_00252_X), TAG 131 (DX_WB_B36_1735), flag leaf chlorophyll QTL (EX_10_3724_SP_J_1006_2023_21018), ChuanMai 42 yield QTL (DX_WB_B18_0870), fertile floret efficiency TAG (DX_WB_B34_1645), spike length and spikelet density, Mol Breed 46:92 (EX_10_1007_S11032_026_01713_1), spike compactness TAG 134 (DX_WB_B30_1468).

## Left unchanged (678 records in 132 papers, `left_unchanged_r5.csv`, with the reason for each)

* 473 records in papers that were not read for this round; they are mostly 2 to 13 loci per paper and need a paper-by-paper reading (`triage_r5.txt`).
* Kalous et al. 2011 (67 records): the records come from the table of loci screened, which gives no trait.
* Zhang et al. 2010 (54 records): meta-QTL records that combine several traits.
* DX_WB_B35_1698 (22 records, a review table of disease QTL with wrapped names), EX_10_1111_NPH_14624 (14 records, garbled names), DX_WB_B18_0862 (13 records, candidate-gene table without a trait column).
* 23 loci the reader could not match to a row (wrapped marker names, a rotated table), 10 records whose table row names another chromosome, and 2 whose row code contradicts the table heading.
* No value was guessed: a record stays in its umbrella class unless the paper prints its trait.

## Checks

* Page loaded from the seed files with the bundles disabled: 160,244 records, no page errors. After the rebuild the page loaded from the bundles and dumped again: same 160,244 ids; the only field differences are `trait_kind` ("named" is not stored in the bundles, only "code" is), and None against an empty string in `pve` and `marker`, which the page treats alike.
* The five new classes checked in the page's class list (Spikelet density, Fertile floret efficiency, Flag leaf chlorophyll content, Chinese white noodle hardness, Tiller number per plant) are present with records.
* Meta-QTL (home page defaults): 968 clusters from 12,918 loci, Meta-GWAS 1,628 regions; both unchanged from the 30 Dec 2026 major genes build.

## Tools and versions

Python 3.13.18 (container), Playwright for Python 1.63.0 with Chromium 158.0.8127.88, git 2.43.0, poppler pdftotext 24.02.0, openpyxl 3.1.5 and Python 3.10.12 on the owner's Mac for the paper downloads, fflate 0.8.4 bundled with esbuild 0.28.2 (page decompression).
