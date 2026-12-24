# Replacement of 15 text-mined junk records (24 Dec 2026)

## What was wrong
Fifteen records in the atlas were named by a single cut English word (for example "ure", "loci",
"mosomes", "linkage") from text mining of 13 papers. They were not loci. The owner reviewed a workbook of
replacement loci taken from the papers and asked for the junk records to be corrected.

## What was done
- Removed the 15 junk records (listed in `deleted` of `web/seed_ex24.json`):
  EXB081790, EXB080513, EXB072925, EXB076878, EXB063714, EXB079979, EXB079978, EXB074266,
  EXB074268, EXB084523, EXB079961, EXB080871, EXB075281, EXB083366, EXB063713.
- Added 553 records, ids EXB089685 to EXB090237, from the reviewed workbook
  (`WheatBase_13_papers_replacement_loci_review.xlsx`, sheet "Proposed loci"; rows in `proposed_rows.json`).
- Rebuilt by `build.py` (re-runnable, `--dry` available). It writes `web/seed_ex24.json`, edits the paper list in
  `web/seed_ab01.json` and the trait lists in `web/index.html`, and lists the new seed file in index.html.
- Fast bundles in `web/fast/` rebuilt from the seed files (see `curation/fastload_dec2026/README.md`).

## Records per paper
| Paper | Records | Notes |
|---|---|---|
| Qi et al. 2001 TAG 103:998-1006 | 1 | Ms3 (male sterility) |
| Dakouri et al. 2010 TAG 121:373-384 | 1 | Lr34 |
| Steadham et al. 2021 TAG 134:2671-2686 | 2 | Lr57 3.9-5.6 Mb, Yr40 7.1-9.5 Mb on 5D, grade C |
| Che et al. 2026 Plants 15(16):2470 | 1 | ds, spike density; placed on RefSeq v2.1 2B:769.823-770.323 Mb from Table S1 (supplement supplied 24 Dec), grade C |
| Yao et al. 2009 Genetica 137:67-75 | 25 | one record per QTL row |
| Yuan et al. 2012 Euphytica 188:387-395 | 34 | one record per QTL row |
| Sardouie-Nasab et al. 2013 Mol Biol Rep 40:4661-4671 | 31 | |
| Cui et al. 2012 Euphytica 186:177-192 | 190 | seven spike traits, two RIL populations |
| Neumann et al. 2011 Mol Breed 27:37-58 | 189 | association mapping, 20 traits |
| Jordan et al. 2018 Plant J 95:1039-1054 | 79 | recombination-rate QTL (NAM) |

Three papers (Wang et al. 2024 BMC Plant Biol 24:306; Simkova et al. 2011 BioMed Res Int 2011:302543;
Cyplik et al. 2023 Agriculture 13:850) contribute no loci: their junk record was removed and a paper entry
with status "No positions available" was added.

All 13 DOIs were checked against Crossref (all resolve, none retracted, no notices). The 10 source entries
carry a corrected citation, DOI link and print year.

## Positions
All new records are on RefSeq v1.0 with `asm {}`, except Che 2026 (below). Grade D (chromosome only, awaiting in silico
placement) for 550 records. The two Steadham records are grade C: the paper's Mb intervals are on the
TA5602 5Mg translocation-line map aligned to Chinese Spring 5D (IWGSC `TraesCS5D02G` IDs), placed on
RefSeq v1.0 5D with an explanatory note. The Che 2026 record (ds) is grade C on RefSeq v2.1, the assembly the paper used: Table S1 of its supplement lists the 11 genes of the 864.819 kb interval, and their v2.1 gene models span 2B:769,823,030-770,322,840 bp. Positions on RefSeq v1.0 and the 13 cultivars were converted through anchor genes. Experiment location (`locx`) reuses the junk record's location;
Qi 2001 uses the first-author affiliation (Kansas State University, Manhattan), marked as affiliation.

## Trait classes
Mapped to existing classes where one fits (biomass to "Biomass and straw yield", Neumann Pr to "Grain
protein content"). Twelve new classes, each naming one trait:
Male sterility (Hybridization); Fertile tiller number (Agronomic); Flag leaf potassium (K+)
concentration (Macronutrient); Flag leaf sodium (Na+) concentration (Abiotic); Filled grain number per
spike (Grain); First internode length (Agronomic); Basal sterile spikelet number, Top sterile spikelet
number, Spike index (Spike); Total crossover number, Pericentromeric crossover number, Distal crossover
number (new section "Recombination", shown in the trait menu as "Recombination and meiosis").

## Checks (headless, bundles on)
159,551 records (159,013 minus 15 plus 553); none of the 15 junk ids present; 553 new ids present;
all classes in DIS (436); the 12 new classes and the new menu group appear in the trait menu; Meta-QTL
run completes with no page errors.

## Left for the owner
- Che 2026: the paper prints no coordinates for the flanking markers ID2B2796 and ID2B7615. The record is the span of the 11 interval genes (499.8 kb, the certain part of the 864.819 kb interval). Exact marker positions need an in silico PCR of the Table S5 primers on RefSeq v2.1, which needs the v2.1 2B sequence.
- Whether to record the previously mapped genes listed by Simkova 2011, and how to record Cyplik's 67 interactions.
- Whether recombination-rate QTL (Jordan 2018) belong in the atlas; they are currently under the new group.
- Class choices: "Fertile tiller number" is a new class although "Productive tiller number" exists; biomass and protein mapping above.

## Website-only files
`web/seed_ex24.json` (and all other `web/seed_*.json`) and `web/fast/asmc_*` are not published to the Claude artifact (size cap).
