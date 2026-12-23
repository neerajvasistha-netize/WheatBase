# Trait-name corrections of 23 Dec 2026 (four papers)

Run: `python3 -I run_all.py` (dry run) or `--apply` (writes `web/seed_*.json` and the new DIS classes in `web/index.html`).
After `--apply`, rebuild the fast bundles (see `curation/fastload_dec2026/README.md`) and verify the page.

| Module | Source id | What was wrong | What was done |
|---|---|---|---|
| `fix_yang.py` | `SX_029` (Yang et al. 2020, Front Plant Sci 11:1091) | Multi-trait records filed under one class; trait strings were pinyin codes (CDB, DF, MJ, CJZ, RZ, CFL, XSL, XCSJ, WDSJ); QTN records stored the region index as the position | Codes decoded (CDB=GPC, DF=TSC, MJ=WGC, CJZ=SV, RZ=GTW, CFL=FY, XSL=DWA, XCSJ=DDT, WDSJ=DST) and one record per trait (227 mixed MTA rows became 591 single-trait records). Coverage check against Table 4: all 40 core regions' trait lists are reproduced. QTN of the 40 core regions placed from Table 4 (Mb); the others have no position in the paper's tables and were un-placed. New classes: Wet gluten content, Dough water absorption, Dough development time. |
| `fix_li2020.py` | `EX_10_3389_FPLS_2020_00175` (Li et al. 2020, Front Plant Sci 11:175) | 210 records labelled "Mineral / heavy metal trait" (placeholder of the extraction) | Trait names of the 300 proper rows set from the paper's abbreviations (SL, GWS, TSNS, KNS, TKW). Table 1 resolves 7 placeholder rows and adds 10 marker-trait pairs missing from the extraction. 203 rows cannot be named without supplementary Table S5 (PH, SNPP, FSNS or TSNS) and are filed under Other agronomic traits with trait "Yield-related trait (specific trait not stated in the extraction)". |
| `fix_litai2024.py` | `EX_10_1016_J_XPLC_2023_100739` (Li, Tai et al. 2024, Plant Commun 5:100739) | Generic trait "Pre-harvest sprouting (PHS)" for everything; root length filed under Grain quality; shoot length under Germination and seedling vigour | Trait from the Table S4 code: germination percentage (untreated, GA3, ABA; 25-57 h), PVSK, root length, shoot length (classes Pre-harvest sprouting, Root length, Shoot length). 13 Table S4 rows missing from the atlas added (2,473 rows in all). |
| `fix_mokrzycka.py` | `EX_10_3390_IJMS232315321` (Mokrzycka et al. 2022, Int J Mol Sci 23:15321) | 357 records were literature markers of the comparison table (Table S7 B) with the placeholder trait | Removed; replaced by the paper's own DArTseq associations of Tables S7 A (PH, 32 markers) and S7 B (KN 11, KW 1, TKW 5). Heading/flowering-time associations and the haplotype clusters (Table S4) need Table S3 of the paper (marker x trait list), which was not supplied. |

New DIS classes: Wet gluten content, Dough water absorption, Dough development time (Quality), Root length (Root), Shoot length (Agronomic).
Paper-list entries `PA_<source>` were updated (record count and what was corrected).
Files used: `yang2020_table4.txt` (Table 4 of Yang et al. extracted from the PDF), `li2020_table1.txt` (Table 1 of Li et al. 2020).
