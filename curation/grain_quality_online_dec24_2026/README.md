# Grain quality: specific traits read from the source papers (24 Dec 2026)

Task: the atlas had 1,527 locus records in the class "Grain quality", an umbrella label that came from the extraction workbooks and not
from the papers. Each record must carry the trait its own paper reports, one trait per class, with no generalising.

## Result
- 720 of the 1,527 records now carry a specific trait (plus 45 paper-list entries); 36 records were split into one record per trait,
  which created 40 new records (the same locus reported for several traits).
- 792 records remain in "Grain quality" on the page (794 in the seed files; 2 are not shown; 807 before the Rahim et al. 2022 update of 25 Dec 2026, which set the trait of 15 gene records); the reasons are in `unresolved_by_source.csv`
  (106 sources) and the artefacts in `suspect_records.csv` (40 records).
- 58 new trait classes were added, each with its section (`../trait_specific_dec24_2026/sections.py`). Page after the change: 159,797 records,
  546 trait classes, Meta-QTL 998 clusters, Meta-GWAS 1,634 regions, no page errors; the bundle-built page matches the seed-file page on
  every record (disease, trait).
- Classes given most often in this round: Days to heading (88), Grain protein content (87), Grain zinc (Zn) (37), Powdery mildew (28), Grain anthocyanin content (26), Seasonal type (25), Amylopectin content (25), Restorer of fertility (21), Wheat blossom midge (19), Percentage volume of A- or B-granules (18), Thousand grain weight (17), Aluminium toxicity (16), Harvest index (15), Flour yield (15), Flag leaf protein content (14), Grain cadmium (Cd) (11), Pre-harvest sprouting (11), Test weight (11), Gluten strength (11), Embryo lethality in wheat–rye hybrids (10).

## Method
1. `step1_sources.py` groups the records by source paper (163 papers). `step2_europepmc.py`, `step3_fetch.py`, `step3b_xml_first.py` and
   `step4_openalex.py` look up each paper by DOI in Europe PMC and OpenAlex and download the open full text (JATS XML) and supplementary files.
2. `step5_xml_tables.py` and `step6_assemble.py` turn the XML, supplementary Word/Excel files and the owner's PDFs into one text per paper
   (tables kept row by row).
3. `try_sources.py` runs the resolver of `../trait_specific_dec24_2026/engine.py` on each paper. Rules, in order: a rule written for the paper (`rules_gq.py`,
   `rules_gq_gen.py`); the record's own wording; the paper's trait codes decoded from its text; the trait column or the table heading above the
   row of the locus (`gen_sechead.py` writes one auditable rule per record). A trait is taken only when the paper states it for that locus.
4. A record is left alone when the paper gives several traits for the locus without saying which row belongs to it, when the supplementary table is not available, or
   when the stored file does not match the paper.
5. `../trait_specific_dec24_2026/fix_traits.py --apply` writes the seed files (previous class kept in `_disease_was`, an evidence sentence and the marker
   "trait specified from the source paper (24 Dec 2026)"), `fix_pa.py` sets the paper-list entries, then the fast bundles were rebuilt
   (`../fastload_dec2026/build_core.py`) and the page was tested headless.

## Tools and versions
Python 3.13.18; Europe PMC REST API and OpenAlex API (read with urllib); lxml 6.1.3; openpyxl 3.1.5; python-docx 1.2.0; xlrd 2.0.2; pdftotext 24.02.0 (poppler);
pandas 3.0.5; Playwright for Python 1.63.0 with Chromium 158.0.8127.88 (page tests and record dumps); git 2.43.0.

## Not resolved, and why (largest first; full list in `unresolved_by_source.csv`)
- Trait stated only in a supplementary or closed-access table that was not available here, e.g. Jin 2016 (71), Ahmed 2021 (64), Cabrera 2014 (58),
  Zhou 2021 GlutoPeak (51), Colasuonno 2017 (80 gene-anchored markers without a per-marker trait), the Wu 2024 chromosome-named rows (19).
- Source file and paper do not match: `EX_10_1016_S1002_0160_21` (11), `EX_10_1371_JOURNAL` (39), `EX_10_6084_M9_FIGSHARE` (7). Needs the right file from the owner.
- Extraction artefacts (locus names are fragments of text or counts): see `suspect_records.csv`. They were not deleted; the owner decides.
- Genes with several traits in one paper (for example NAM-A1: senescence, grain protein, zinc, iron; Payne 1987 Glu-1 alleles: bread-making quality) are left until each trait can be stated per record.

## Step 8: reference file for the 792 records still in Grain quality (25 Dec 2026)
`step8_reference_file.py` reads a dump of the page and writes `WheatBase_unresolved_792_reference.xlsx` (sheets README, By paper with 106 papers, Records with 792 rows, Not on page with 2 seed-file records that the page leaves out), `WheatBase_unresolved_792_records.csv` (the Records sheet) and `WheatBase_unresolved_792_papers.bib` (103 Zotero entries covering 104 sources; EX_10_1371_JOURNAL and EX_10_4141_CJPS0820_TXT have no DOI known in full and are only in the sheet). Per record: position, marker, PVE, the table of the paper it came from, the trait wording stored now, the reason it is unresolved and what would resolve it.
