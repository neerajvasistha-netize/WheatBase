# Seven items from one owner workbook (Book3.xlsx, 16 Dec 2026)

The owner supplied a scratch workbook holding trait keys for six papers and, for two of them, a locus
table. Each paper's records were corrected on their own; nothing was carried from one paper's key to
another. 2,768 records gained a trait and 12 new QTL records were added.

## 1. Hao et al. (2022) Front. Plant Sci. 13:835306 - SX_037, 893 records

All 893 sat under "Other agronomic traits" with no trait, though each one's source sheet is named for its
trait code. Key as supplied: protein content (PC), gluten content (GC), baking value (BV), sedimentation
value (SV), grain hardness (HA).

PC 358 -> Grain protein content; HA 297 -> Grain hardness; SV 101 -> Sedimentation value; BV 87 -> Grain
quality; GC 50 -> Gluten strength and content. Baking value has no class of its own and none was added: it
is a composite end-use index, so it sits under Grain quality with the trait line naming it.

Positions: the records still have none. The supplementary gives a bp figure but names no assembly, and the
owner supplied only the trait key, so nothing was inferred.

## 2. Li et al. (2025) Plant Cell Environ., TaERF112 - EX_10_1111_PCE_70332, 351 records

All 351 were under the umbrella "Nutrient use efficiency" and carried bare codes. The Methods, as supplied,
give every name, unit and formula. All 351 are now named and the class follows the measurement:

* Phosphorus use efficiency 132 - RPC, SPC, RPA, SPA, PPA, RPUE, SPUE, PPUE (the P concentrations,
  accumulations and utilisation efficiencies, with their formulae in the trait line)
* Root system architecture 174 - TRL, TRSA (ROSA), TRV (RV), RAD, RTN, RSR
* Seedling biomass 32 - RDW, SDW, PDW
* Plant height 13 - PH

The atlas codes TRSA and TRV are the paper's ROSA (root surface area) and RV (root volume).

## 3. Lu et al. (2025) Plant Breed. - EX_10_1111_PBR_70011, 456 records

Codes were stored but not expanded, and the classes were umbrellas ("Yield components (trait not stated)"
261, "Spike and grain traits (trait not stated)" 83). Kernel uniformity is the coefficient of variation of
four kernel measurements, which is a distinct concept from kernel size, so one class was added:

**New class: Grain uniformity** (Grain section). KPCV 85, KU 83, KLCV 81, KACV 54, KWCV 41 = 344 records.
TKW 112 stays under Thousand grain weight.

## 4. Liu et al. (2022) Front. Genet. 13:934757 - SX_020, 285 records

Key: flag leaf length (FLL), flag leaf width (FLW), uppermost internode length (UIL), plant morphology (PM,
scored prostrate / semi-prostrate / erect).

**47 records had been filed as Powdery mildew because the code PM was read as powdery mildew.** The paper
reports no disease trait at all. PM is plant morphology: those 47 now sit under Tillering and plant
architecture, and their notes say what the mistake was. FLL 95 and FLW 54 -> Leaf morphology; UIL 89 ->
Peduncle length, the uppermost internode being the peduncle. Powdery mildew records for this paper: 0.

## 5. Malakondaiah et al. (2025) Protoplasma, doi 10.1007/s00709-025-02031-7 - 325 records

All 325 were under "Other agronomic traits" with codes stored. The abstract, as supplied, defines SPAD,
canopy temperature, NDVI, stem reserve mobilization (SRM) and its efficiency (SRE), measured under control
and under combined heat and drought stress in 278 advanced breeding lines.

**New class: Stem reserve mobilization** (Physiology), 43 records (SRM 26, SRE_P 17). SPAD_1-3 80 ->
Chlorophyll content (SPAD); CT_1-3 83 -> Canopy temperature; NDVI_1-3 53 -> Vegetation indices.

