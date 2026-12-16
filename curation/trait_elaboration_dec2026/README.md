# Elaborating the umbrella trait labels (December 2026)

The atlas filed 69,700 records under umbrella trait classes ("Other agronomic traits",
"Grain quality", "Phenology (trait not stated)", "Yield components (trait not stated)",
"Root system architecture", "Vegetation indices" and ten more). The class alone did not say what
had actually been measured, and in two large papers it was simply wrong. This pass gives every one
of those records the trait its own paper reports, and shows it in the interface.

## What the trait now is

Every record may carry two fields:

* `disease` - the atlas trait class (unchanged in meaning; the trait menu, map and colours use it).
* `trait` - the trait exactly as the source reports it, with `trait_kind`:
  * `named` - a full trait name, taken from the paper, the record's own note, or the paper's own
    definition of its abbreviation.
  * `code` - the paper's own abbreviation, kept verbatim because nothing in the atlas or the paper's
    extracted tables defines it. The interface says so: "FLL (the paper's own abbreviation;
    defined in the source)".

Where a record under an umbrella class carries neither, the interface shows "trait not named in the
source table" rather than letting the class stand as if it were the whole answer. Records under a
specific class (Leaf rust, Spike length, ...) show nothing extra.

## Abbreviation keys read from the source papers

| Source | Read from | Decoded |
|---|---|---|
| Wu et al. 2022, BMC Plant Biol 22:493 (doi 10.1186/s12870-022-03874-5) | the paper's Introduction and Fig. 5 legend | the nine GlutoPeak parameters: PMT peak maximum time; BEM maximum torque; AM torque 15 s before BEM; PM torque 15 s after BEM; A1 area from the start of the test to the first maximum; A2 first maximum to first minimum; A3 first minimum to AM; A4 AM to BEM; A5 BEM to PM. Prefixes 17/19/20 are the paper's environment codes (three seasons at Yuanyang, Henan); `blup` is the BLUP across the three. Which calendar season each prefix denotes is **not** recorded here: the paper labels them E1-E3 and the mapping to 17/19/20 was not established. |
| Ren et al. 2025, Theor Appl Genet (doi 10.1007/s00122-025-04929-5) | the paper's title and the column labels of its Table S3 | SS stem strength; SSE single stem elasticity; LI1/LI2/LI3 the paper's three lodging indices (the formula behind each index is in the paper and is not recorded here). Prefixes 22/23/24 are seasons; BLUE is the across-environment estimate. |
| Guo et al. 2023, Theor Appl Genet 136:250 (doi 10.1007/s00122-023-04494-9) | the paper's abstract, which defines its five traits | SNPS spikelet number per spike; KNPS kernel number per spike. |
| Zhao et al. 2023, Front Plant Sci 13:1098560 | the paper's abstract and Methods | STI stress tolerance index; NC normal conditions; DT drought treatment. |

Nothing else was decoded. An abbreviation was never expanded from another paper's use of the same
letters: the same code means different traits in different studies, so cross-paper expansion would
invent data. 424 distinct codes remain as codes, the largest being AL (879 records, Zahedi 2026,
whose text was not reachable from this session).

## Trait classes corrected

| Records | Was | Now | Why |
|---|---|---|---|
| 5,883 | Grain quality, every locus labelled "Mineral / heavy metal trait" | Stem strength and lodging resistance | the paper measures stem elasticity, stem strength and three lodging indices; the extraction workbook had mis-filed the whole paper |
| 6,186 | Other agronomic traits | Grain quality | GlutoPeak gluten aggregation parameters are a grain-quality measurement |
| 4,284 | Phenology (trait not stated), Grain quality | Pre-harvest sprouting and dormancy | the records' own notes name pre-harvest sprouting |
| 1,316 | Other agronomic traits | Peduncle length (new class) | a named trait with no class of its own |
| 947 | Other agronomic traits | Grain number per spike, Spikelet number per spike | decoded from Guo et al. 2023 |
| 413 | Grain quality, Other agronomic traits | Germination and seedling vigour (new class) | germination rate/index and seedling length assays |
| 405 | Other agronomic traits | Drought stress | stress tolerance index |
| 289 | Other agronomic traits | Grain width | decoded from Zhao et al. 2023 |
| 6 | Tillering and plant architecture | Plant height | the record names plant height |

