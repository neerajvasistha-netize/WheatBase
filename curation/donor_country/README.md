# Resistance source (genotype) and country of study

Two fields shown in the record table (before Reference), the record details, the edit form and all CSV exports.
- `donor` (record): genotype carrying the resistance allele or gene. Association studies (MTA, QTN and GWAS-defined
  QTL intervals) get "GWAS panel": no single source genotype exists.
- `country` (record, or `country` on the source as default): country where the study (phenotyping) was conducted.

web/seed_fields.json holds the curated values ({"records":{id:{donor,country}},"sources":{key:{country}}}); the page
applies them at load, and a record's own value (live database edit) wins.

30 Nov 2026, first pass (donor.py): 7,167 GWAS panel; 1,251 donors read from record notes ("donor X",
"resistance allele from X"); 59 from Catalogue of Gene Symbols notes. Country: not filled automatically; a text
heuristic (country.py) was only about 70-90% right on a checked sample, so countries are to be read from the papers.