**Left as the paper's own codes: EWD (33), EWD_P (16), SSI (17), 66 records.** The definitions supplied do
not cover them, and the numeric and _P suffixes on the other codes are the paper's own labels for reading or
treatment and are also undefined here, so each trait line keeps the code exactly as the source wrote it.

## 6. Mishra et al. (2021) Euphytica, high amylose starch - EX_10_1007_S10681_021_02861_5

The atlas held 249 records from supplementary Data S2, all class QTL under "Grain quality", with no trait
and no position. They are not QTL: every one is an IWGSC gene ID on 7A (222) or 7D (27), that is, the
candidate genes inside the paper's QTL intervals. They are now **class CG (candidate gene)**, trait amylose
content, class Starch and amylose content.

**Positions recovered for 245 of 249.** The IDs are written with the RefSeq v1.0 annotation prefix 01G; the
v1.1 prefix is 02G, and 245 resolve in the IWGSC v1.1 high-confidence set with the same locus number. The
check that this is the same locus and not a renumbering: the resolved positions fall where the paper says
its QTL are - 7A 8.79-58.84 Mb against qhams7A.1 at 8.49-39.58 Mb, and 7D 4.29-8.42 Mb against qhams7D.1 at
4.27-7.35 Mb. A wrong mapping would scatter across the chromosome. Graded B, since the position comes from
the gene name and not from the paper. Four genes are in no v1.1 high-confidence set and stay unplaced.

**12 new records, MIS21-001 to MIS21-012**, the main-effect QTL of the paper's Table 1 (supplied in the
workbook), with LOD, variance explained, additive effect and environment. The flanking marker names carry
physical coordinates (C7A.8493170 = 7A:8,493,170), which give each QTL an interval; the paper reports its
own positions in cM and names no assembly for the marker coordinates, so `ref` is RefSeq v1.x and the note
says the interval is the flanking markers' coordinates, not a published physical interval.

## 7. Fradgley et al. (2022) Heredity, doi 10.1038/s41437-022-00503-7 - SX_008, 505 records

Table 1 of the paper names all 38 traits with units and AACC methods. All 505 records now carry a trait:
20 named traits mapped to classes, and 178 records whose trait is one of the paper's own trait-group
principal components (Grp1_PC1 to Grp8_PC17), whose trait line says so and whose class was left alone,
because the workbook does not say which traits each group holds.

New classes needed for the mineral traits, which had no home: **Grain phosphorus (P)**, **Grain potassium
(K)** and **Grain sulphur (S)** (Macronutrient). Calcium, iron, magnesium, manganese, selenium and zinc
already had classes. White-flour and whole-meal measurements of the same element share a class and are told
apart in the trait line.

Also taken from the workbook table, which the first extraction had not used: **the variance explained
(%_SS_explained) for all 505**, which had been blank, plus FDR-P, the F value and the SNP effect for the
342 single-SNP rows, and which analysis (year 1, year 2, meta, or the PC analysis) and method (single-SNP
or haplotype) each association came from. The founder SNP alleles and founder haplotype effects the table
gives per founder line (Alchemy, Brompton, Claire, Hereward, Rialto, Robigus, Soissons, Xi19) are recorded
in the note as present but not stored as atlas fields.

### Left for the owner: 122 associations of this paper are not in the atlas

The workbook table has 723 rows; the atlas holds 505. Of the 218 rows without a record, 96 repeat a
(trait, marker) pair that is kept, which is sound de-duplication of the same association found in year 1,
year 2 and the meta-analysis. The other **122 are associations whose trait and marker appear in no record
at all**. Every one of them is a haplotype association at a `locNNN` pseudo-marker on the consensus genetic
map, with a cM position and no physical position - which is why the extraction dropped them. They are real
published associations and could be added as genetic-map-only records; say the word.

## Checked on the page

152,780 -> 152,792 records; 151 -> 156 trait classes. All seven papers' records carry a trait (893, 351,
456, 285, 325, 261, 505). All five new classes hold records and appear in their sections of the trait menu,
in alphabetical order. No page errors.