Each corrected record keeps `_disease_was` so the earlier class stays visible.
Three classes were added to `DIS`: Stem strength and lodging resistance, Peduncle length,
Germination and seedling vigour.

## Result

* 43,440 of the 69,700 umbrella records now carry their own trait (36,876 named, 6,564 as the
  paper's code); the remaining 26,260 say plainly that the source table named no trait.
* "Other agronomic traits" 25,367 -> 15,868 records; trait classes 98 -> 101.
* Records: 153,569, sources: 3,869, unchanged.

## Scripts, in order

1. `harvest.py` - pulls the trait string out of every umbrella record's note and evidence
   (`harvest.tsv`, 69,700 rows).
2. `assign.py` - applies the decoded keys above, cleans the harvested names (drops "P value",
   "model pKWmEB" and other non-traits, strips year and treatment suffixes) and promotes records to
   an existing or new class (`assign.json`).
3. `apply_seeds.py` - writes `trait`, `trait_kind` and the corrected `disease` into the seed files,
   which stay the source of truth, and repairs the note and evidence wording of the two decoded papers.
4. `patch_bundles.py` - puts the same result into `web/fast/` without a full rebuild: core gains an
   interned `rt` column and `fl` bit 4 for a code, corrected records get their new disease index, and
   the det shards take the repaired note and evidence.

`build_core.py` now carries `trait`/`trait_kind` itself, so a future rebuild from the seed files
reproduces this without the patch script.

## Still open

* 26,260 records whose source table named no trait at all; most are bulk PDF extractions
  (`DX_*`, `SX_*`) where the trait column was dropped at extraction. Re-reading those papers is the
  only fix.
* 424 abbreviations that only their own paper defines, 879 of them from one 2026 paper.
* The umbrella classes that remain ("Other agronomic traits", 15,868) are still broad; splitting
  them further needs the traits above to be read from the papers, not guessed.

## Trait vocabulary extended (December 2026)

35 trait classes and 5 sections were added on the owner's request, and every section's traits are
now held in alphabetical order in `DIS`.

New sections, with their traits:

* **Pigmentation** - anthocyanin pigmentation of coleoptile, culm and auricle; black glume and grain
  pigmentation; blue aleurone; purple pericarp; red grain colour; yellow pigment content; and
  "Grain colour and pigments", moved here out of Quality.
* **Use efficiency** - nitrogen, phosphorus, potassium, radiation and water use efficiency, and
  "Nutrient use efficiency", moved here out of Abiotic.
* **Physiology** - biological nitrification inhibition; photosynthesis and gas exchange.
* **Biotechnology** - herbicide resistance; tissue culture response and totipotency; transformation
  response; transgenic event.
* **Hybridization** - apomixis; barnase-barstar hybridisation system; female sterility; hybrid
  necrosis; male sterility and cytoplasmic male sterility; restorer of fertility;
  self-incompatibility.

Added to existing sections: Hessian fly, wheat blossom midge and wheat stem sawfly (Insect); stem
solidness (Agronomic); dough rheology, falling number and alpha-amylase activity, gluten strength
and content, grain hardness, sedimentation value, starch and amylose content, and test weight
(Quality).

1,961 records moved into the new classes out of the umbrella ones, by matching the trait each record
already carried: 1,434 nitrogen use efficiency, 187 yellow pigment content, 164 test weight, 49
sedimentation value, 48 gluten strength, 36 grain hardness, 26 starch and amylose, 5 hybrid
necrosis, 4 dough rheology, 3 red grain colour, 2 each male sterility and phosphorus use efficiency,
1 falling number. Each keeps `_disease_was`.

Two matches were rejected after checking: "carotenoid reflectance index" and the other remote-sensing
indices are vegetation indices, not grain yellow pigment, so 4,707 such records were left under
Vegetation indices; and dough rheology now matches only the instruments (farinograph, alveograph,
mixograph, extensograph), not the phrase "dough strength", which had pulled in a glutenin-allele
record.

25 of the new classes hold no record yet. They are deliberately in the vocabulary so loci can be
filed under them: the record form offers all 139, while the trait menu and the genetic tools' trait
pickers list only classes that have records, since ticking an empty class would return nothing.
Two colours that identified two classes each were separated (Exserohilum spike blight from Leaf rust,
a clash that predates this pass, and nitrogen from nutrient use efficiency).

## Zahedi et al. (2026): abbreviation key applied (December 2026)

doi 10.1038/s41598-026-68046-z, 8,328 records, the largest unresolved paper on the worklist. The
owner read the paper and supplied its key: DHE days to heading, SPAD chlorophyll determination,
LR leaf rolling, PH plant height, SCN spikelet compactness, AL awn length.

The key exposed a wrong trait class. **813 records had been filed under Leaf rust**, a biotrophic
disease, because the extraction expanded the paper's LR column to "leaf rust resistance". In this
paper LR is leaf rolling, a drought response, and the paper scores no rust at all. Those 813 records
were appearing in leaf rust totals, in the disease map and in any leaf rust meta-QTL or meta-GWAS
run. They now sit under a new class, Leaf rolling, and their notes say what the column was and what
the extraction had made of it. Leaf rust fell from 2,911 records to 2,098.

5,346 records changed class in all:

| Records | Code | Was | Now |
|---|---|---|---|
| 1,973 | SCN | Drought stress | Spike compactness and density |
| 1,386 | AL | Drought stress | Awn traits |
| 879 | AL | Grain quality | Awn traits |
| 813 | LR | Leaf rust | Leaf rolling (new class) |
| 241 | SPAD | Drought stress, Grain yield | Chlorophyll content (SPAD) (new class) |
| 38 | Awn-L | Drought stress | Awn traits |
| 16 | DHE, PH | Drought stress | Days to heading, Plant height |

A trait measured under drought is a trait, not a drought-tolerance locus, so the records filed as
"Drought stress" moved to the trait each actually reports; the paper's genuine drought indices stay
there (1,203 records).

8,326 of the 8,328 records now carry a trait. Ten codes the key does not cover are shown verbatim
as the paper's own abbreviation and were not guessed: GN (1,159), LW (480), SPS (250), TGW (191),
GPS (102), SL (97), CT-GF (87), CT-gf-mean (76), GY (69), CT-Veg (61). SPS, TGW, GPS, SL, GY and
the CT codes keep the classes the extraction had already given them.

The source carries no race or pathotype, so nothing had to be withdrawn there when the rust records
left.

Two classes added for this key: Leaf rolling (Agronomic) and Chlorophyll content (SPAD) (Physiology).
Trait classes now 141.

## Aili Li et al. (2022): abbreviation key applied (December 2026)

Molecular Plant 15:504-519, doi 10.1016/j.molp.2022.01.004, 1,600 records. The owner supplied the
key: PH plant height, HD heading date, GL grain length, SL spike length, MD maturation date.

All five were already in the right class: the extraction had expanded them from this paper's
Table S15 when the records were made, so no class changed. What the key adds is the trait itself on
each record, which was blank for 1,508 of the 1,600; every record of this paper now carries one,
PH, HD, GL, SL and MD from the owner's key and GW, TGW and SPS, which the extraction had already
spelled out, from the table's own wording.

The key does not cover the three codes that actually leave this paper unresolved, all of them under
"Other agronomic traits": **SN (154 records), GT (115), ET (105)**. They are shown verbatim as the
paper's own abbreviation and were not guessed. In a paper on plant architecture and grain yield each
has an obvious-looking reading - spike number, grain thickness, effective tillers - and that is
exactly why none was applied: these three need the article's own definition.

## Yang et al. (2023): one trait, and the same gene list imported twice (December 2026)

Euphytica, doi 10.1007/s10681-023-03168-3, "Characterization of a QTL on 7B for tiller number at the
seedling stage in wheat landrace Yanda 1817". The owner confirmed that every locus of this paper is
tiller number; the paper's own title says the same.

The atlas held 554 records for it, in two wrong classes: 277 under "Spike and grain traits (trait
not stated)" and 277 under "Drought stress". Comparing them on gene name, chromosome and position
showed the two sets to be identical, key for key: the extraction had imported the same 277 genes of
the 7B interval twice and labelled each copy differently. Neither label is the paper's trait.

