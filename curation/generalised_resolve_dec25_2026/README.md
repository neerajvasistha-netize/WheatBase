# Generalised trait classes: corrections from the owner's papers (25 Dec 2026)

Owner's request: the five classes Other agronomic traits, Yield components (trait not stated), Grain quality,
Spike and grain traits (trait not stated) and Grain number (unit not stated) must not carry a generalised trait.
The papers were searched on the owner's Mac (main PDFs and the supplementary files kept beside them), their text and
supplementary tables were extracted, and each record was given the trait the paper itself states for that locus.

## Result
- 8,066 records in the five classes; 7,797 of them belong to 672 papers whose text was available.
- Round 1: 1,515 records were given their real trait (856 from Yield components, 507 from Other agronomic traits, 92 from Grain quality, 60 from Spike and grain traits).
  Read from: trait code or wording on the table row 777, table caption 244, single-trait paper title and abstract 234, QTL-name code 223, trait column of a supplementary table 37, other 11.
- Round 2 (caption wordings read in the papers and added to `gen_curated.py`): 155 more records, spike extension length 34 (DX_WB_B30_1463), grain molybdenum 52 (SX_039, GMoC), grain yield 19 (DX_WB_B1_0041, GY vector), wheat dwarf virus 19, polyphenol oxidase activity 16, vitamin B1 content 10 and vitamin B2 content 5; 3 new classes (Spike extension length in Spike, Vitamin B1 content and Vitamin B2 content in Quality), one trait each. In all, 1,670 records corrected; 6,396 records remain in the five classes.
- 11 records were added because a locus is listed by the paper for two traits (one record per trait, `-t2` ids).
- 1 new class, Relative water content (section Physiology), one trait only.
- 6,127 records in the papers with text could not be given a trait from the paper (`left_unchanged.csv`, with the reason for each). They stay in their class until the supplementary table or the paper text gives the trait next to each locus; they are listed paper by paper in `../generalised_remaining_papers_dec25_2026/`.

## Rules the reader follows (`gen_engine.py`, on top of `../other_agronomic_traits_dec25_2026/oa_engine.py`)
1. A record is never given a trait the paper does not state.
2. The trait comes first from the record's own wording or paper code, the QTL-name code, a Trait column of the paper's supplementary table, or the trait code on the table row.
3. Failing that, from the caption of the locus table, only when the caption names exactly one known trait (captions naming several traits or a group of traits are refused).
4. Failing that, from the title and abstract, only for a paper whose title names one trait, whose locus tables have no caption naming a trait, and only for loci whose own name does not carry another trait's code (QGw..., QFlan...).
5. Refused: one-word traits next to tolerance, resistance, stability, fluorescence and similar; spans after at/during/after/before/post/pre (a stage, not a trait); enumerations ("kernel weight and length"); "per spikelet" read as "per spike"; locus names that are a word cut from the text, an abbreviation, a gene identifier (TraesCS...) or a gene symbol (Ta...).
6. Multi-trait loci become one record per trait; PVE and p-value stay those printed for the locus.

## Files
- `decisions.csv` (record, source, trait as read, class, how read), `left_unchanged.csv`, `trait_to_class_map.csv`, `possible_duplicates_kept.csv` (44 records with the same locus, class, PVE and p-value as another record of the same paper, kept for checking), `pa_left.json`.
- `fix_gen.py` (dry run by default, `--apply` writes), `gen_engine.py`, `gen_curated.py`, `review_gen.py` (prints the caption or title behind each caption/single-trait decision), `card2.py`, `sources_in_scope.csv`.

## Tools used
Python 3.13.18, openpyxl 3.1.5, pdftotext 24.02.0 (cloud) and 22.02.0 (Mac VM, python 3.10.12 with xlrd 2.0.2, python-docx 1.2.0, lxml 6.1.3 for the supplementary files), Playwright for Python 1.63.0 with Chromium 158.0.8127.88 (page checks), Node v22.23.5, git 2.43.0.
