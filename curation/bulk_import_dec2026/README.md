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
3. Split into two kinds of seed file (each under 3.6 MB), both listed in index.html's seed list:
   - `web/seed_ex01.json` ... `seed_ex23.json`: the records, with RefSeq v1.0 and v2.1 positions
     (whole studies kept together);
   - `web/seed_exasm01.json` ... `seed_exasm12.json`: `{id, asm}` overlays carrying the 13 cultivar
     assemblies. The loader's merge branch (used before only for seed_ad64.json) now covers any seed
     whose name contains "asm", so these add assemblies to records already loaded.
   One `PA_` entry per study is added to `seed_ab01.json`.
   Splitting the cultivar positions off keeps the artifact's share of the records as high as the
   256 MiB cap allows: the Claude page falls back to RefSeq v2.1/v1.0 for records whose overlay or
   seed is website-only.

Traits added to DIS for this import: English grain aphid, Wheat insect pests (group Insect, with a
new "Insect pests" category in TRAIT_TREE), Soil-borne wheat mosaic virus, Root lesion nematode.

Grades: B where the source gave a physical position, C where it was placed from the marker table,
D where no position could be assigned. Nothing was invented; `note` keeps what the source reported.