Done: the 277 duplicates dropped under the standing rule on duplicate rows of the same reference;
the remaining 277 moved to a new class, Tiller number, with the trait recorded as "Tiller number at
the seedling stage" and a note saying what the two labels had been. Records 153,569 to 153,292.
Trait classes 142.

Open, for the owner to decide: these 277 records are `TraesCS7B02G*` gene identifiers spanning
7B 436-568 Mb, each marked "exonic", from a pre-filtered table with no per-row LOD or P value. They
are the genes, or the exonic variants, of one QTL interval, yet each is stored as a separate MTA,
which reads as 277 marker-trait associations where the paper reports one QTL. Reclassifying them as
candidate genes (`CG`) of a single locus would describe the paper better, but it is an interpretation
of what the supplementary table lists, so it was not done unasked. 117 of the gene names occur more
than once, at different positions, which fits several exonic variants per gene.

## Li et al. (2019) Annals of Botany: key read from the paper (December 2026)

Annals of Botany 124:993-1006, doi 10.1093/aob/mcz041, 963 records, the second paper on the
worklist. The owner sent the PDF; its Table 1 footnote defines all seven codes, so the key is the
paper's own:

RDB root depth at booting stage; RDG root depth at mid-grain fill stage; RDWB root dry weight at
booting stage; RDWG root dry weight at mid-grain fill stage; PH plant height; YPP yield per plant;
CT canopy temperature.

