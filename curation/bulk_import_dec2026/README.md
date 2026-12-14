# December 2026 bulk import (owner-supplied extraction workbooks)

Source: 20 Excel workbooks in the owner's folder `WheatBase_Extracted_All_Excel`, produced by
AI-assisted extraction from the supplementary files of published mapping/GWAS papers.

Pipeline
1. `build_import.py` - reads every workbook sheet (`Significant_Loci`, `Loci`, `Reported_Loci`,
   `Related_mapping`), de-duplicates (139,496 rows -> 95,945), maps traits to the atlas DIS list,
   classifies QTL/MTA/QTN/DG, builds records, lifts RefSeq v1.0 <-> v2.1, and writes `build_all.json`.
   Rows dropped: 6,184 invalid chromosome, 77 chromosome contradicting the locus name.
   Result: 89,684 records from 1,031 studies (B 47,108 / C 15,041 / D 27,535; 62,149 placed).
   Study metadata: Crossref where it answered, otherwise the workbooks' own index sheets.
2. `curation/pangenome_anchors_dec2026/relift.py` - positions for the 13 cultivar assemblies
   (all 62,149 placed records).
3. `split_seeds.py` - writes `web/seed_ex01.json` ... `seed_ex34.json` (each under 3.6 MB, whole
   studies kept together), adds them to index.html's seed list, and adds one `PA_` entry per study
   to `seed_ab01.json`.

Traits added to DIS for this import: English grain aphid, Wheat insect pests (group Insect, with a
new "Insect pests" category in TRAIT_TREE), Soil-borne wheat mosaic virus, Root lesion nematode.

Grades: B where the source gave a physical position, C where it was placed from the marker table,
D where no position could be assigned. Nothing was invented; `note` keeps what the source reported.
