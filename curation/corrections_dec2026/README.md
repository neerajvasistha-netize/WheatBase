# Record corrections, 28 December 2026

Follows the audit in `../meta_audit_dec2026/`. Every correction below was made in the seed files, the fast bundles were rebuilt from them, and the page was reloaded and checked. Nothing was changed that the audit did not flag or that could not be checked against a paper, the record's own note, or a deterministic rule.

## Result

| | before | after |
|---|---|---|
| records on the page | 160,333 | 160,024 |
| records edited (first pass, audit) | | 3,189 |
| records edited (second pass, papers from Drive and the Mac) | | 1,739 |
| records removed (first pass: 29 duplicates or contradicted chromosomes; second pass: 280 duplicates) | | 309 |
| new trait names in the trait table | 703 | 710 |
| Meta-QTL clusters (home page run) | 977 | 1,030 (975 after the first pass) |
| Meta-QTL loci entering the run | | 12,899 (12,881 after the first pass) |
| Meta-GWAS regions | 1,628 | 1,628 |

The first pass lowered the Meta-QTL count by two (removals and relabelling). The second pass raised it from 975 to 1,030 because the 18 Song et al. 2023 QTLs now have positions (see below). With those 18 records taken out of the page, the same run gives 975 clusters from 12,881 loci again, so nothing else moved. The per-chromosome counts shift in both directions (for example 2B 45 to 74, 5A 43 to 26, 3B 66 to 53 with the Song QTLs in), so the number of clusters on a chromosome is sensitive to a few added loci; quote the total with that in mind. Meta-GWAS is unchanged. All counts were read from the page after the rebuild.

## Files

- `WheatBase_corrections_log.csv`: one row per changed field (5,074 rows: 3,335 from the first pass, 1,739 from the second): record, source, field, old value, new value, reason, evidence.
- `WheatBase_records_removed.csv`: the 309 removed records (29 first pass, 280 second pass) with the reason and the record that was kept.
- `WheatBase_not_corrected_needs_paper_check.csv`: audit findings that were not corrected, 4,925 rows, each with what is needed to settle it.
- `WheatBase_blank_PVE_status.csv`: the 2,534 records whose PVE was blanked in the first pass and still exist, with what is stored now, whether the value was restored and, if not, what is needed.
- `web/seed_fix02a.json`, `seed_fix02b.json`, `seed_fix02c.json`: the first-pass corrected records (full replacements by id, applied after `seed_ad64.json`) and the removed ids.
- `web/seed_fix03a.json` to `seed_fix03d.json`: the second-pass corrected records (full replacements by id, applied after `seed_fix02c.json`); `seed_fix03d.json` also holds the 280 removed ids.

## What was corrected