All 963 records sat under "Other agronomic traits". They now sit in four classes: Plant height
(351), Grain yield (262, from YPP), Root system architecture (252, from RDB, RDG, RDWB and RDWG)
and Canopy temperature (98), a class added for this key under Physiology. Trait classes 143.
"Other agronomic traits" 15,797 to 14,834.

Open, for the owner to decide: the 963 records are the paper's two analyses of the same panel,
870 named `GLM-*` and 93 named `MLM-*`, which is the paper's own count for each model
(Supplementary Tables S2 and S3). **58 peak markers appear twice, once from each model, for the same
trait** - the same locus entered the atlas as two records. The paper treats the mixed linear model as
the conservative result and the general linear model as the one with more false positives but fewer
false negatives, and reports both, so neither copy is wrong; but as atlas records they are
same-study repeats of one locus. The region views already collapse them, since those dedup on study
and marker, while counts and the records table still show both. Dropping the GLM copy of those 58,
or marking the GLM set at a lower grade, both need the owner's word.

## Shi et al. (2024) The Crop Journal: key applied in part (December 2026)

The Crop Journal 12(1):222-231, doi 10.1016/j.cj.2023.10.014, "Genome-wide association study of
seedling nitrogen-use efficiency-associated traits in common wheat", 364 records, all of which sat
under "Root system architecture" whatever they measured.

The owner supplied the paper's measurement list: PH plant height, RL root length, LL leaf length,
LW leaf width, RN number of roots, RFW root fresh weight, SFW seedling (stem and leaf) fresh weight,
RDW root dry weight, SDW seedling dry weight.

Every code in the paper's Table S4 carries a trailing R that the key does not define (PHR, RLR, LLR,
LWR, RFWR, RDWR, SFWR, SDWR, and four others). **What the R expresses was not established and is not
recorded.** Another wheat NUE paper, Zhang et al. 2024 (BMC Genomics 25:7), defines its codes as the
ratio of the trait under low nitrogen to the trait under high nitrogen, PHR among them, but that is
a different study and this paper treated its panel with nitrogen and chlorate rather than two
nitrogen levels, so the convention was not carried across. Each record's note says the base trait
came from the owner's key and that the suffix is uninterpreted.

134 records took a trait and, where it fitted, a new class: Leaf morphology (52, from LLR and LWR),
Root system architecture (61, from RLR, RFWR and RDWR, unchanged), Seedling biomass (18, from SFWR
and SDWR) and Plant height (3). Leaf morphology and Seedling biomass are new classes under
Agronomic. Trait classes 145.

Still unresolved, 230 records, shown verbatim as the paper's own abbreviations: **PDWR (207), PFWR
(12), RSRR (10), CIR (1)**. PDWR alone is more than half this paper's records. Each has a reading
that looks obvious in a nitrogen study - plant dry weight, plant fresh weight, root-to-shoot ratio,
a comprehensive index - and none is in the owner's key, so none was applied.

### Li et al. (2019): checked against the owner's annotated Tables S2 and S3

The owner sent both supplementary tables with the trait spelled out in a last column, one row per
SAL (`li2019_owner_annotation.csv`). Checking the atlas against them, row by row:

