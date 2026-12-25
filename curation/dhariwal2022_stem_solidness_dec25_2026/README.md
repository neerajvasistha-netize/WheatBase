# Dhariwal, Hiebert and Randhawa (2022): stem solidness QTL (added 25 Dec 2026)

Source: Front. Plant Sci. 13:1035620, doi 10.3389/fpls.2022.1035620 (PDF supplied by the owner). Atlas source id SX_036, paper entry PA_SX_036.

## What was added
- 23 records `DX-DHAR22-01` to `DX-DHAR22-23`, one for each row of main-text Table 1 (Sadash/P2711 DH population: 10 rows; AAC Innova/P2711 DH population: 13 rows; 21 distinct QTL names). Class Stem solidness, grade A. Position is the physical position of the closest SNP as reported on RefSeq v2.1 (bp); RefSeq v1.0 and the 13 cultivar assemblies were lifted with `curation/pangenome_anchors_dec2026/relift.py`. Each note carries population, linkage group, peak and confidence interval in cM, LOD, additive effect, %R2 (whole stem S and internodes), environments and donor allele.
- Records are in `web/seed_nw01.json` (listed in the seed list of `web/index.html`); bundles in `web/fast/` were rebuilt.

## What was corrected
The 128 records of this paper imported earlier from the supplementary file (`web/seed_sx02.json`, ids from SX-04545) had linkage-map positions in cM stored as RefSeq v2.1 Mb. All 128 values lie inside the Table 1 cM interval of the QTL of the same name, so the cM reading is certain. Their physical position was wrong (for example QSst.lrdc-3B at 183.9 "Mb" against about 843.2 Mb). They now carry the chromosome only (grade D, awaiting placement) and the note states the cM value; the physical position of each QTL is in the Table 1 records. 14 of the 128 were labelled Other agronomic traits and are now Stem solidness.

Files: `add_dhariwal2022.py` (run once; refuses to run again), `dhariwal2022_table1_records.csv`, `sx036_position_correction.csv`.

## Not checked
Other sources from the same supplementary-file extraction (ids SX_* and DX_*) may have the same cM-as-Mb problem. Only SX_036 was tested.
