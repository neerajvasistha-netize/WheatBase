# Resistance source (genotype) and country of study

Two fields shown in the record table (before Reference), the record details, the edit form and all CSV exports.
- `donor` (record): genotype carrying the resistance allele or gene. Association studies (MTA, QTN and GWAS-defined
  QTL intervals) get "Association panel": no single source genotype exists.
- `country` (record, or `country` on the source as default): country where the study (phenotyping) was conducted.

web/seed_fields.json holds the curated values ({"records":{id:{donor,country}},"sources":{key:{country}}}); the page
applies them at load, and a record's own value (live database edit) wins.

30 Nov 2026, first pass (donor.py): 7,167 Association panel; 1,251 donors read from record notes ("donor X",
"resistance allele from X"); 59 from Catalogue of Gene Symbols notes. Country: not filled automatically; a text
heuristic (country.py) was only about 70-90% right on a checked sample, so countries are to be read from the papers.

2 Dec 2026: owner's workbook WheatTraitMap_studies_populated_owner.xlsx (560 studies, country and resistance source per
study) applied. Country set for all 560 studies (values from paper reading kept where they existed). Resistance source
applied to the records of each study that still had none (737 records, 287 studies). Not applied (273 studies): generic
labels that are not a genotype ("... mapping population", "Triticum aestivum", "Not applicable ...") and bare gene
symbols (Lr34, Sr35, Tsn1, Yr5 ...).

## Terminology (2 Dec 2026)
The resistance source of association-study (GWAS) records is "Association panel" (formerly "GWAS panel"): resistant alleles are distributed across the accessions, so there is no single source genotype. Owner files keep their original wording.