* All 963 SALs match an atlas record, one to one, with none left over on either side.
* **All 963 peak SNPs match the stored marker**, and all 963 R2 values agree with the stored PVE.
* Per-code counts match the paper's own Results text exactly: GLM 326 PH, 246 YPP, 82 CT, 28 RDB,
  41 RDG, 45 RDWB, 102 RDWG (870); MLM 25, 16, 16, 15, 6, 10, 5 (93).
* No record's class disagreed with the code, so the classes set from the Table 1 footnote stand.

**42 rows of the annotation disagree with the code in their own row**, and the atlas follows the
code, which is the paper's own column: 41 `GLM-RDG-*` rows are written "root depth at booting stage"
although RDG is root depth at mid-grain fill (the 6 `MLM-RDG-*` rows are written correctly, so this
looks like a fill-down over the GLM block), and one `RDWB` row is written "root depth at mid-grain
fill stage" where RDWB is root dry weight at booting. Nothing in the atlas was changed for these.

What the tables did add: **the Interval (bp) column, which the atlas had been discarding.** All 963
records held only a peak position; each now carries the paper's own LD-based candidate region
(median width 1.00 Mb, range 0.74 to 38.03 Mb), so they are intervals rather than points in the
region views and meta-analyses. Every peak falls inside its own interval. Meta-GWAS still returns
1,632 regions.

## Merrick et al. (2022) Frontiers in Plant Science: resolved from the paper and its data sheets

Front Plant Sci 12:772907, doi 10.3389/fpls.2021.772907, "Comparison of Single-Trait and Multi-Trait
Genome-Wide Association Models and Inclusion of Correlated Traits in the Dissection of the Genetic
Architecture of a Complex Trait in a Breeding Program", 266 records, all of which had been filed
under "Other agronomic traits".

None of the four values the extraction had stored as the trait was a trait: 103 read `P.value`, the
column header of Data_Sheet_2 sheet ST-FDR; 73 `COM` and 72 `FULL`, two of the paper's multi-trait
F-tests; and only 16 `EM` and 2 `CL` pointed at anything real. The owner sent the paper and both
data sheets, which settle every row.

**ST-FDR, 103 records: seedling emergence from deep sowing.** That sheet has no trait column because
seedling emergence is its only trait - the paper's single-trait GWAS target. Its Covariate column
holds none, Coleoptile, Rht or Rht_Coleoptile, matching the Table 5 footnote (N none; R reduced
height alleles; C BLUPs for coleoptile length; B both), and those are covariates, not traits. None
of the paper's three coleoptile-length markers (S1A_14084576, S6A_543395015, S2A_765677087) occurs
in the sheet, which confirms it is emergence alone.

**MT-BON, 163 records: the multi-trait model over seedling emergence and coleoptile length.** Its
Trait column holds the test, not the trait, and the paper's Methods define them: FULL is the
full-model F-test, the marker genotype and its interaction against a null model, finding loci with
common and with interaction effects; COM is the common genetic effect, the genetic model against a
null model; EM and CL are the two traits' own sides of that model. Each record now says which test
it is and over which pair of traits.

Classes: Germination and seedling vigour 264, Coleoptile length 2. All 266 records carry a trait,
and every note carries the covariate key so those letters cannot be read as traits again.

Not imported: four markers of ST-FDR (SUN_30130492, SUN_30130534, SUN_30130578, SUN_84017696, six
rows) sit on chromosome "UN" with no genomic position, so they have no place in a physical atlas.

### Merrick et al. (2022): the four unanchored markers added

At the owner's request the four ST-FDR markers with no chromosomal position are now held as
chromosome-only records (SX-060001 to SX-060004: SUN_30130492, SUN_30130534, SUN_30130578,
SUN_84017696). Each carries chromosome UN, no position, grade D, the trait "Seedling emergence from
deep sowing", its best P value and R2, and a note listing every model-by-year-by-covariate
combination in which it was significant, with the reported bp on chrUn. This is the same shape as
the paper's other 266 records, which are all chromosome-only too, and the atlas already held 12
records on UN from other papers. The paper's single-trait side is now complete at its own stated
count of 107 markers.

## Shi et al. (2025) Plants: a nickel paper filed as heat stress, and imported twice

Plants 14:1262, doi 10.3390/plants14081262, "Unveiling Novel Genetic Loci and Superior Alleles for
Nickel Accumulation in Wheat via Genome-Wide Association Study". The owner flagged it: Ni is nickel.

