# Abiotic stress and other trait loci (8 Dec 2026)

Source: owner-supplied workbooks (Archive.zip: Wheat_mapping_MASTER*, Wheat_mapping_*_sources_*, Hussain2026 supplement; and
Wheat_Abiotic_PDF_Mapping_* batch workbooks). `parse.py` reads every structured locus sheet (union across workbook versions,
largest copy of each sheet), `build.py` normalises them into atlas records (`web/seed_ab01-08.json`, ids AB-00001...).

- Trait (the atlas "disease" field) = the stress of the study (Drought, Heat, Salinity, Cold and frost, Aluminium toxicity,
  Waterlogging, Cadmium accumulation); non-stress studies by trait group (Phenology, Plant height, Yield and yield components,
  Grain quality, Pre-harvest sprouting and dormancy, Water-soluble carbohydrates, Vegetation indices, Root system architecture).
- Positions: physical positions as reported (RefSeq v1.0 unless the study used v2.1: Amalova 2026 Agriculture, Fu 2024, Wang 2026,
  Yu 2025; Pu 2026 CS-IAAS coordinates used as v2.1, approximate); otherwise placed in silico from markers via
  `data/markerpos_all.json.gz` (grade C); remaining records unplaced (grade D). Converted to v2.1/v1.0 and 13 pangenome assemblies
  with the gene-anchor liftover.
- Excluded: meta-analyses (Cabas-Lühmann 2024, Tanin 2022, meta-QTL rows of Wang 2026 literature table), the biotic GWAS sheet without
  a citation, epistasis pairs, gene windows, haplotype/primer/map tables, rows without a chromosome.
- Not yet extracted: studies whose batch workbooks hold only raw table text (Batches 2-5 "source tables"), and the reference lists
  (Non-Excel references, extracted references) which hold no loci.
