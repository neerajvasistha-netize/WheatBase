# Trait correction from the re-extraction master v2 (22 Dec 2026)

Script `trait_fix_dec2026_apply.py` reads `WheatBase_Unclear_Traits_Master_Records_v2.xlsx` (sheet Significant_Loci_35col) and corrects a record
in one of the ten unclear classes only when (study DOI, locus name or peak marker, chromosome) matches and the master gives one unambiguous trait.

Result of the run on 13,283 records in the ten classes:
- 510 records corrected (597 seed copies): trait wording set from the paper's own name; 79 also moved to a single-trait class
  (Tiller number 27, Biomass and straw yield 14, Harvest index 14, Grain yield 10, Spikelet number per spike 7, Thousand grain weight 3, Spike length 3, Grain number per spike 3, Plant height 2).
- 500 already correct.
- 8,476 not matched: paper or locus not in the master yet (about 400 papers still to extract).
- 5,621 master trait not informative (trait_full_name is "Agronomic / complex trait" or an abbreviation such as LW, SA, DH).
- 1,039 master lists several traits for the same locus.
Each changed record keeps its old class in `_disease_was` and a note in `curation`.

## Book21 (22 Dec 2026): phenology and nutrient studies
`trait_fix_dec2026_book21.py` set trait names from the source tables: Kiseleva 2023 (16 records, Days to maturity), Sukumaran 2016 (21 records: heading/anthesis/maturity, plant height, Eps locus), Han 2023 (78 records: N/P/K concentration, accumulation and use efficiency in grain and straw; GPC there is grain P concentration, not protein, so six records moved from Grain protein content to Grain phosphorus (P)). Five DIS classes added (Straw phosphorus (P), Straw potassium (K), Nitrogen/Phosphorus/Potassium accumulation).

## Species field (23 Dec 2026)
Every record now carries `species`, the species of the mapped germplasm, set by `curation/species_dec2026.py` from the paper's citation (and the record's resistance-source text for tetraploid wheat). Bread wheat is the default where the paper names no other species. Counts: bread wheat 146,516; durum 11,229; emmer 395; Aegilops tauschii 146; einkorn 77; triticale 70; bread wheat + durum 56; spelt 29; T. urartu 37; wild emmer 23. Shown in the records table, record drawer and CSV downloads.

## Trait evidence workbook (23 Dec 2026)
`WheatBase_trait_evidence.xlsx` (owner). Rows marked "Archive match" were joined to atlas records through `Archive IDs`; 3,638 atlas ids, 3,008 updated (trait description set as `trait`; class set where the description names one trait, 2,988 records), 630 left unchanged because one marker carries several different traits (list in `trait_evidence_conflicts_dec2026.json`). "Paper only" rows (25,738) are not in the atlas and were not imported. Script `trait_evidence_dec2026.py`; new classes: Carbon isotope discrimination, Photosynthetic rate, Days to booting, Anther extrusion, Flour yield, Hybrid seed set.