The atlas held **686 records for it, which are the same 343 loci imported twice** - identical on
name, marker, chromosome, position, PVE and statistic, 343 keys present in both copies and none in
only one. One copy was labelled "Agronomic / complex trait" and filed under Other agronomic traits;
the other was labelled "Heat stress tolerance" and filed under **Heat stress**. The paper measures
neither: its subject is Ni accumulation in wheat grains, studied because soil Ni pollution reaches
people through the food chain.

Done: the duplicate 343 dropped under the standing rule on duplicate rows of the same reference; the
remaining 343 moved to Grain nickel (Ni), a class the atlas already had, with the trait recorded as
"Grain nickel accumulation (Ni)" and a note saying what both labels had been. Heat stress falls from
2,185 records to 1,842. Records 153,296 to 152,953.

While removing them, 4,459 entries in the cultivar-assembly shards still pointed at the dropped
records; those are gone too, and no entry in any bundle now points at a record that is not there.

## Ahmed et al. (2023) Frontiers in Genetics: trait rebuilt from the table's block structure

Front Genet 13:1008024, doi 10.3389/fgene.2022.1008024, 493 records. 469 of them had `P.value` as
their trait - the same column-header mistake as Merrick et al. - and only 24 carried a real name.

Those 24 turned out to be the key. Each of the paper's three tables (Table_2, Table_3, Table_4) has
**exactly eight rows with a trait name, in the same order in all three**, and that order is the
owner's key for the paper: GL grain length, GW grain width, GD grain diameter, GR grain roundness,
GC grain circumference, GSA grain surface area, TGW thousand-grain weight, GYP grain yield per
plant. The source table names the trait once, on the first row of each block, and leaves the cell
blank below it, so the extraction fell back to the column header for every other row.

Forward-filling the trait within each table from the last named row assigns all 493 records, with
every block contiguous and all eight traits present in each table. Classes: Grain area and shape
238 (GD, GR, GC, GSA), Grain length 91, Thousand grain weight 70, Grain width 52, Grain yield 42.
Four records had also been mis-classed outright, grain circumference under Grain quality and grain
surface area under Other agronomic traits.

## Peng et al. (2018) Frontiers in Plant Science: the amino acid was in the notes all along

Front Plant Sci 9:1196, doi 10.3389/fpls.2018.01196, "Genome-Wide Association Studies of Free Amino
Acid Levels by Six Multi-Locus Models in Bread Wheat", 332 records, all filed under Grain quality
with no trait.

Every one of the 332 notes already named its metabolite, so nothing had to be inferred: 20 free
amino acids and related amines (Tyramine 41, Serotonin 30, Arginine 30, Tyrosine 28, Asparagine 23,
Lysine 21, and so on), detected by seven models (pKWmEB 117, ISIS EM-BLASSO 92, mrMLM 45,
FASTmrEMMA 38, pLARmEB 28, FASTmrMLM 8, MLM 4). Each record now reads, for example, "Free amino
acid level: Aspartic acid (metabolite mr1327)", under a new class, Free amino acid content
(Quality). Trait classes 147.

**Nothing was dropped here.** 61 groups of records share a locus, which looks like redundancy, but
they are 27 positions each associated with more than one amino acid - pleiotropy the paper reports,
not repeats. Matching on locus, amino acid and model together gives zero duplicates.

## Chou et al. (2022) BMC Plant Biology: seven grain-image traits named from the workbook

BMC Plant Biol, doi 10.1186/s12870-022-03844-x, 451 records, all filed under Grain quality with only
the paper's codes (ColorChannel1-3, GrainLength_mm, GrainWidth_mm, Area_mm2, Perimeter_mm).

The owner sent the paper's supplementary workbooks. Table S7 holds one sheet per trait, each sheet
named for it and each row carrying the code in a Trait column: S7.1 Grain Length, S7.2 Surface Area,
S7.3 Perimeter, S7.4 Grain Width, S7.5 to S7.7 Color Channel 1, 2 and 3. Table S6.1 gives two years
of phenotype data for the same seven grain-image traits.

The sheets' row counts are 81, 19, 76, 4, 109, 117 and 45, which total 451 and match the atlas
record for record, trait by trait, after the names were applied:

