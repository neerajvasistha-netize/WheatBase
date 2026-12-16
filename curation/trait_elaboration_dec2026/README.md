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
