# Papers still needed for the generalised trait classes (25 Dec 2026)

Final list after the papers and supplementary files on the owner's Mac were searched and read
(`../generalised_resolve_dec25_2026/`, rounds 1 and 2). It replaces the earlier list in `../generalised_trait_papers_dec25_2026/`.

## Result
- 8,066 records were in the five generalised classes (Other agronomic traits, Yield components (trait not stated), Grain quality, Spike and grain traits (trait not stated), Grain number (unit not stated)).
- 1,670 of them were given their real trait from the papers (1,515 in round 1, 155 in round 2). **6,396 records in 635 papers remain.**
- `WheatBase_papers_remaining_after_mac_search.xlsx`, one paper per row, sorted by publisher:
  1. **Download the paper**: 29 papers, 237 records. The paper is not on the Mac (or its text could not be extracted here). The record's citation was completed from Crossref where the atlas held only a cut-off title or a file name (`citation_fixes.json`).
  2. **Download supplementary**: 170 papers, 1,803 records. The paper is on the Mac and was read; it names supplementary table(s) next to QTL/MTA wording that the Mac does not hold (and the records were not extracted from them). The items named are listed on the row.
  3. **Read, no download helps**: 407 papers, 4,133 records. The paper (and any Mac supplementary file) was read, but the locus table gives no trait per locus in a form that can be read: no table caption found in the text (2,100 records), caption names a group of traits (1,779), caption names no trait the atlas knows (1,535), trait column abbreviations not defined (196), locus name is an abbreviation (104). These need the table pages read as images or checked by hand.
  4. **Gene records only**: 29 papers, 223 records. Candidate-gene records; the paper does not state a trait per gene.
- `records_still_general.csv`: every remaining record (id, locus, class, source, paper, reason).

## Points found on the way (not changed)
- Source pairs that hold the same paper twice, with many identical loci: `EX_10_4141_CJPS0820` and `EX_10_4141_CJPS0820_TXT` (33 of 34 loci identical), `EX_0812_...` and `EX_AYALA_ET_AL_2002_...` (Ayala et al. 2002), `EX_0299_...` and `EX_TRKULJA_ET_AL_2011_...` (Trkulja et al. 2011). They are probable duplicate records; nothing was deleted.
- `EX_10_1006_JCRS_2002`: the stored DOI is incomplete and the loci were extracted from a file named 10.1139_gen-2016-001.pdf; the paper must be identified first.
- `SX_LIU2019SB` (Liu et al. 2019): the paper text is held under `DX_WB_B15_0705`. Grain number is calculated there from grain yield and thousand-grain weight and no unit is stated, so its 32 records stay in Grain number (unit not stated).

## Files
`build_remaining.py` (builds the workbook and CSV from the page dump, the extracted paper text and the Mac match tables), `fetch_citations.py` and `citation_fixes.json` (Crossref citations for 16 sources).

## Tools used
Python 3.13.18, openpyxl 3.1.5, Crossref REST API (api.crossref.org), pdftotext 24.02.0 (cloud) and 22.02.0 (Mac VM) for the paper text, Playwright for Python 1.63.0 with Chromium 158.0.8127.88 for the page dump and checks, git 2.43.0.