| Records | Trait | Class |
|---|---|---|
| 117 | Grain colour channel 2 | Grain colour and pigments |
| 109 | Grain colour channel 1 | Grain colour and pigments |
| 81 | Grain length (mm) | Grain length |
| 76 | Grain perimeter (mm) | Grain area and shape |
| 45 | Grain colour channel 3 | Grain colour and pigments |
| 19 | Grain surface area (mm2) | Grain area and shape |
| 4 | Grain width (mm) | Grain width |

What the three colour channels measure is not restated beyond the paper's own wording, which names
them only as Color Channel 1, 2 and 3.

## Koua et al. (2023) The Plant Genome: all fourteen codes from the paper's own footnotes

The Plant Genome 17:e20394, doi 10.1002/tpg2.20394, "Genome-wide dissection and haplotype analysis
identified candidate loci for nitrogen use efficiency under drought conditions in winter wheat",
442 records, all filed under Nutrient use efficiency with only the supplementary column names.

The paper defines every abbreviation in the footnotes of its Tables 1 and 2, so nothing was
inferred: NAB nitrogen in aboveground plant biomass; NGr N content in grain; NHI nitrogen harvest
index; NLf N content in leaves at anthesis; NRE nitrogen remobilization efficiency; NSt N content
in straw; NUEBio nitrogen use efficiency for biomass production; NUEGr nitrogen use efficiency for
grain yield production; NUpE nitrogen uptake efficiency; NUtE nitrogen utilization efficiency;
PBW plant biomass weight; SDW shoot dry weight; SPAD chlorophyll content; YII effective
photochemical quantum yield of PS II; GY grain yield. The supplementary column names are the
German-influenced forms of the same traits, which is why they had looked opaque: Biomasse is plant
biomass weight, StrohN is straw nitrogen (Stroh, straw), GrainN, LeafN, Seedyield and ShootDryMater
likewise.

| Records | Class |
|---|---|
| 151 | Photosynthesis and gas exchange (YII) |
| 133 | Nitrogen use efficiency (NRE, NUpE, NUtE, NHI, NUEBio, NUEGr) |
| 86 | Nitrogen content (NAB, NGr, NLf, NSt) - new class, under Macronutrient |
| 42 | Biomass and straw yield (PBW, SDW) |
| 18 | Chlorophyll content (SPAD) |
| 12 | Grain yield (GY) |

Nitrogen content is a new class because nitrogen concentration in grain, leaf, straw or whole
biomass is a content trait, not an efficiency, and filing it with the efficiency ratios would have
conflated the two. Trait classes 148. No duplicates: no two records of this paper share a trait and
a locus.

## Valente et al. (2023) Microorganisms: a PGPR interaction paper, imported twice

Microorganisms 11:1615, doi 10.3390/microorganisms11061615, "Symbiotic Variations among Wheat
Genotypes and Detection of Quantitative Trait Loci for Molecular Interaction with Auxin-Producing
Azospirillum PGPR". The atlas held **324 records, which are the same 162 rows imported twice**: one
copy from extraction batch 3, labelled a root architecture trait, and one from batch 7, labelled a
mineral or heavy-metal trait. The paper measures neither.

Its Table 3 lists the 22 regions with the PGPR trait each concerns, and each atlas record's locus
name is that table's region number, so the assignment is exact: 77 records for ppdC expression in
Azospirillum baldaniorum Sp245 on wheat roots, 14 for the ppdC induction rate and 71 for regions
Table 3 marks as both. No region reached significance for root colonisation, which the paper states,
so no record carries it. New class: Plant-microbe interaction (PGPR), under Physiology.

The batch-7 copy was dropped. **The 162 kept records cannot be told apart within a region**: the
extraction kept only the region number, not the individual markers, so region 19's 61 records are
identical in the atlas though they stand for 61 distinct markers in Table S5. An earlier pass here
would have collapsed them to 22 region records; that was reverted, because losing the marker count
is a worse error than keeping indistinguishable rows.

## Song et al. (2023) Frontiers in Plant Science: crease depth, filed as a mineral trait

Front Plant Sci 14:1203253, doi 10.3389/fpls.2023.1203253, "Genome wide association and haplotype
analyses for the crease depth trait in bread wheat". All 298 records were labelled "Mineral / heavy
metal trait" under Grain quality - the third paper found with that label from the bulk batches, after
Ren et al. (2025) and Valente et al. (2023). Crease depth is this paper's only trait; all 298 now
read "Crease depth (CD)" under Grain area and shape. No duplicates.