**Percent variance explained (PVE), 3,081 field changes.**
- Read from the paper and stored: Khan et al. 2024 (Table 5, R2 x 100), Shahinnia et al. 2016 (Table 2), Li et al. 2021 (Supplementary Table S4, 119 MTAs), Guan et al. 2018 (R2 column of the source rows, 91 records; the paper's own range of 3.13 to 21.36 % for grain number per spike matches the stored fractions), and Kumar et al. 2020 where the QTL name had one entry in the paper's table (maximum of the stated range).
- Removed because the stored value was not a PVE: a header placeholder ("2") in 1,037 records of 46 sources, a placeholder "3" in 40 records of one source, a placeholder of 100 in the Kumar et al. 2020 records that had no single table entry (12 QTL names with two table entries and 378 AX-marker records), and text that had slid into the PVE field in 1,346 records of seven sources (marker names, coordinates, chromosome names, a method sentence). A blank PVE is shown as a dash by the page. The values still have to be read from the papers (see the not-corrected list).

**Traits.**
- Black point: 99 records had been filed under spot blotch (sources Lv2020PD, S4_P033, Liu2017BMC, Tang2022PD, A_spot_blotch_033, CJ2022BP). They are now "Black point", a new trait (category Necrotroph, which is my classification; change it in `DIS` if you prefer another). Four of them (S4_P033) were removed as duplicates, so 95 remain.
- Khan et al. 2024: 23 records now carry the trait named in Table 5 (transpiration rate, canopy temperature depression, photosynthetic rate, stay green, grain yield per plant) with the right stage, plus P value and evidence; EXB009967 moved from 4D to 1B as in the table. Six new trait names were added to the trait table for these.
- Ji et al. 2021: 12 records relabelled "Flour redness (a*)" as in the paper.

**Positions.**
- Eight records had a negative RefSeq v2.1 start (the gene-anchor liftover extrapolated before the first anchor on 2B, 1D and others). The v2.1 entry is clamped to 0 and flagged `clamped_to_chromosome_start`; the reported v1.0 values are untouched.
- SX-X015 (Xu et al. 2022, Table S3) was stored high to low (3A 561.03 to 510.14 Mb), which made the liftover fail. Stored as 510.14 to 561.03 Mb, the name and note corrected, and lifted again with `curation/liftover_tools/liftover_atlas.py`: RefSeq v2.1 3A 521.465 to 563.597 Mb (321 anchors, flag ok).

**Duplicates removed (29).**
- 8 extra copies of 4 pleiotropic-gene records that were identical in gene, trait, source and position.
- 21 records whose DOI is shared with a richer source already in the atlas (S4_P033 against Liu2017BMC; A_FHB_035 R0898 to R0910 against EX_10_3389_FPLS_2022_946700; EXB031337 and EXB031338 against V_ErginbasOrakci2018).
- 2 Ji et al. 2021 records whose chromosome contradicts the locus name in the paper.
- The audit's 251 "exact duplicates" are not duplicates: 243 differ in their evidence text (different environments or traits). Only the groups above were true duplicates, so no other record was removed.

## Second pass: what the papers from Google Drive and the Mac settled

The papers were taken from the owner's Google Drive first and then from the Mac. Only what a paper or its supplement settles was changed.

**PVE restored (762 records).**
- Zahedi et al. 2026 (Sci Rep), 713 records: PVE read from the R2 (%) column of Supplementary Datasets S3 to S14. Each record matched exactly one supplement row on SNP, trait, chromosome and P value, and the R2 in the record's own "Source row as read" note equals the supplement value (largest difference 0.0005). As a further check, 8,005 other records of the same paper that already carried a PVE all match the supplement R2 (P matched within 0.2 %); the 381 records of that paper that stay blank carry no PVE in the extraction (378 of them come from Supplementary Dataset S30).
- Mora et al. 2015 (Mol Breed), 49 records: the paper reports "PV (%)" and the supplement gives R2, so PVE is R2 x 100; all 49 matched one supplement row and equal the R2 in the note.

**Song et al. 2023 (Front Plant Sci 14:1203253), 298 records rebuilt as 18.**
- The atlas held one unpositioned record (grade D) for each overlapping selection sweep, 298 records for what are the paper's 18 QTLs (Table S7). The smallest id per QTL name was kept and 280 duplicates were removed (listed in `WheatBase_records_removed.csv`).
- The 18 kept records now carry the interval (Mb, IWGSC RefSeq v1.0), the peak SNP, the P value and -log10(P), the environments and the number of significant SNPs, grade A, and positions lifted to RefSeq v2.1 (all 18 flag ok) and the 13 cultivars (216 ok, 11 inverted, 7 wide gap) with `liftover_atlas.py`. The note gives the Table S9 sweep counts by origin (this study, Hao et al. 2020, Li et al. 2022) and the known QTL or GWAS loci in the region. The paper reports no PVE for these QTLs, so none is stored.

**Information kept, not guessed (959 records).**
- Cerit et al. 2023 (Agronomy 13:2402), 922 records: these are epistatic interaction rows. The text blanked from the PVE field in the first pass was the interacting locus; it is now written into the note. PVE stays blank because the extracted row gives a LOD, not a PVE, and Table S6 was not available to check it.
- Arif et al. 2022 (29 records) and Luo et al. 2021 (8 records): the value blanked from the PVE field is now written into the note as the extracted value, probably the interacting or flanking locus, marked "not verified against the paper".

**Still blank (1,772 of the 2,534 blanked records that still exist).** 923 are the Cerit rows above and 390 are Kumar et al. 2020 (Tables 3 and 4 give %PVE for 16 QTL names, parsed but not yet applied; 378 AX-marker records have no per-marker PVE in the paper). The other 459 are spread over 50 sources whose papers still have to be read; `WheatBase_blank_PVE_status.csv` lists each record. Of the 2,813 records blanked in the first pass, 279 were Song et al. duplicates and no longer exist.

**Papers not on the Mac.** Nine papers (24 blanked rows) are not on the Mac and could not be checked: Sharma 2025, Chen 2019, Deng 2010, Ma 2023, Tang 2011, Schierenbeck 2023, Yang 2019, Li 2025 and Sajjad 2014 (only two pages on the Mac). Their references were sent to the owner on 28 December 2026.

## What was not corrected, and why

| finding | records | reason |
|---|---|---|
| peak marker in the note differs from the marker field | 2,961 | needs the paper to say which is right |
| position quoted in the note differs from the stored coordinate | 765 | stored positions are re-mapped values; no rule decides |
| PVE of 60 % or more | 652 | most are extraction errors, some may be genuine; each needs its paper |
| peak outside the interval | 271 | paper check |
| liftover residual above 10 Mb | 200 | anchors or locus position need checking |
| chromosome field disagrees with the chromosome in the locus name | 47 | paper check (for example Z0415 QFhb.nwafu-5BS stored on 3A) |
| one assembly entry has no chromosome | 29 | liftover rerun needed |
| PVE blanked above | 1,772 still blank (of 2,813 blanked; 762 restored, 279 were removed duplicates) | values still to be read from the papers (see `WheatBase_blank_PVE_status.csv`) |
| Ji et al. 2021 records DX-07789, DX-07777, DX-07791 and the gene records DX-07772, 75, 76, 90, 92 | 8 | not settled by the paper's table |
| citations that are only a DOI link | 43 sources, 1,175 records | Crossref was busy; 32 DOIs resolve, 11 are cut off in the atlas and need the full DOI from the paper |
| four citation errors from the audit (AB_Edae2014, SU_Zhang2017 year, EX_10_21203_RS_3_RS_3948781_V1, EX_10_1094_PHYTO_06_18_0208_RVW) | 4 sources | not yet corrected |

One DOI check also found a conflict: `EX_10_1007_S10681_010_0267_Z` resolves to Wang et al. 2010, Euphytica 177, 277 to 292 ("QTL mapping of yield-related traits in the wheat germplasm 3228"), while the stored short citation reads "Kang et al., 2019". Either the DOI or the citation is wrong; the paper has to be opened to decide, so neither was changed.

## How it was checked

1. The page was loaded from the seed files with the bundles disabled and all 160,304 records dumped; every corrected field matched the intended value and no other field of any record changed.
2. `curation/fastload_dec2026/build_core.py` rebuilt `web/fast/` from that dump. The cultivar shards changed only by dropping the 29 removed ids (377 entries, 13 cultivars each) and two ids moving to the neighbouring shard; no cultivar position of any kept record changed.
3. The page was loaded again from the bundles (records ready in 2.6 s) and dumped; all page-facing fields of all 160,304 records match the seed-path dump (the bundles by design do not keep `_disease_was` or the value "named" of `trait_kind`).
4. Trait menu: Black point 95, Spot blotch 811. Removed ids are absent. Meta-QTL run: 975 clusters from 12,881 loci; Meta-GWAS: 1,628 regions. No page errors.

Second pass:

5. The page was loaded from the seed files again (bundles disabled) and 160,024 records dumped. Compared with the dump taken before the second pass, 280 records are gone (all Song et al. 2023 duplicates), none was added, and 1,739 records changed in exactly the intended fields: Zahedi 713 and Mora 49 (PVE and curation text), Cerit 922, Arif 29 and Luo 8 (note and curation text), Song 18 (interval, marker, P value, grade, evidence, note, assembly positions).
6. `build_core.py` rebuilt `web/fast/` (core01 to 09, det08 to 26, the manifest and the cultivar shards asmc_*_01 and _02 changed; pa, rare, sources and papers are identical). A dump of the page loaded from the new bundles matches the seed-path dump in every field except the three the bundles do not keep by design (`trait_kind` value "named", `_disease_was`, `_pve_rejected`), the same differences as the earlier build.
7. Page checks from the bundles: no page errors; removed ids absent; Meta-QTL 1,030 clusters from 12,899 loci; Meta-GWAS 1,628 regions; with the 18 Song records taken out of the page the Meta-QTL run gives 975 clusters from 12,881 loci.

## Tools

Python 3.13.18, pandas 3.0.5, numpy 2.5.3, scipy 1.18.1; Playwright 1.63.0 with Chromium for the page checks; openpyxl and pypdf for reading the supplementary tables and papers (versions not recorded); Crossref and doi.org lookups through the claude-science literature helper `verify_dois`; the atlas's own liftover (`liftover_atlas.py`) and bundle builder (`build_core.py`); WheatBase Release v1.0, November 2026.
