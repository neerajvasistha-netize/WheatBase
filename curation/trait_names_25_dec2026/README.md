# WheatBase_25 trait-name workbook (21 Dec 2026)

Source: `WheatBase_25_trait_names.xlsx`, supplied by the owner. 53 studies (P01–P25 numbered,
F01–F32 free-threshing collection), 21,543 observations, each row carrying the trait name as the
paper itself writes it, plus chromosome, marker or locus name, position, interval, PVE, model and
the exact table and row it was read from.

## Two jobs, because the workbook straddles the atlas

**30 of the 53 papers are already in the atlas** (matched by DOI, 20,440 rows). Rows were paired to
existing records on marker, locus name or chromosome-plus-position, taking a pairing only where every
candidate row agreed on the trait name, with the PVE used to break ties.

* **9,116 records confirmed unchanged** - the workbook's trait name already matched what the atlas
  held. This is the largest independent check the atlas's trait assignments have had.
* **929 records corrected**: 901 moved to a class that names their trait, 28 renamed in place.
* **23 of the 53 papers were not in the atlas** (1,103 rows) and are imported as `web/seed_wb25.json`.

## Pending questions this workbook answered

* **Abdi et al. 2023 (P10 / SX_011)**, the 189 robust-GWAS records that carried no trait: 114 spike
  internode length, 26 first principal component, 22 second principal component, 16 thousand kernel
  weight, 8 spike weight, 2 grain yield, 1 grain number per spike.
* **Aili Li et al. 2022 (P11 / SX_LI2022MP)**: `SN` = seed number per main spike, `GT` = grain
  thickness ("the average thickness of 10 grains measured with the vernier caliper"), `ET` =
  effective tillers ("number of strong tillers at individual plant after maturing").
* **Malakondaiah et al. 2025**: `EWD` = ear weight difference, `EWD_P` = the same as a percentage,
  `SSI` = stress susceptibility index, each with the paper's formula.
* **Hammers et al. 2026 (P20)** independently confirms the sawfly import made earlier this month:
  114 stem cutting, 104 stem solidness, 31 plant height, 19 heading date - the same four counts
  reached from the model column of Supplemental Table 5.

## Assembly of P02, established rather than assumed

Li et al. (2019, Annals of Botany) reports 963 marker-trait associations with base-pair positions
but names no assembly. 872 of its Axiom markers already sit elsewhere in the atlas with RefSeq v1.0
coordinates, and **924 of 924 comparable positions matched to within 10 kb**, so the positions are
RefSeq v1.0. Those 924 records are anchored and lifted to v2.1 (892 ok, 32 inverted) and to all 13
cultivar assemblies. 12 records whose chromosome disagrees with the marker's chromosome elsewhere in
the atlas were left unanchored and say so in their note. The remaining 140 rows come from papers that
map on genetic (cM) maps only and are chromosome-level, grade D.

## Two wrong DOIs in the workbook

* F01 was listed as `10.1023/A:1008639913764`, which does not resolve. The paper (Simonetti et al.
  1999, *Genetic Resources and Crop Evolution* 46:267-271) is `10.1023/a:1008602009133`. An erratum
  exists at `10.1023/a:1017263021467`.
* P02 was listed as `10.1093/aob_mcz041`; the DOI is `10.1093/aob/mcz041`.

Both are corrected in the atlas, with the correction recorded in the paper entry. All 23 citations
were fetched from Crossref and checked against the workbook's titles.

## Classes added (11)

Threshability, Glume tenacity, Rachis fragility, Spike morphology and Ear weight difference (Spike);
Grain rubidium (Rb), Grain strontium (Sr) and Grain lithium (Li) (Micronutrient); Drought tolerance
index and Stress susceptibility index (Abiotic); Multi-trait principal component (Agronomic).

The last of these is deliberately not named for a single trait: its 177 records are principal
components of between 4 and 30 measured traits, and the sources present them as composite scores.
Calling such a record by any one trait name would be false. The class says what it is, and every
record's note repeats it.

Atlas after this work, before the correction below: **159,850 records, 185 trait classes**.

## Correction, same day: P02 was already in the atlas

The DOI-overlap check that decided which of the 53 papers were new ran on the workbook's own DOI
strings. P02's was written `10.1093/aob_mcz041`, with an underscore where the slash belongs, so it
did not match the atlas's correctly spelled `10.1093/aob/mcz041` and the paper was treated as new.
The DOI was corrected later in the same session, when the citations were checked against Crossref,
but by then the overlap check had already run and 963 duplicate records had been written.

The duplication was caught by the atlas itself: the Mega locus viewer showed that none of the new
records reached Meta-GWAS, and tracing that back found `studyOf()` resolving both `WB25_P02` and the
existing `EX_10_1093_AOB_MCZ041` to the same DOI, so the meta-analysis was correctly treating them as
one study and keeping only one record per study.

The atlas's own 966 records for Li et al. (2019) are the better set: they already carry the trait
names, 963 are anchored on RefSeq v2.1, and they hold the p-values and intervals that the workbook
rows lack. So the 963 imported records, the `WB25_P02` source and its paper entry were deleted and
the originals left untouched. **What remains from this import is 140 records from 22 papers.**

Re-checked against the corrected DOIs, those 22 are all genuinely absent from the atlas. 48 of the
140 carry an SSR marker (Xgwm154, Xgwm537 and the like) that other papers in the atlas also use;
those are different references reporting at the same marker, which the atlas keeps as separate
records by standing rule.

The lesson for future imports: run the DOI-overlap check **after** the citations have been verified
against Crossref, not before, because a single wrong character in a supplied DOI defeats it.

Atlas after the correction: **158,887 records, 185 trait classes**.
