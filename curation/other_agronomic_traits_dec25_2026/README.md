# Other agronomic traits: one named trait per locus, read from the papers (25 Dec 2026)

Request (owner, 25 Dec 2026): the class "Other agronomic traits" (8,468 records, 443 papers) held generic wording ("Agronomic / complex trait", "Yield-related
trait"), abbreviations only, or no wording; the papers are on the owner's Mac. Give each locus ONE specific trait exactly as the paper states it; a locus
reported for several traits becomes one record per trait; no generalising.

## What was done
1. Paper files: 428 of the 443 papers were found among the 23,397 PDFs of the owner's Mac (match by DOI, then title) and 49 supplementary files
   (xlsx, xls, docx, csv, pdf tables); text extracted with pdftotext (22.02.0 on the Mac VM, 24.02.0 in the cloud), openpyxl 3.1.5, xlrd 2.0.2,
   python-docx 1.2.0, lxml 6.1.3. The extracted text is not stored in the repository (copyright); the 15 unmatched papers are listed in the reference files.
2. Resolver (`oa_engine.py`, built on `../trait_specific_dec24_2026/engine.py`): in this order, (a) the wording stored with the record when it is a code the
   paper defines or a specific trait; (b) a trait column in the paper's table; (c) the trait code in the QTL name when the paper defines it; (d) the table row
   (or its cells) that holds the locus; (e) the leading trait code of the locus name. A trait is accepted only if it names ONE trait; rows with several
   traits, stress-condition-only labels, composite indices (principal components, stress tolerance index of two traits) and anything undefined stay unchanged.
3. `oa_curated.py`: reviewed list of 137 new single-trait classes (each with its section), wording synonyms, per-paper trait codes
   (germination set S42976_021_00240_3, PCE_70510, PLOS ONE 0208217, Plants 10030539, STRESS_2026_101312 ...), name rules for the Fusarium head blight
   paper S00122_020_03631_Y (VRI, INC, SEV, DON), and stress-to-control ratio columns. An umbrella atlas class ("Biomass and straw yield") is replaced by the
   specific trait the paper names.
4. `fix_oa.py --apply` wrote the seed files (marker "trait specified from the source paper (25 Dec 2026)" in the curation field, the trait as the paper
   states it in the evidence field, the earlier wording kept in the note), added 137 classes to the atlas class list and, for 21 papers, their trait text.

## Result
8,468 records: 3,675 specified and changed in place (plus 50 new records for loci that the paper reports for more than one trait), 4,793 left unchanged.
Specified by: table row 1,557, record wording 1,147, table column 400, QTL name 383, record name 189, trait code 76.
`decisions.csv` lists every decision (record, paper, locus, trait read, class, how read); `trait_to_class_map.csv` the wording-to-class map;
`left_unchanged.csv` every open record with the reason; `sources_in_scope.csv` the papers.
The still-open records are in `../other_agronomic_reference_dec25_2026/` (reference xlsx, csv, bib, DOI list).

## Checks
Page loaded headless (Playwright for Python 1.63.0, Chromium 158.0.8127.88): 160,054 records, bundles vs seed dump identical on class, chromosome, positions, grade,
reference, name and trait (only float rounding of 113 positions differs in the 13th digit); "Other agronomic traits" 8,468 to 4,793; all 137 new classes are in
the class list, the trait menu and carry records; Meta-QTL (1,027 clusters from 12,870 loci) and Meta-GWAS (1,628 regions) run; no page errors.
Tools: Python 3.13.18, git 2.43.0.

## Not specified on purpose
Sources whose papers give no trait for the locus in the text (marker lists of selection signatures, population-structure loci), whose supplement is not on the
Mac (FPLS_2020_00175 Table S5, PCE_70510 supplement, SX_026, SX_039, SX_046, SX_003 and others) or whose rows carry several traits (meta-QTL tables) stay as they
were; none was guessed.
