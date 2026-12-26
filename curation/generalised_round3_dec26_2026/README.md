# Generalised trait names fixed from the newly supplied papers (26 Dec 2026)

Continuation of `generalised_resolve_dec25_2026/` and `generalised_remaining_papers_dec25_2026/`.
The owner put 305 DOI-named folders (279 with the paper PDF, 226 with supplementary files) into
`WheatBase_generalised_traits`. Their text was merged into the per-source paper text files and every
atlas record that still sat in one of the five generalised classes (Other agronomic traits, Yield
components (trait not stated), Grain quality, Spike and grain traits (trait not stated), Grain number
(unit not stated)) was read again against its paper.

## Result

| | records |
|---|---|
| Loci in the 290 merged sources that were in the five generalised classes | 3,141 |
| Given the trait the paper names | 482 |
| Extra records created because the paper lists the locus for a second trait | 25 |
| Still general (reasons below) | 2,659 |
| New trait classes added to the atlas | 7 |

Records now in the five classes across the whole atlas (all sources): Other agronomic traits 3,788,
Yield components (trait not stated) 1,006, Grain quality 689, Spike and grain traits (trait not stated) 380,
Grain number (unit not stated) 33 (before this round: 4,166 / 1,072 / 692 / 415 / 33).

New classes (each names one trait): Flag leaf length-width ratio, Seedling leaf length, Seedling length,
Seedling vigour index II (section Agronomic); Root convex hull area (Root); Whole-plant phosphorus
concentration (Macronutrient); Winter survival rate (Abiotic).

## How a trait was read

Only what the paper states. In order: the trait column or sheet of the paper's own table; a trait code
defined in the paper and used in the locus name or table (for example FlYd = flour yield, GWP = grain
weight per plant, PV/TV/BD/FV/SB = RVA viscosity parameters); the title of a supplementary sheet that
holds one trait (Rathore et al. 2026, Tables S6 to S17). No trait was inferred.

Each decision was then checked a second time against the paper text (`verify_r3.py`, `verify2_r3.py`):
the locus name and the trait wording or code must stand on the same line, or, when the record carries its
own p-value, the row of the paper that has this locus and this p-value must lie in the trait block of the
decided trait. 11 decisions failed this check and were not applied (for example a SNP that the paper lists
for flowering time, grain yield and awns: the record's p-value showed which of the three it was). The
reviewed exceptions (paper tables that name the trait per row but give no statistic to match) are listed in
`verify2_r3.py` (`REVIEWED`).

Several wordings of one class for one locus (the same trait in two years) became one record with the
qualifiers joined, for example "grain number per ear (2017, 2018)". A locus that the paper lists for two
different traits became one record per trait (`-t2` ids), as in the earlier rounds.

## Left unchanged on purpose

* Mulugeta et al. 2023 (EX_10_3389_FPLS_2023_1192356, 147 loci): the loci are Fst selection-signature
  outliers (Supplementary Table 4), not trait loci. They cannot be given a trait.
* SX_021 (39): a meta-QTL hotspot table with several traits per row.
* SX_046 (107): mixograph codes other than WAB are not defined in the paper.
* DX_B1_0035 days to maturity rows, DX_B11_0547 PH and SDW rows, DX_B3_0107 heading date rows, calcium-
  dependent protein kinase word fragments, Liu 2019 grain number rows (kept as "unit not stated" as decided
  on 25 Dec): checked in the paper and excluded (`overrides_r3.json`).

Reasons for the 2,659 still general (`left_unchanged_r3.csv`): paper has no locus table caption that names a
trait 885; caption names no known trait 686; caption names a group of traits 561; gene identifiers only 188;
trait column wording not in the alias list 113; excluded after review 80; several traits in one table row
92; locus name an abbreviation or a table fragment 32; other 22.

`records_still_general_after_r3.csv` lists every record still in the five classes (5,896), with its source,
DOI and either the reason above or "paper not yet in the downloaded set" (3,237 records in 382 papers).

## Files

* `merge_texts.py`, `merge_log.json`: merge of the new PDF and supplementary text into the paper texts.
* `fix_gen_r3.py`: the resolver (dry run by default; `--apply --verified` writes the seed files).
* `r3_curated.py`: per-paper code lists (code, atlas class, paper wording), name rules, sheet-title traits.
* `overrides_r3.json`, `manual_r3.json`: exclusions after reading the paper and one hand-entered decision.
* `verify_r3.py`, `verify2_r3.py`: the two checks; `verified_ok_r3.csv` and `verified_bad_r3.csv` hold the outcome.
* `decisions_r3.csv`: all 524 decisions of the last dry run before applying (input of the two checks).
* `decisions_applied_r3.csv`, `trait_to_class_map_applied_r3.csv`: what was applied.
* `records_specified_r3.csv`: every changed or new record with its earlier class, new class and wording.
* `left_unchanged_r3.csv`, `records_still_general_after_r3.csv`: what stays general and why.
* Earlier dry-run outputs (`decisions_r3_first_pass.csv`, `left_unchanged_first_pass_r3.csv`, dry run logs).

## After the seed change

Fast bundles rebuilt from a dump of the seed files (`curation/fastload_dec2026/`). The page loaded headless
with 160,131 records, no page errors, the bundle values equal to the seed values (112 coordinates differ in
the 12th digit only), all 7 new classes in the trait menu with records, and Meta-QTL (975 clusters) and
Meta-GWAS runs completing.

## Tools and versions

Python 3.13.18; openpyxl 3.1.5 and xlrd 2.0.2 (spreadsheets); pdftotext 24.02.0 (cloud) and 22.02.0 (the
owner's Mac, for the downloaded PDFs); python-docx (Word supplements); Playwright for Python 1.63.0 with
Chromium 158.0.8127.88 (page dump and checks); git 2.43.0. No paper PDFs are committed.
