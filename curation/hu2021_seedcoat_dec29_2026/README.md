# Hu et al. (2021) seed coat colour QTL, and the three empty pigmentation classes (29 Dec 2026)

Owner's request (29 Dec 2026): give positions to the 7 grain redness (a*) and yellowness (b*) records, and decide what to do
with the three empty pigmentation classes "Black glume and grain pigmentation", "Blue aleurone" and "Purple pericarp".
Both were left to our judgement ("do whatever good for this").

## 1. Hu et al. (2021), Agronomy 11(2):227, DOI 10.3390/agronomy11020227

Source: owner-supplied PDF (Table 3) and the extraction workbook `Codex_ReExtraction_Additional_and_Remaining_Revised.xlsx`.

Why the 7 a*/b* records were not on the genome map: all 48 records of this paper were grade D with no position (the
workbook kept only the chromosome, in the marker column), and grade D loci are never drawn. Table 3 of the paper
prints, for every QTL detection, the flanking markers, the position in cM on the trial's linkage map and on the consensus
map, the physical region in Mbp on IWGSC RefSeq v1.0 (footnote d), the trial, LOD, PVE and the additive effect. Nothing
had to be guessed.

Checking the 48 records against Table 3 showed the same extraction faults throughout, so the whole paper was corrected,
not only the 7 records:

| Fault in the workbook | Records |
|---|---|
| No position (grade D) | all 48 |
| LOD and PVE columns shifted (for example LOD printed as a cM value, PVE as the additive effect) | 45 PVE values and 6 LOD values corrected (3 more LOD values only gained a trailing zero); each record's note says which |
| Continuation rows (blank QTL cell in the table) named only by the chromosome ("1D", "2B", "3B") and filed under "Other agronomic traits" | 33 |
| Rows of Table 3 missing from the workbook | 6 |

Table 3 has 54 detections (21 brightness CIE-L, 20 redness CIE-a, 13 yellowness CIE-b). Result: 54 records, all grade B,
all placed as an interval on RefSeq v1.0, lifted to RefSeq v2.1 and the 13 cultivar assemblies with the standing tools
(`curation/liftover_tools`, `curation/pangenome_anchors_dec2026/relift.py`).

| Class | Before | After (this paper) |
|---|---|---|
| Grain redness (a*) | 4 (11 more sat in "Other agronomic traits"), none drawn | 20, all drawn |
| Grain yellowness (b*) | 3 (10 more sat in "Other agronomic traits"), none drawn | 13, all drawn |
| Grain lightness (L*) | 13 in the atlas, 8 of them from this paper (12 more sat in "Other agronomic traits") | 21 from this paper, all drawn; 26 in the atlas |
| Other agronomic traits | 33 continuation rows | none from this paper (3,114 to 3,081) |

The 7 records the owner meant, with the physical region printed in Table 3 (RefSeq v1.0, Mb):

| Record | Name | Chr | Region (Mb) | PVE (%) | LOD |
|---|---|---|---|---|---|
| EXB031037 | qCIE-a-2B-1 | 2B | 65.11–65.32 | 3.1 | 4.21 |
| EXB031038 | qCIE-a-2B-2 | 2B | 65.47–91.84 | 3.1 | 5.47 |
| EXB031040 | qCIE-a-3B-1 | 3B | 71.8–78.6 | 4.2 | 4.22 |
| EXB031044 | qCIE-a-3B-2 | 3B | 745.73–750.14 | 30.0 | 37.69 |
| EXB031052 | qCIE-b-3B-1 | 3B | 745.73–750.14 | 54.8 | 18.49 |
| EXB031063 | qCIE-b-4B-1 | 4B | 506.15–527.3 | 39.3 | 34.56 |
| EXB031064 | qCIE-b-4D-1 | 4D | 379.24–438.26 | 11.3 | 5.64 |

Other points:

* QTL detection in the paper used ICIM with 1000 permutations at P = 0.05; the LOD threshold was 3. (The extraction note
  "Threshold: LOD >= 4.1" is a misreading of the software name "QTL IciMapping V4.1".)
* Populations: DH Sp7A (Spitfire x Bethlehem-7AS) and DH G7A (Gregory x Bethlehem-7AS). Trials: W Wongan Hills 2017,
  K Katanning 2017, GH glasshouse (Murdoch University) 2017, M Manjimup 2018; suffix 1, 2 or P = replicate 1, replicate 2
  or the mean of the two. The same QTL name in several trials is kept as one record per trial (same locus reported by
  different trials is always kept, per the standing rule).
