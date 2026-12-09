# Race / pathotype / isolate column (Dec 2026)

Source: owner's extraction table Atlas_Complete_Wheat_Papers_Summary_v4.xlsx, sheet Biotic_Stress_Papers,
column "Race / Isolate / Pathotype Utilised" (2,084 papers).

race_match.py (args: xlsx, page sources dump, output) links each atlas source to a paper in the sheet by
(1) DOI (from the source URL/citation, or rebuilt from APS-style keys such as pdis11222600re), (2) year plus title-word
overlap >= 75%, or (3) first author + year from the citation/short name/key, accepted only when exactly one sheet paper
of that author and year has the record's trait. The value is copied exactly as written in the sheet and stored as
`race` under `sources` in web/seed_fields.json.

Display (index.html, raceOf): pathogen/pest traits show the stored value; the sheet text is shown unchanged; biotic records with no match show "Not available"; abiotic, yield and other traits
show "Not applicable (not a pathogen or pest trait)".

## Country and genotype for abiotic stress and other traits (9 Dec 2026)
fields_match.py matches the sources of non-biotic records to the Abiotic_Stress_Papers, Yield_Other_Traits_Papers and
General_Wheat_Papers sheets (Biotic sheet as fallback) by DOI, title, or a unique first author + year, and copies
"Research Conducted Country & Location" (-> sources.country) and "Genotype(s) Responsible for Desirable Trait / Panel & Size"
(-> sources.donor) into web/seed_fields.json exactly as written. A record's own country/donor value still wins.

## Removed (9 Dec 2026)
At the owner's request the country and genotype values added from the summary sheet for abiotic and other traits were
removed (the owner will supply them later). The race/pathotype/isolate values stay.
