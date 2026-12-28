# WheatBase genome-wide meta-analysis and curation audit (28 December 2026)

Atlas release analysed: WheatBase Release v1.0, November 2026 (160,333 records, 3,974 sources with records).
Nothing in `web/` was changed by this work. All suggested fixes below are proposals for the curator.

## Files

| File | Content |
|---|---|
| `WheatBase_hotspot_regions.csv` | 13 genome-wide significant hotspot regions (H1 to H13), with depth, traits, categories and cloned or designated genes within 1 Mb |
| `WheatBase_bin_depth_v2.1.csv` | study depth for each of the 14,235 one-Mb bins of RefSeq v2.1, with null summary, pointwise p and BH q |
| `WheatBase_trait_replication.csv` | cross-study replication by trait (157 traits with at least 10 loci) |
| `WheatBase_known_gene_recovery.csv` | held-out recovery of 864 cloned or designated genes |
| `WheatBase_meta_summary.json` | counts used by the hotspot analysis |
| `WheatBase_audit_check_summary.csv` | 16 automated integrity checks with counts |
| `WheatBase_audit_flagged_records.csv` | every record flagged by an automated check (5,606 rows) |
| `WheatBase_audit_doi_sample.csv` | DOI and citation check of 200 randomly drawn sources |
| `WheatBase_audit_paper_checks.csv` | 14 records read against their papers |
| `WheatBase_audit_sheet.xlsx` | 172 records to verify by hand, grouped by paper, with the paper checks, the automated checks and the black point records |
| `WheatBase_audit_black_point_records.csv` | 99 records about black point labelled Spot blotch |
| `WheatBase_audit_shared_doi_sources.csv` | 134 DOIs held by two source keys |
| `WheatBase_hotspot_genome_map.png`, `WheatBase_validation_panels.png` | figures |
| `WheatBase_meta_audit_notebook.ipynb` | every cell of the analysis session with its code and output (includes earlier atlas work; the contact address in two older cells was removed) |

## 1. Genome-wide hotspot meta-analysis

Method. Records with a physical position on RefSeq v2.1 (112,899 of 160,333; 1,966 studies; 469 traits) were turned into 46,094 independent locus units (one per study and chromosome). A unit covers its reported interval (up to 60 Mb), or the peak plus or minus 2.5 Mb for QTL with a peak only, or plus or minus 1 Mb for MTA and QTN, with a minimum of 0.2 Mb. Study depth is the number of independent studies covering each 1 Mb bin. The null re-places every unit at a random annotated gene position on its own chromosome (1,000 permutations). The significance threshold is the 95th percentile of the genome-wide maximum depth (family-wise error 5%).

Result. Observed maximum depth 144 against a null maximum of 66 (median), 76 (95th percentile), 82 (99th) and 88 (largest). Threshold 76 studies. 47 bins reach it and form 13 regions (list in `WheatBase_hotspot_regions.csv`). 977 of 14,235 bins have BH q below 0.05. The strongest region, H9 on 3B at 11 to 20 Mb (depth 144, 208 studies), contains the Fhb1 locus. Nine of the 13 regions lie within the first 25 Mb of a chromosome.

Robustness. With a uniform-position null all 47 bins stay significant; with units of 20 Mb or less 45 of 47 stay; with grades A and B only 23 of 47 stay.

## 2. Validation