* Trait names are the paper's: seed coat colour brightness (CIE-L), redness (CIE-a), yellowness (CIE-b), each in its own
  one-trait class.
* The PA entry `PA_EX_10_3390_AGRONOMY11020227` now states 54 records.
* The 33 rows were also removed from `curation/generalised_round4_dec29_2026/records_still_general_after_r4.csv`.

Files: `extract_table3.py` (reads the paper text, prints the 54 rows), `hu2021_table3.tsv` (its output),
`fix_hu2021.py` (aligns the 48 records to the table rows by chromosome, name and value, asserts the 6 unmatched rows are
the expected ones, applies the corrections, adds the 6 records; `--apply` writes the seed files).

## 2. The three empty pigmentation classes

Facts: no atlas record names a purple pericarp, blue aleurone or black glume locus; the three names appear in `web/` only
as DIS entries; the expression module (`curation/expression_degs/traits_dec2026/`) uses the words as separate trait
tags and does not read DIS. Seventeen vocabulary classes were empty before this change (owner-requested extension of
Dec 2026, `curation/trait_elaboration_dec2026/`), so an empty class is a normal state for a class waiting for papers.

Decision:

* **"Black glume and grain pigmentation" removed from DIS.** Its name joins two traits (glume pigmentation and grain
  pigmentation), which the standing rule on atlas classes does not allow, and the two single traits already exist as
  "Glume colour" and "Grain colour". Nothing referred to it, so no record changed class.
* **"Blue aleurone" kept.** It names one trait (blue aleurone colour, the *Ba* loci) and stays in the Pigmentation section.
  Like every class without records it is not listed in the trait menu or drawn on the genome map (the menu lists only
  classes that have records); it is still offered as a class when a record is edited or contributed, and appears
  in the menu as soon as one record carries it.
* **"Purple pericarp" kept.** It names one trait (purple pericarp colour, the *Pp* loci) and stays in the Pigmentation
  section, with the same behaviour.
* No record was written from memory. Filling these two needs papers that report Ba or Pp loci (blue aleurone from
  *Thinopyrum*/*Triticum monococcum* sources, purple pericarp from *Pp1*/*Pp3* mapping), which have to come from the
  owner's list so that every value is taken from a source.

The history files of the Dec 2026 class extension (`new_classes.json`, README) are left as they were; this note records
the change.

## 3. Page check after the rebuild (headless, from the packed bundles)

* Records 160,170 -> 160,176 (+6 missing table rows); DIS 801 -> 800 classes; no page errors.
* Genome map names: Grain redness (a*) 20, Grain yellowness (b*) 13, Grain lightness (L*) 25 of 26 drawn (the one not drawn
  is not from this paper); before, none of the 7 a*/b* records and none of this paper's records were drawn.
* Meta-GWAS unchanged: 1,628 regions.
* **Meta-QTL changed: 1,030 clusters from 12,899 loci -> 968 clusters from 12,918 loci** (19 of the paper's records enter
  the Meta-QTL input: 1D 1, 2B 3, 3A 1, 3B 8, 4B 2, 4D 2, 7A 1, 7B 1). The drop is not caused by the records themselves:
  chromosome 3A went 60 -> 26 clusters and 7A 72 -> 38 after one added locus each. Cause, measured on 3A and 7A:
  `pmqChrG` raises the number of mixture components K from 1 and stops after 4 consecutive K whose BIC did not improve;
  EM (80 iterations) gives a non-monotone BIC series, and on both chromosomes the BIC keeps falling to K = 99-100. The
  stopping point therefore moves with small changes of the input (3A: K = 74 without, 26 with the one extra locus; 7A:
  K = 78 without). Open decision for the owner: a more patient search (all K up to Kmax, or a longer run of non-improving
  K, with a fixed restart rule) would make the cluster count stable but would change the headline Meta-QTL numbers.
  The algorithm was left as it is.

Tools and versions: Python 3.13.18; Playwright 1.63.0 with Chromium 158.0.8127.88 (page checks and the dump of the
page's records); Node 22.23.5, fflate 0.8.4 bundled with esbuild 0.28.2 (packed bundles).
