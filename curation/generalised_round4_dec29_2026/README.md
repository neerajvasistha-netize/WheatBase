# Round 4 (29 Dec 2026): records still in the five generalised trait classes

Input: `../generalised_round3_dec26_2026/records_still_general_after_r3.csv` (5,896 records in Other agronomic traits,
Yield components (trait not stated), Grain quality, Spike and grain traits (trait not stated), Grain number (unit not stated)).

Method (same rules as rounds 1-3): the one trait each paper states for a locus; nothing is guessed.
1. `r4_curated.py`: per paper, the trait codes used in the QTL names (and name rules where a paper names loci by pattern), each with the
   paper's own definition quoted, the atlas class it maps to, and any new one-trait class (`new(section, names...)`).
2. `verify_r4.py`: every quoted definition must be found in the paper text (`quote_check_r4.csv`; 107 exact, 3 found as words within
   400 characters because of column/line breaks, none missing). `fix_gen_r4.py --apply` stops if any quote is missing.
3. `fix_gen_r4.py`: second check inside the script: a record is changed only if its locus name itself carries the code (or matches the
   name rule); rows named by marker only (e.g. AX-..., BS000...) stay unchanged (`second_check_r4.csv`, `left_unchanged_r4.csv`).
   Seed files and the class list in `web/index.html` are edited; `_disease_was` keeps the earlier class.
4. Fast bundles rebuilt from a seed-path dump (`curation/fastload_dec2026/`), page verified: 160,024 records, Meta-QTL 1,030 clusters
   from 12,899 loci and Meta-GWAS 1,628 regions (both unchanged), no page errors.

Result: 625 records specified (batch 1: 373 in 14 papers; batch 2: 252 in 31 papers), 61 new one-trait classes (44 + 17), no records
added or removed. Records still in the five classes: 5,257 (`records_still_general_after_r4.csv`), of which about 1,000 have coded
names whose paper has no definition we could read (no text on the Mac, or abbreviations the paper does not define) and the rest are
marker-named GWAS rows whose trait is in a table that has to be read paper by paper.

Same-key records (same locus, class, PVE and p-value inside one paper) are kept, not merged: `possible_duplicates_kept_r4.csv`.
