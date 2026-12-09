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
- Dropped: rows whose locus name carries a chromosome different from the chromosome column (184; also catches names like 7Da), duplicate rows of the same reference
  (same DOI) and locus/position/marker (3,719; mostly one row per environment). The same locus reported by different
  references is kept (one record per reference). Two PDFs of one paper (Liao et al. 2008) were merged into one source.
- Trait: workbook category -> atlas trait; 14_Photosynthesis and 20_Genomic_Tools_Diversity_Other QTL names are read by prefix
  (QPh, QHd, QTkw ...); the rest of 20_ goes to the new trait "Other agronomic traits".
- "Gene" rows (all "Predicted candidate") are entered as MTA with "(predicted candidate gene)" in the note.
- Citations rebuilt from Crossref (DOI from the sheet, or looked up by title where the sheet reference was broken: titlefix.json);
  2 of 661 studies keep the sheet/filename citation.
- LOD, PVE, P value and favourable allele/donor columns are empty in the workbooks, so those fields stay empty.
Result: web/seed_dx01-04.json, 13,386 records (DX-00001...), with positions where available; 660 papers added to the Papers list.

## Country and genotype (9 Dec 2026)
WheatBase_Genotypes_and_Countries.xlsx (owner-supplied, sheet Genotypes_and_Countries, 1,914 studies): "Research Conducted Country &
Location" -> sources.country and "Genotype(s) Responsible for Desirable Trait / Panel & Size" -> sources.donor in web/seed_fields.json,
copied exactly as written, for the 660 DX sources (by Study_ID) and 2 existing atlas sources (by DOI), only where empty.
Updated the same day from the owner's corrected WheatBase_Genotypes_and_Countries_1.xlsx (replaces the first file's values; country now
only where the sheet gives one, 'None' treated as empty).
Genotype column shortened at the owner's request (9 Dec 2026): each sheet sentence was read and reduced to the genotype/cross names and
population or panel size that the sentence itself states (e.g. "Hanxuan 10 × Lumai 14, 150 DH lines", "207 accessions"); nothing was
added that the sentence does not contain. Sentences that name no study material were left empty (60 of 647). Mapping in genotype_short/.
Desirable-allele genotypes (9 Dec 2026): WheatBase_Desirable_Allele_Genotypes.xlsx (owner's Gemini run; 1,303 loci with a genotype).
Matched by DOI -> Study_ID, locus name and chromosome to 661 DX records and written as record-level donor in seed_fields.json
(overrides the study-level cross/panel). Rejected: 277 non-names ("the", numbers) and 71 genotypes that are not one of the stated
parents of the cross (abbreviations such as YM12 = Yangmai 12 accepted). Map in genotype_short/desirable_allele_by_record.json.
