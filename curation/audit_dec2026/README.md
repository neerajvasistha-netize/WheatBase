# WheatBase audit, 23 Dec 2026

Every view and tool of the page was loaded headless (Playwright) and used with its example input; the data were scanned for impossible values.
No page errors, failed requests or console errors were found in the 8 views and 18 tool panes. Findings:

## Fixed in this batch
| Finding | Records | Fix |
|---|---|---|
| Name stored as the text "undefined" (Ren et al. 2025, lodging GWAS, TAG; seed_ex04/ex05) | 3,457 | name = marker (the convention for MTAs) |
| Empty name (Qaseem 2019 and Yu 2013; seed_gm02) | 127 | descriptive name, e.g. "Dry weight / biomass (DW), control [C] locus on 1A (marker not given)" |
| A p-value or other table number (< 0.001 Mb) stored as the physical position, so the record drew at 0 Mb of its chromosome and entered the Meta-QTL / Meta-GWAS runs | 319 (`fix_nonposition_values.py`, old values in `position_not_coordinate_removed.csv`) | 284 records lose the position and become grade D ("no usable physical position, awaiting in silico placement"); 35 keep a valid peak and lose only start/end |
| PVE shown as "0.0649 %" where the paper gives a fraction | 64 sources, about 17,900 records | page shows 6.49 % with a note "As reported: 0.0649, a fraction of the variance"; CSV/TSV downloads gain a `pve_percent` column (the `pve` column stays as stored). A source counts as fractions when it has 3 or more values, all 1 or less, at least 3 of them below 1 (`pve_fraction_sources.csv`) |
| PVE / LOD / -log10(p) shown with floating-point noise ("5.2440000000000001E-2", "5.23251278035495") | about 8,900 records | tidied for display only (6 significant digits); stored values are unchanged |

After the fix: 159,013 records; Meta-QTL 1,027 meta-QTL (was 1,018), Meta-GWAS 1,635 regions (was 1,633); all intervals ordered, no NaN, p and q within 0 to 1.

## Reported, not changed (owner to decide)
- `stray_word_names_review.csv` (278): text-mined MTA/QTL records with no position whose name is a single English word ("on", "to", "from", "locus", "Field", "Biomass" ...).
- `position_beyond_chromosome_end.csv` (543): positions more than 1 Mb past the end of the chromosome (some are RefSeq v1.0 versus v2.1 length differences, the rest are as published).
- `negative_pve.csv` (9), `start_after_end.csv` (1).
- About 49 positions between 1 kb and 50 kb (mostly QTL peaks in Lr/Yr papers) are probably unit slips but cannot be corrected without the paper.
- 583 sources have no URL, 47 citations have no year, 50 sources have no records, 131 DOIs appear under two source keys.

## Reference lists for the groups that need the papers (24 Dec 2026)
`WheatBase_Flagged_Records_Reference_List.xlsx`, built by `reference_lists.py` from the CSVs above plus the page bundles:
for each of the four groups (single-word names 278; positions beyond the chromosome end 543; negative PVE 9 and start after end 1;
positions of 1-50 kb 49) a sheet of papers (citation, DOI link, number of flagged records) and a sheet of the flagged records.
Correction found while building it: `audit_report.py` tested all 543 records against RefSeq v1.0 chromosome lengths. Tested against
the length of each record's own assembly, 172 of the 543 are beyond the chromosome end (160 RefSeq v1.0, 12 RefSeq v2.1); the other 371
are RefSeq v2.1 or v2.0 positions that only exceed the v1.0 length. Column L of `B_records` carries this test. The 1-50 kb group is read
from the page bundles (49 records; the seed files give 48 because one record is overridden by a later seed file).

