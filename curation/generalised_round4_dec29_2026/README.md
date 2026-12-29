# Round 4 (29 Dec 2026): records still in the five generalised trait classes

Input: `../generalised_round3_dec26_2026/records_still_general_after_r3.csv` (5,896 records in Other agronomic traits,
Yield components (trait not stated), Grain quality, Spike and grain traits (trait not stated), Grain number (unit not stated)).

Method (same rules as rounds 1-3): the one trait each paper states for a locus; nothing is guessed.
1. `r4_curated.py`: per paper, the trait codes used in the QTL names (and name rules where a paper names loci by pattern), each with the
   paper's own definition quoted, the atlas class it maps to, and any new one-trait class (`new(section, names...)`).
2. `verify_r4.py`: every quoted definition must be found in the paper text (`quote_check_r4.csv`; 164 exact, 5 found as words within
   400 characters because of column/line breaks, none missing). `fix_gen_r4.py --apply` stops if any quote is missing.
3. `fix_gen_r4.py`: second check inside the script: a record is changed only if its locus name itself carries the code (or matches the
   name rule); rows named by marker only (e.g. AX-..., BS000...) stay unchanged (`second_check_r4.csv`, `left_unchanged_r4.csv`).
   Seed files and the class list in `web/index.html` are edited; `_disease_was` keeps the earlier class.
4. Fast bundles rebuilt from a seed-path dump (`curation/fastload_dec2026/`), page verified against the previously pushed bundles
   after each batch: 160,170 records (no record added or removed), Meta-QTL 1,030 clusters from 12,899 loci and Meta-GWAS 1,628
   regions (unchanged), no page errors, every new class present in the trait menu.

Result: 918 records specified (batch 1: 373 in 14 papers; batch 2: 252 in 24 papers; batch 3: 293 in 15 papers), 88 new one-trait
classes (44 + 17 + 27), no records added or removed. Records still in the five classes: 4,964 in 567 sources
(`records_still_general_after_r4.csv`), of which about 1,000 have coded names whose paper has no definition we could read (no text
on the Mac, or abbreviations the paper does not define) and the rest are marker-named GWAS rows whose trait is in a table that has to
be read paper by paper.

## Batch 3 (293 records, 15 papers, 27 new classes)
Yu et al. 2021 Mixograph midline traits (107; 4 new Quality classes), Daba 2018 kernel weight and length (28), Li 2022 glume stomata
(27; 6 new Physiology classes), Zhang 2019 steamed bread texture (17; 5 new Quality classes), Thambugala 2020 Fusarium head blight (16;
moved into the existing disease class), Liu 2018 canopy temperature (14), Yang 2014 (Acta Agron Sin) and Yang 2015 (Euphytica) grain arabinoxylan (13 and 8;
1 new class, water-unextractable arabinoxylan), Vazquez 2014 Cephalosporium stripe (10), McCartney 2005 (9), Ali 2026 forage traits
(9; 5 new classes), Cui 2014 yield difference between high and low nitrogen (9; 1 new class), Arif 2011 seed longevity (9), Li 2015
spike number per unit area (9), Arif 2020 durum drought and relative traits (8; 7 new classes).
One earlier decision corrected (`fix_steamed_bread_hardness.py`): record DX-13365 (QHa-4A, Zhang 2019) is hardness of the steamed
bread, not kernel hardness; moved from 'Grain hardness' to the new class 'Steamed bread hardness'.

Left unchanged on purpose (paper does not state one trait per locus, or the names are not the paper's own):
- Tyrka 2023 (DX_WB_B1_0037): the QPhen loci combine several traits (plant height, heading, TKW, lodging).
- EX_10_1007_S10681_015_1594_X: records compiled by a review from other papers; the paper text does not match the names (see the open
  Kang/Wang DOI question).
- DX_WB_B35_1698 (review of GWAS, Qyr/QDS names), EX_10_1016_J_CPB_2024_100326 (names Qdtyld.cas-* are combinations made in the
  extraction; the paper's own names are Qtgw, Qgns, Qpyd, Qsns), EX_10_3724_SP_J_1006_2023_21018 (Chl; names from several cited studies).
- Naruoka 2015 (EX_10_1007_S00122_015_2492_2): the 4 rows still in Other agronomic traits exactly duplicate existing stripe rust rows of
  the same paper (same name, marker, PVE). Not specified, because that would create exact duplicates; the rows are recommended for removal.
- 14 rows whose names do not carry a trait code (marker-named rows of DX_WB_B26_1240, DX_WB_B36_1727, DX_WB_B4_0160, and EXB083668
  named only 'QTL'): `second_check_r4.csv` marks them NOT TRACEABLE; they are not in `decisions_r4.csv`.

Same-key records (same locus, class, PVE and p-value inside one paper) are kept, not merged: `possible_duplicates_kept_r4.csv`.
