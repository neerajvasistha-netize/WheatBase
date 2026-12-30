# Lox activity SNPs (Lv 2021) and phenolic acid SNPs (Nigro 2017), 30 Dec 2026

Two tables pasted by the owner on 30 Dec 2026, treated as new loci under the standing rule of `CLAUDE.md`.
Generator: `add_lox_nigro.py` (run from the repository root; `--dry` shows the counts, it refuses to run twice).

## 1. Lv et al. (2021), Supplementary Table S3

Lv G, Tian Q, Zhang F, Chen J, Niaz M, Liu C et al. (2021) Reduced expression of lipoxygenase genes improves flour processing quality in soft wheat. J Exp Bot 72:6247-6259, doi 10.1093/jxb/erab264 (atlas source `DX_WB_B25_1185`). Crossref confirmed the DOI, title, journal, volume, pages and year; no retraction or notice.

* Input: `Lv2021_Table_S3_Lox_activity_SNPs.tsv`, a verbatim transcription of the pasted table (166 SNPs; columns SNP, Chromosome, Position, P.value, MAF, R2(%), three environment columns). Nine environment entries were printed `14ZZ1.` (trailing dot); they are read as `14ZZ1`.
* Output: 166 new MTA records `DX-LV21-001` to `DX-LV21-166` in `web/seed_nw03.json`, class **Lipoxygenase activity**, trait `Lox activity` (the wording of the paper's 14 candidate-gene records already in the atlas). The class already existed, so no new class. Grade B, as the paper's other records.
* Position: the table prints base pairs (Indian digit grouping) and does not name the assembly. 148 of the 166 SNP names are in the atlas marker table (`data/markerpos_all.json.gz`) with a RefSeq v1.0 position within 0.01 Mb of the printed one and none contradicts it, so the positions are taken as RefSeq v1.0 (the record note says so). RefSeq v2.1 and the 13 cultivars by `relift.py` (166 of 166 lifted to v2.1).
* The column headed **R2(%)** prints 0.087 to 0.259, values that look like fractions. It is not entered as PVE (left empty); the printed value is kept in each record's note, together with the MAF, the P value and the environment codes as printed. The environment legend was not read (the publisher page could not be opened from here), so the codes (13/14 with ZZ, AY, ZMD, and replicate 1 or 2) are given as printed. The sites of the atlas's existing `locx` entry for this paper (Zhengzhou, Anyang, Zhumadian, 2012 to 2014) were copied.
* Discrepancy to note: the abstract reports 306 significant SNPs, the pasted table has 166 rows. Only the 166 rows were entered.
* The 15 Lpx family genes found by annotation stay in Grain quality, unchanged.

## 2. Nigro et al. (2017), Table 4

Nigro D, Laddomada B, Mita G, Blanco E, Colasuonno P, Simeone R et al. (2017) Genome-wide association mapping of phenolic acids in tetraploid wheats. J Cereal Sci 75:25-34, doi 10.1016/j.jcs.2017.01.022 (atlas source `DX_WB_B16_0756`). Crossref confirmed the citation.

* Input: `Nigro2017_Table_4_phenolic_acid_SNPs.tsv` (22 SNP-trait rows; MLM + K + PCs; markers with -log10(P) of 3 or more).
* 21 of the 22 rows were already in the atlas (DX-08740 to DX-08759 and DX-08746-t2) with the right trait. They now carry `stat` (-log10(P)), `pve` (R2 %), `arm` and a note sentence with the map position in cM on the consensus map of Maccaferri et al. (2015). Positions and traits were not changed. `nigro2017_record_changes.csv` lists them.
* New record `DX-NIG17-01`: IWB9073, a SNP in the coding sequence of PAL2 (2AL, 131.7 cM), p-coumaric acid content, -log10(P) 2.9 (below the paper's threshold, listed by the paper because it lies in the gene), R2 10.5 %. Chromosome only, grade D (the marker has no physical position in the atlas marker table).
* The 14 Table 2 gene-SNP records stay in Grain quality (the table gives no trait per SNP).

## Registry

`web/seed_nw03.json` is listed in `web/index.html` after `seed_nw02.json`. `PA_DX_WB_B25_1185` (195 records) and `PA_DX_WB_B16_0756` (36 records) were updated in `web/seed_ab01.json`. `lv2021_new_records.csv` lists every new Lv record with its printed and lifted positions.

## Checks after the rebuild

Page loaded from the seed files with the bundles disabled (160,417 records) and from the rebuilt bundles; same ids, same differences by design as in earlier builds. Lipoxygenase activity 180 records (14 + 166). All 22 Nigro Table 4 records carry -log10(P) and R2. Meta-QTL unchanged (968 clusters from 12,918 loci); Meta-GWAS 1,626 regions (1,628 before; the 166 new GWAS SNPs join neighbouring regions). No page errors.

## Tools

Python 3.13.18; openpyxl 3.1.5; Playwright for Python 1.63.0 with Chromium 158.0.8127.88; git 2.43.0; `build_core.py` of `curation/fastload_dec2026/` (fflate 0.8.4, esbuild 0.28.2); Crossref REST API through the sci-core-lit-review helper `verify_dois` (30 Dec 2026).