- Two evidence types (220 studies reporting both removed): 980 QTL and BSA studies against 766 MTA and QTN studies. Bin depth correlates (Spearman rho 0.70), but the null gives 0.677 (p = 0.002) and the top 5% overlap is 356 against 351 expected (p = 0.49), so broad agreement is mostly gene density. The sharper tests do hold: GWAS depth inside QTL-defined hotspots is 26.74 against 17.56 expected (p = 0.002), QTL depth inside GWAS-defined hotspots is 22.5 against 13.34 (p = 0.002), and 212 bins are significant in both types against 0.61 expected. Of the 47 primary hotspot bins, 29 are significant in both.
- Multi-trait hotspots: bins with at least 22 traits (each with 2 or more independent studies): 15 observed against 0.11 expected (largest null value 3). At least 27 traits: 5A 589 Mb and 6A 613 Mb. At least 13 trait categories: 37 against 4.21 expected; at least 15: 1 against 0.05 (p = 0.037). These use 300 permutations, so the smallest possible p is 1/301.
- Cross-study replication (50,720 trait-locus pairs, 193 traits): a locus is replicated if another study of the same trait lies within the window. Observed against null at 1, 2.5, 5 and 10 Mb: 0.2811 against 0.2202, 0.4297 against 0.3806, 0.5535 against 0.5231, 0.6661 against 0.6552 (p = 0.0033 at each, the permutation floor). The excess is real but modest and shrinks with window size. Per trait (157 traits with 10 or more loci), 87 exceed the null at 1 Mb and 40 have BH q below 0.05.
- Held-out genes (the gene's own study excluded, 2,000 draws): of 115 cloned genes 54 (0.470) lie within a locus of another study at 0 Mb, against a null mean of 34.4 (p = 0.0005); 70 against 55.7 at 5 Mb. Designated genes of grades A to C (n = 651): 401 against 224.4. SU and SG genes (n = 98): 48 against 28.6. Cloned genes inside the hotspot bins: 7 against 1.2 expected (largest null value 4); designated genes 39 against 5.3 (largest 11).

## 3. Curation audit

Automated checks (`WheatBase_audit_check_summary.csv`). Counts, not all errors:
- Position written in the note differs from the stored coordinate: 765 of 53,496 records (1.43%); 181 within 1 Mb, 506 within 1 to 50 Mb, 78 over 50 Mb. Mostly RefSeq v1.0 converted records (445) and v2.1 as-reported records (200). The three sources with most: EX_10_3389_FPLS_2022_838088 (161), EX_10_1007_S00122_023_04494_9 (151), EX_10_3390_PLANTS10020211 (119).
- Chromosome in the locus name differs from the stored chromosome: 47 of 36,126 (0.13%). Some are alien chromosomes (for example 7E) and are not errors.
- Peak outside its own interval: 271 of 4,983 (5.44%), but only 75 by more than 1 Mb and 47 by more than 10 Mb.
- Negative coordinate: 8 records. Start after end: 1 record. Beyond the chromosome end: 0 of 120,210.
- PVE: none above 100 or negative; exactly 100 in 414 records (0.50%, probably a placeholder); 60 to 100 in 658 (0.79%).
- Exact duplicates (same fields and note text): 251 records.
- Liftover: RefSeq v2.1 position more than 10 Mb from the local trend of v1.0 to v2.1 in 200 of 99,532 (0.20%); 1 record with different chromosomes in v1.0 and v2.1 (an unanchored chrUn position); 29 entries with no chromosome in one assembly. (A first version of this check counted 30 as discordant; 29 of them were missing chromosomes, so the check was redefined.)
- Peak marker text differs from the marker field: 2,961 of 83,533 (3.54%); low severity.

DOI and citation sample (`WheatBase_audit_doi_sample.csv`): 200 sources with a DOI, drawn at random (seed 20261228). All 200 resolve in Crossref with a title. First author matches in 198 of 200 (95% Wilson interval 96.4 to 99.7%); title overlap of at least 0.6 in 191; year within one year in 198; no retraction notice found (0 of 200; upper 95% bound 1.9%) and one correction notice. The Crossref retraction check was not completed for every sampled DOI, so read the retraction result as incomplete. Four sources to fix: AB_Edae2014 (citation without title), SU_Zhang2017 (Crossref year 2016, stored 2017), EX_10_21203_RS_3_RS_3948781_V1 and EX_10_1094_PHYTO_06_18_0208_RVW (citation is only a URL).

Sources. 4,028 source entries: 3,444 with a doi.org link, 582 without a link, 2 other; 43 have a citation that is only a URL or empty (1,175 records); 579 sources that hold records have no DOI.

Two sources under one DOI. 134 DOIs are held by exactly two source keys (4,320 records). Because the meta-analysis counts studies by DOI, this causes no inflation of depth. Only 3 of the 134 DOIs hold loci that are identical under both keys: 18 distinct loci (36 records) in total (10.1186/s12870-017-1167-3, 10.3389/fpls.2022.946700, 10.3390/ijms19092666). These are record-level duplicates to merge.

Black point labelled Spot blotch. The atlas has no Black point trait. 99 records whose locus names contain "black point" carry the label Spot blotch (sources Lv2020PD 30, S4_P033 26, Liu2017BMC 24, Tang2022PD 11, A_spot_blotch_033 6, CJ2022BP 2). Following the specific-trait-name rule, a Black point trait should be added and these records moved. Not done here.

Paper checks (`WheatBase_audit_paper_checks.csv`). 14 records from open-access papers were read against the paper. 13 could be decided: 6 matched on every field compared, 3 had the locus confirmed but position or PVE could not be compared, and 4 had a field that disagrees with the paper: R0277 (paper is a black point GWAS, record says Spot blotch), THV-00547 (PVE 2 stored, 13% in the paper table), EXB009964 (PVE 63.5 and P stored; the 63.5 is a cM position of another marker; paper gives P 0.000131 and R2 0.07873), DX-07781 (trait stored as flour lightness L*, paper lists the marker for flour redness a*). One (V1114) could not be decided. So 4 of 13 decided records (95% Wilson interval 12.7 to 57.6%) or 4 of the 10 whose fields could be compared (16.8 to 68.7%) had a field error. The sample is small and drawn from open-access papers, so the interval is wide and the rate is not an atlas-wide error rate. All 13 decided loci were found in their paper.

`WheatBase_audit_sheet.xlsx` holds 172 further records (61 random draws within class, and up to a fixed number per automated check) with empty columns for a person to record what the paper says.

## 4. Limits

- Hotspot depth counts studies, so it reflects research effort. Fusarium head blight and stripe rust are the most studied traits and dominate several regions (H9: 85 FHB studies). Hotspots are enriched where studies concentrate, not proof of a causal gene.
- Nine of 13 regions lie within the first 25 Mb of a chromosome, where gene density and sampling both differ; the null re-places units at annotated gene positions, which absorbs gene density only.
- 47,434 of 160,333 records are not in the hotspot analysis: they have no usable physical position or fall outside the eligibility rules (112,899 were used).
- The replication excess is small (for example 0.5535 against 0.5231 at 5 Mb); it is a modest signal, not a strong one.
- The page's own Meta-QTL tool (EM clustering of QTL on a genetic map) was not re-run.
- The paper checks were read through a fetch tool that returns summaries of the open-access page, not the page text itself; each outcome needs confirmation by a person before a record is changed. Many atlas records come from supplementary tables that the tool could not see.
- 300 permutations were used for the multi-trait tests (smallest p 1/301); 1,000 for the hotspot threshold.

## 5. Suggested fixes for the curator (not applied)

1. Add a Black point trait and move the 99 records.
2. Correct the four paper-check records (R0277, THV-00547, EXB009964, DX-07781) after checking the papers.
3. Merge the 18 loci duplicated under two source keys and review the 251 exact duplicates.
4. Fix the 8 negative coordinates and the 1 record with start after end.
5. Review the 414 records with PVE exactly 100 and the 765 position disagreements (start with the three sources named above).
6. Complete the four citations listed in the DOI sample section.

## 6. Tools and versions

Python 3.13.18; numpy 2.5.3; pandas 3.0.5; scipy 1.18.1; matplotlib 3.11.2; openpyxl 3.1.5. Runs used Claude Science (cloud copy). Atlas data: WheatBase Release v1.0, November 2026, from `web/fast/` (commit d8e9f11). DOI checks used the Crossref API through the Claude Science literature helpers. Paper checks used the WebSearch and WebFetch tools of Claude; these tools do not report a version number.
