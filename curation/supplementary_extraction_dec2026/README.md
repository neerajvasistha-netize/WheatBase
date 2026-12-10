# Supplementary-file extraction (owner, Dec 2026)

Source: WheatBase_Supplementary_Atlas.xlsx (owner's ChatGPT extraction from supplementary files only; 329,868 rows, 195 studies).
Cleaned in code (copy: WheatBase_Supplementary_Atlas_CLEANED.xlsx in the owner's Downloads/WheatBase_Extracted_Data):
- removed 244,136 rows with no real trait (NS, table names, PCA axes), 42,610 with missing/shifted chromosome, 6,686 gene-ID lists
- held 20,789 rows of 3 bulk studies for checking (10.1007/s00122-019-03522-x, 10.1093/plphys/kiaf154, 10.1007/s00122-025-04980-2)
- kept 15,647: 1,394 placeable (new study, Mb + RefSeq v1.0/v2.1 + chromosome), 7,835 without usable position (for in silico PCR), 6,418 from studies already in the atlas (skipped by rule)
Imported: web/seed_sx01.json, 1,393 records (SX-00001...), 8 studies (one row dropped: chromosome in locus name contradicts chr). bp values given in Mb columns were converted to Mb.
Positions: v1.0 records lifted to v2.1 (gene anchors), v2.1 records converted to v1.0, all 13 cultivars by relift.py.
Traits: categories mapped to DIS traits; element symbols (Ni, Mn, Cu, ...) to Grain quality, Cd to Cadmium accumulation, FTbegin/FTend to Phenology; other unexplained abbreviations kept under Other agronomic traits.
Citations: DOIs resolve at doi.org; Crossref metadata confirmed for Semagn 2022 and Zapata 2026 (Crossref busy for the rest; titles from the extraction's Folder_Summaries).
