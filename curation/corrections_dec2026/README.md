# Record corrections, 28 December 2026

Follows the audit in `../meta_audit_dec2026/`. Every correction below was made in the seed files, the fast bundles were rebuilt from them, and the page was reloaded and checked. Nothing was changed that the audit did not flag or that could not be checked against a paper, the record's own note, or a deterministic rule.

## Result

| | before | after |
|---|---|---|
| records on the page | 160,333 | 160,304 |
| records edited | | 3,189 |
| records removed (duplicates, contradicted chromosomes) | | 29 |
| new trait names in the trait table | 703 | 710 |
| Meta-QTL clusters (home page run) | 977 | 975 |
| Meta-GWAS regions | 1,628 | 1,628 |

The Meta-QTL count is two lower after the removals and relabelling; Meta-GWAS is unchanged. Both counts were read from the page after the rebuild.

## Files

- `WheatBase_corrections_log.csv`: one row per changed field (3,335 rows): record, source, field, old value, new value, reason, evidence.
- `WheatBase_records_removed.csv`: the 29 removed records with the reason and the record that was kept.
- `WheatBase_not_corrected_needs_paper_check.csv`: audit findings that were not corrected, 4,925 rows, each with what is needed to settle it.
- `web/seed_fix02a.json`, `seed_fix02b.json`, `seed_fix02c.json`: the corrected records (full replacements by id, applied after `seed_ad64.json`) and the removed ids.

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
| PVE blanked above | 2,813 | values still to be read from the papers |
| Ji et al. 2021 records DX-07789, DX-07777, DX-07791 and the gene records DX-07772, 75, 76, 90, 92 | 8 | not settled by the paper's table |
| citations that are only a DOI link | 43 sources, 1,175 records | Crossref was busy; 32 DOIs resolve, 11 are cut off in the atlas and need the full DOI from the paper |
| four citation errors from the audit (AB_Edae2014, SU_Zhang2017 year, EX_10_21203_RS_3_RS_3948781_V1, EX_10_1094_PHYTO_06_18_0208_RVW) | 4 sources | not yet corrected |

One DOI check also found a conflict: `EX_10_1007_S10681_010_0267_Z` resolves to Wang et al. 2010, Euphytica 177, 277 to 292 ("QTL mapping of yield-related traits in the wheat germplasm 3228"), while the stored short citation reads "Kang et al., 2019". Either the DOI or the citation is wrong; the paper has to be opened to decide, so neither was changed.

## How it was checked

1. The page was loaded from the seed files with the bundles disabled and all 160,304 records dumped; every corrected field matched the intended value and no other field of any record changed.
2. `curation/fastload_dec2026/build_core.py` rebuilt `web/fast/` from that dump. The cultivar shards changed only by dropping the 29 removed ids (377 entries, 13 cultivars each) and two ids moving to the neighbouring shard; no cultivar position of any kept record changed.
3. The page was loaded again from the bundles (records ready in 2.6 s) and dumped; all page-facing fields of all 160,304 records match the seed-path dump (the bundles by design do not keep `_disease_was` or the value "named" of `trait_kind`).
4. Trait menu: Black point 95, Spot blotch 811. Removed ids are absent. Meta-QTL run: 975 clusters from 12,881 loci; Meta-GWAS: 1,628 regions. No page errors.

## Tools

Python 3.13.18, pandas 3.0.5, numpy 2.5.3, scipy 1.18.1; Playwright 1.63.0 with Chromium for the page checks; Crossref and doi.org lookups through the claude-science literature helper `verify_dois`; the atlas's own liftover (`liftover_atlas.py`) and bundle builder (`build_core.py`); WheatBase Release v1.0, November 2026.
