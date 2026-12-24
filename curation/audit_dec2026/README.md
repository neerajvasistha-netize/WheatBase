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


## 24 Dec 2026: owner's audit of the four flagged groups applied
Two audit workbooks were supplied for the groups above (`WheatBase_Flagged_Audit.xlsx`, 880 decisions, and
`WheatBase_Flagged_Records_Audited_Corrected.xlsx`). Where they agree and the source paper confirms, the correction was made;
`apply_audit_24dec.py` makes every edit (re-runnable, `--dry` for a check), `audit_24dec_applied.csv` lists each changed value
(old and new), and `audit_24dec_held.csv` (built by `build_held_list_24dec.py`) lists what was left unchanged, with the reason.
Every changed record carries an "Audit, 24 Dec 2026: ..." sentence in its note.

| Applied | Records | Detail |
|---|---|---|
| Names recovered, group A | 32 | 16 phenotype names (trait class set, name "<trait> locus <chr>", no position invented), 3 markers (barc108 etc.), 9 flanking-marker intervals, 5 gene names (Psy1-A1/B1) |
| Marker positions, GM_Abdollahi2022 | 5 | GM-00794, -00802, -00809, -00832, -00844 now carry the closest GBS marker of the QTL from Table 3 (grade B, RefSeq v1.0) |
| Assembly relabelled to RefSeq v2.1 | 68 | AB_Rustamova2026b records beyond the v1.0 chromosome end; the paper anchors markers to RefSeq v2.1; values unchanged, asm rebuilt |
| Assembly relabelled to RefSeq v2.0 | 2 | SX-04904, SX-04992 (source map is v2.0; bp values unchanged) |
| Assembly set to CS-IAAS | 2 | AB-00634, AB-00719 (Table S3 states CS-IAAS); interval kept, no conversion to other assemblies |
| Interval corrected | 1 | SX-01072 QHld.msu-1B = 1B:660,551,164-694,722,974 (the paper text); the stored interval was this widened by 10 Mb on each side |
| Negative R2 | 9 | Schierenbeck records: PVE left blank, the additive effect stored in `effect`, note explains the negative R2 |

Two trait classes were added to `DIS` because nothing fitted: "Cookie top grade" (Quality; the source table says "Cookie Top Grade",
the existing "Cookie top grain" is a near-duplicate to be decided) and "Plant survival after speckled snow mold exposure" (Necrotroph).
`CS-IAAS` was added to `REFS`.

### Checked against the papers before editing
- GM-00844: the second audit proposed chr 4A 614.700608 (Qbio-Irr.mah-4A); Table 3 of the paper gives Qbio-Irr.mia-1D = chr1D_34011022, so the first audit was followed.
  The LOD (3.98) and PVE (10.70) stored for this record belong to a different row of Table 3 (Qbio-Irr.3P-4A). The same row offset was seen for GM-00794 and GM-00802
  (stored LOD/PVE differ from the paper rows). LOD and PVE were not changed; the GM_Abdollahi2022 batch (82 records) needs re-extraction.
- SX-01072: see the table above; both start and end were wrong (the second audit caught only the end). Other SX_044 records probably show the same +/-10 Mb pattern (not changed).
- Rustamova 2026b (bioRxiv 10.64898/2026.01.14.699455): 4,376 records, 68 now v2.1. 147 carry a note that the position came from the atlas marker table and were excluded.
  The other 4,161 paper-positioned records are probably also v2.1 but were not changed because only the 68 beyond the v1.0 chromosome end were flagged. Owner to decide.

### Not changed (see `audit_24dec_held.csv`, 481 rows)
246 "Hold name" (single-word names left as they are), 94 "Hold position", 71 relabels from the second audit where a fit to v2.1 is the only evidence, 24 manual checks,
22 unit checks plus 10 probable divide-by-1000 slips, 7 possible v2.0, 3 rounding checks, SX-X015 (the two audits conflict), the SX-04992 rename (cannot be verified;
neighbouring SX_001 S8C records are named by SNP counts such as "19", "2", "16", which is a batch-wide naming problem), and V1345 (already deleted by `seed_live.json`).
Not done either: positions for the 16 recovered-phenotype records (the Table 5 cM/Mb is in the note only), splitting the "Yellow pigment content / Yellow index" two-trait records,
and the 28 corrected citations or DOIs listed on the second workbook's References sheet.

## Second pass: the 246 "Hold name" records (24 Dec 2026)
The owner asked for the 278 single-word-name records to be audited against the papers (on the owner's Mac and Drive). The 246 that the workbooks had
kept as "Hold name" were grouped by paper (103 papers) and each was read against its table. Script: `apply_audit_held_24dec.py`; decisions with the reason
for every record: `held_decisions/` (`common.DEC` corrected, `common.KEEP` unchanged); logs: `audit_24dec_held_applied.csv` (every field changed, old and new)
and `audit_24dec_held_unchanged.csv` (reason, and whether removal is recommended).

| Result | Records |
|---|---|
| Corrected from the paper's table (name = marker, interval or QTL name; trait; trait class; PVE; LOD or other statistic; effect) | 135 |
| of which a position was added (paper gives bp on a named assembly: Sharma 2026 SNPs, Singh 2023 CCN SNP, gene dv4) | 14 |
| Left unchanged because the record is not a locus (sentence fragment, table of clones or NIL means, synteny table), or already correct, or the paper could not be found | 111 (86 recommended for removal) |

Thirteen trait classes were added to `DIS`, each one individual trait: Seedling internode length, Leaf 1 length, Leaf 1 width, Leaf 3 width, Culm length (Agronomic);
Awn length, Glume length (Spike); Bread mixing time, Mixograph tolerance (Quality); Hessian fly resistance (Insect); Cereal cyst nematode resistance (Nematode);
Aluminium concentration (Abiotic); Coleoptile spiralling (Agronomic). `DIS` now has 424 classes.

Patterns found: the name is the first word of the trait or a cut word; LOD/PVE/effect columns shifted (cM position, P-value digits, additive effect, FDR or kernel weight
stored as PVE); two papers loaded under two source keys (Ayala 2002, Kato 2001; both copies corrected); Brinton 2017 (all 15 records of the paper are NIL means, not QTL).
Positions were not added where the table gives bp without naming the assembly. After the change the page holds 159,013 records and 18,839 with a physical position (8 more
than before); the Meta-QTL tool (per-chromosome mixture models chosen by BIC) now returns 1,004 meta-QTL from 11,055 loci (was 1,027 from 11,047).
