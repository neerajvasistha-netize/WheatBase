# Race / pathotype / isolate column (Dec 2026)

Source: owner's extraction table Atlas_Complete_Wheat_Papers_Summary_v4.xlsx, sheet Biotic_Stress_Papers,
column "Race / Isolate / Pathotype Utilised" (2,084 papers).

race_match.py links each atlas source to a paper by DOI, or else by publication year plus title-word overlap (>= 85%),
and the result is stored as `race` under `sources` in web/seed_fields.json. Lab strains (e.g. Agrobacterium GV3101)
picked up by the extraction were removed.

Display (index.html, raceOf): pathogen/pest traits show the stored value; "Not specified in extracted text" is shown as
"Not specified in the paper"; biotic records with no match show "Not yet recorded"; abiotic, yield and other traits
show "Not applicable (not a pathogen or pest trait)".
