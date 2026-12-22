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

## Positions for the new records (22 Dec 2026)

The 140 imported records all arrived chromosome-level, grade D, because their papers map on genetic
maps. 64 of them now carry a physical position, from evidence already in the atlas rather than from
any new measurement.

**40 from candidate gene IDs (grade B).** The 40 glume-hardness records of F28 name IWGSC genes such as
`TraesCS2A02G263500.1`. The atlas gene cache gives each one its RefSeq v1.0 coordinate, so chromosome
and position are the gene's own.

**24 from markers the atlas has already placed (grade C).** Their SSR markers (Xgwm154, Xgwm537,
Xgwm371 and others) sit at exactly one position on the record's own chromosome under other references
in the atlas. The position is the marker's, not this paper's, which is what grade C records.

All 64 were lifted to RefSeq v2.1 and the 13 cultivar assemblies, and all 64 now appear on the map and
in the genomic interval search.

### A chromosome defect of this import, found and fixed

50 of the 140 records carried an invalid chromosome: 49 read "A" and one read "2". The cause was in the
import itself, not the workbook. The chromosome normaliser ran `re.sub(r'[^0-9ABD]', '', str(value))`
over an empty cell, which pandas renders as the string `nan`, and the "A" of `nan` survived the filter.
Every F28 row and nine other rows have no chromosome in the workbook, so all of them became "A".

The 40 F28 records take their chromosome from the gene ID, which is authoritative. The other ten name
only a locus (`Q`, `Q / q`, `Q region`, `5AQ, 5Bq, 5Dq`, `sog`, `sog2`, `Tg-B1`, `btr1`, `Br1`,
`TaLAX1 and Q`); the atlas holds no position for any of them under any reference, and their source rows
give no chromosome, so the chromosome was removed and nothing is asserted in its place. Each says so in
its note. Assigning Q to 5A from general knowledge would have been inventing a value the source lacks.

The normaliser should test for a missing value before stripping characters. Any future import using the
same helper needs the same check.

### What is left, and why in-silico PCR will not do it

76 records still have no position: 28 carry a marker name, 48 name only a locus or gene, and 10 have no
chromosome either. In-silico PCR cannot close this gap here. None of the 140 records carries a primer
sequence, so there is nothing to amplify from; the container holds no wheat genome to amplify against,
only the gene-coordinate cache and the pangenome anchors; and even with primers, an SSR amplifies at the
homoeologous locus on all three genomes, so ePCR in hexaploid wheat returns several hits that have to be
resolved by the map position anyway.

The 28 markers are the tractable set, and a table of marker positions settles them directly:
`wheatbase_markers_needing_positions.csv` lists every one with its record, source, chromosome and trait.

### Ten more placed from the owner's marker files (22 Dec 2026)

The owner pointed at `~/Downloads/map`. Four files were staged: `Wheat_Marker_Catalogue.xlsx`,
`Wheat_SSR_RefMap_110101.csv`, `SSR_marker_sequences.xlsx` and `WuMa_071219.csv`.

Ten further records were placed, from the atlas's own marker tables rather than from those files:
`XwPt-1294` and `XwPt-8554` and `XtPt-3136` from the DArT tag alignment table
(`curation/dart_positions_nov25`), and `Xgwm610` (three records), `Xgwm513`, `Xbarc136` (two records)
and `XwPt-1888` from the anchored consensus maps (`curation/consensus_maps_nov25`). Each match is on the
chromosome the source gives and at one position only; grade C, because the position is the marker's and
not the paper's.

The catalogue's three physical-position sheets hold 50,647 usable rows (907 SSR, 76 MAS, 52,709 DArT,
on Chinese Spring and DArT GBS GFFs, chromosomes written `chr1A`). None of them matches any of the 66
records still unplaced: those name old RFLP probes (`Xpsr370`, `XksuG44`, `XksuP16`, `XksuP23`,
`Xrsq805`, `Xe423204`) or nothing but a locus (`Q`, `btr1`, `Br1`, `Tg-B1`, `sog`, `sog2`, `Br-A2`,
`Br-A3`, `Qbr.sau-2D1`, `TaLAX1`), and 19 F29 records name neither marker nor locus.

**Atlas state: 140 new records, 74 with a physical position (40 grade B from gene IDs, 34 grade C from
markers), 66 chromosome-level.**

### What the owner's own in-silico PCR run already showed

`SSR_marker_sequences.xlsx` carries a sheet, "Atlas markers needing position", from an earlier curation
round: 154 markers wanted for other atlas records, with primers where public and a column recording an
in-silico PCR product on RefSeq v1.0. It answers whether ePCR is worth repeating, and the answer depends
entirely on the marker family.

| Family | Listed | No public primer | No product | Product, chromosome agrees | Product, chromosome **disagrees** |
|---|---|---|---|---|---|
| GWM | 59 | 30 | 22 | **7** | 0 |
| BARC | 28 | 10 | 9 | 1 | **8** |
| WMC | 33 | 33 | 0 | 0 | 0 |
| CFD | 17 | 17 | 0 | 0 | 0 |
| CFA | 12 | 12 | 0 | 0 | 0 |
| GDM | 5 | 5 | 0 | 0 | 0 |

47 markers had primers and were run. 8 gave a position agreeing with the atlas chromosome: 17% of those
run, 5% of the 154 listed. Every GWM product agreed (7 of 7); 8 of 9 BARC products landed on a different
chromosome from the record, which is what a GC-clamped primer pair amplifying a homoeologue looks like.

So ePCR is usable for GWM primers and should not be trusted for BARC. It is not a general route either
way: 107 of the 154 markers have no public primer sequence at all, and the earlier round recorded that
GrainGenes refuses automated access, so those sequences have to be fetched by hand.
