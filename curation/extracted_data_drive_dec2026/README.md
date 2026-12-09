# Loci from the owner's extraction workbooks (9 Dec 2026)

Source: Google Drive folder WheatBase_Extracted_Data (neerajvasistha@gmail.com), also in ~/Downloads/WheatBase_Extracted_Data:
19 trait workbooks 01_Kernel_Number ... 20_Genomic_Tools_Diversity_Other (sheets Studies, Published_Loci_and_Stats,
Independent_and_v21_Coords, Source_Tables_Preserved) and the Master_Tracking / Supplementary_Tables checkpoints.
1,914 studies, 17,642 locus rows. The workbooks themselves are not committed (owner's data, ~12 MB).

Pipeline (load.py -> cr*.py -> build.py -> place.py -> pangenome relift.py):
- Studies whose DOI is already in the atlas were skipped (342 locus rows).
- Position, in order: marker/gene positions marked "Verified" in Independent_and_v21_Coords (grade B); v2.1 coordinates in that
  sheet; the published physical interval when an assembly is stated and the interval is not reversed and <=150 Mb (grade C);
  the marker in the atlas marker table (grade C, in silico). Otherwise the record is kept with its chromosome only (grade D).
- Dropped: rows whose locus name carries a chromosome different from the chromosome column (179), exact duplicate rows of the same
  study/locus/position (3,716; one per environment in the sheet).
- Trait: workbook category -> atlas trait; 14_Photosynthesis and 20_Genomic_Tools_Diversity_Other QTL names are read by prefix
  (QPh, QHd, QTkw ...); the rest of 20_ goes to the new trait "Other agronomic traits".
- "Gene" rows (all "Predicted candidate") are entered as MTA with "(predicted candidate gene)" in the note.
- Citations rebuilt from Crossref (DOI from the sheet, or looked up by title where the sheet reference was broken: titlefix.json);
  2 of 661 studies keep the sheet/filename citation.
- LOD, PVE, P value and favourable allele/donor columns are empty in the workbooks, so those fields stay empty.
Result: web/seed_dx01-04.json, 13,394 records (DX-00001...), 5,988 with positions; 661 papers added to the Papers list.