## Yu et al. (2021) Agronomy: the owner's key covers 208 of 445 records

Agronomy 11:2519, doi 10.3390/agronomy11122519. The owner supplied the key for 15 codes: FPC flour
protein content, GCD grain Cd concentration, GCO grain Co concentration, GMO grain Mo concentration,
HDI hardness index, KD kernel diameter, and the mixograph midline parameters MLI, MLS, MLT, MPI,
MPT, MRS, MRT, MTW and MTXW, with environments HY13 Hays KS 2013, BS14 Bushland TX 2014, ET14 Etter
TX 2014 and MET-ADD the multi-environment additive-effect analysis.

Those 15 cover 208 records: Dough rheology 160 (the nine mixograph parameters), Grain protein
content 22, Grain hardness 11, Grain area and shape 10 (kernel diameter), Grain cadmium (Cd) 3,
Grain cobalt (Co) 1, Grain molybdenum (Mo) 1. Grain cadmium and Grain cobalt are new classes.

**19 codes covering 237 records are not in the key and were not guessed**: SKW (23), MTI (21),
MTXI (21), MLV (18), MMST (18), MPV (18), MPW (17), MTXV (16), MTV (15), MRI (14), MRW (13),
WAB (13), MTS (10), MLW (7), MRV (6), GRB (3), GSR (2), GLI (1), MTXS (1). Most follow the same
midline naming as the key's mixograph codes, and the pattern makes a reading of each look obvious,
which is exactly why none was applied without the paper's own definition.

## Liu et al. (2026) Plant Cell Reports: SL is shoot length, not spike length

doi 10.1007/s00299-026-04014-1, "Multi-environment genome-wide association study reveals genetic
loci associated with drought tolerance during wheat germination", 337 records.

The owner supplied the paper's key: GP germination potential (seeds germinated within 3 days over
seeds tested), GR germination rate (within 7 days), SL shoot length, RL root length, RN root number
and CL coleoptile length, each measured on the seventh day after germination, with DRC the drought
resistance coefficient the paper uses to compare environments.

It caught a misreading. **49 records of `SL-DRC` had been filed under Spike length** - in a paper
whose traits are all measured on seven-day-old seedlings, where SL is shoot length. They now sit
under Germination and seedling vigour.

| Records | Code | Class |
|---|---|---|
| 79 | RN-DRC root number | Root system architecture |
| 49 | GR-DRC germination rate | Germination and seedling vigour |
| 49 | SL-DRC shoot length (was Spike length) | Germination and seedling vigour |
| 43 | RL-DRC root length | Root system architecture |
| 26 | CL-DRC coleoptile length | Coleoptile length |
| 10 | GP-DRC germination potential | Germination and seedling vigour |

**81 records carry the code `D`, which the key does not cover**, and it is shown verbatim as the
paper's own abbreviation. The six DRC traits account for 256 of the 337 records and `D` for the
other 81, so it is a seventh column of that supplementary sheet rather than a variant of the six.

## Abdi et al. (2023) Scientific Reports: the Data sheet named its traits, the method sheets did not

Sci Rep 13, doi 10.1038/s41598-023-36134-z, "Identification of novel putative alleles related to
important agronomic traits of wheat using robust strategies in GWAS", 507 records.

The owner supplied the paper's trait-description table, which gives five traits with their units:
spike weight (g), grain number, grain yield (g/plant), thousand kernel weight (g) and spike
internode length (cm). The workbook has six sheets, and they divide cleanly:

* **Data, 318 records.** Each row names its trait, in two passes through the five traits (the
  paper's two water regimes, well-watered and rain-fed). All 318 are now named: Spike internode
  length 115 (to Spike compactness and density), Thousand kernel weight 76, Grain number 60, Spike
  weight 37, Grain yield per plant 30.
* **Classic, Grid, Hubert, Locanrore and Proj, 189 records.** These are the paper's robust-GWAS
  method sheets, and every row of them had `P.value` as its trait - the column header again, as in
  Merrick et al. (2022) and Ahmed et al. (2023). Unlike Ahmed's, these sheets carry no trait name on
  any row, so there is no block to forward-fill from: the 189 now carry no trait and their notes say
  the sheet's trait column was not captured and which five traits the paper measures.

Finishing this paper needs the trait column of those five method sheets in
`41598_2023_36134_MOESM3_ESM.xlsx`.
