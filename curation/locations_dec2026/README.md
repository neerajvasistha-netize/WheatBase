# Experiment locations, batch 1 (22 Dec 2026)

The owner ran the extraction prompt over the 25 largest papers in the atlas and returned 55 rows,
one per experiment site per paper. Raw return kept as `batch01_raw.tsv`.

## Validation, before anything was loaded

All 25 `source_id` values exist in the atlas. Country and ISO code agree on every row. Every row whose
confidence is "stated" carries a verbatim quotation and a section or table reference. No row has the
affiliation standing in the country column: the four papers that state no growing site say so, and
their affiliation sits in its own column.

**53 of 55 rows passed unchanged.** The two that did not are not extraction errors. Both papers print
a longitude whose minutes exceed 59 (`E113°97′` in Wang et al. and `114°83′E` in the Hebei paper), so
no coordinate pair can be read from them. The extraction left the longitude blank and said why in its
status column, which is the right behaviour. Those two records keep the site and the country, carry no
coordinates, and their note records that the source's own longitude is invalid.

## How sites were attached to records

The returned environment codes do **not** appear in the records' trial-and-model field, which is what
the prompt document assumed; for 24 of these 25 papers that field holds nothing, and for the 25th it
holds additive effect values. The codes do appear in the records' own note and evidence text for 7 of
the 14 multi-site papers, which is enough to split those.

| How the site was decided | Records |
|---|---|
| The paper used one site, so every record gets it | 33,359 |
| Split by the record's own environment code | 5,040 |
| Several sites, records cannot be split, so all are listed | 32,173 |

38,399 records therefore carry one exact site. The remaining 32,173 carry their paper's full site list
with a line in the drawer saying the paper does not identify which site produced that record. 12,849 of
the 70,572 come from four papers that never state a growing location (two hydroponic or glasshouse
studies, a root-platform study and an acid-tolerance study), and those keep "Not stated" with the
affiliation recorded separately.

## Storage

Each record gains a `locx` object: the sites with name, locality, admin area, country, ISO code,
coordinates, altitude, years, season, trial type, environment code, confidence, the quotation and
where it was read, plus `aff` for the author affiliation and `exact` for whether the site is certain.
`country` is written as before, so the records table, the filters, the downloads and everything else
built on it keep working untouched.

The bundle interns the whole location object as one column, because a paper's sites repeat across all
its records: 70,572 records cost 0.4 MB, against roughly 14 MB had each field been stored per record.
`build_core.py` gained `lxi()` and ships the table as `locs` in `core01.json`.

The drawer shows the site under "Country of study", with the quotation beneath it and the author
affiliation in its own row labelled as where the authors work rather than where the plants were grown.

## Coverage after this batch

Records with a country rise from 6,820 to **64,047** of 158,887. 59,734 carry a named country; the rest
are honest "Not stated" values with the affiliation beside them. China 28,973, Iran 9,249, Kazakhstan
7,536, Azerbaijan 4,376, France and Germany together 3,283, India 1,943, Canada 1,760, Mexico 1,476.

## Noticed while loading

65,763 record ids exist in more than one seed file. The page resolves this by last write wins, so the
atlas shows 158,887 records from 161,880 ids across the seed files, and the figures above are counted
from the bundle the page serves rather than from the files on disk. The location write updated every
copy of a record, so the files stay consistent, but this duplication is worth clearing up on its own.

# Batch 2: papers 26 to 75 (22 Dec 2026)

136 rows for 50 papers, kept as `batch02_raw.tsv`. One paper, `WU2025NG`, came back `pdf_not_found`
with an empty row and was skipped, leaving 135 site rows for 49 papers.

**134 of 136 rows passed.** All source ids exist, country and ISO agree throughout, every "stated" row
carries a quotation and its page, and the four papers that state no growing site say so with their
affiliation in its own column.

The one row that tripped the affiliation check is a false positive worth recording: the Polish
HYBRE paper's fifth site is the national COBORU post-registration trial network, where the paper does
state Poland but names no station. Country stated at national level with the site unknown is exactly
what `partial` confidence means, so the row was kept.

## The cross-batch coordinate check, added for this batch

Several localities now appear in more than one paper, so their coordinates can be compared. Ten
localities had two or more values; two disagreed.

* **Gimenells, Spain: 300 km apart.** Maccaferri et al. 2016, reusing the 2011 trial table, prints
  38.933 N 0.483 E; the 2021 Spanish paper prints 41.633 N 0.367 E. Gimenells is in Lleida, so the
  reused table is wrong. The coordinates are not stored; the locality and country are.
* **Bushland, Texas: 34 km apart.** Not an error. The Agronomy paper reports a south-pivot and a
  dryland site near the same town, and SX_046 a third; three real plots, correctly distinct.

Yangling came within 21.6 km across four papers, which is three different institutes in one town, and
Cadriano, Cappelle-en-Pévèle, Hisar, Karnal, Lucknow, Meerut and Melfa all agreed to within 2 km.

## Coordinates deliberately not stored (7 sites)

Five because the paper prints a coordinate whose minutes exceed 59, so only one of the pair can be
read: Clermont-Ferrand and Walla Walla (Touzy et al.), Cerignola (Maccaferri), Shangqiu and Kaifeng
(the nickel paper, which prints `115°65′ E` and `34°80′ N`). Two because the source value is wrong
rather than unreadable: Gimenells above, and Granada, where Maccaferri's table prints the longitude as
east for a locality that lies west. Each site keeps its names and carries a note saying why it has no
coordinates.

## Two further coordinates I did not alter, and would not trust

Maccaferri et al. 2011's trial table, reused by the 2016 paper, also gives **Tel Hadya, Syria** as
36.93 N 36.07 E, where ICARDA's station is 36.02 N 36.93 E: latitude and longitude read as though
swapped. **Sidi Elaydi, Morocco** is given as 31.25 N, about 200 km south of the station's usual
position. Both fall inside their countries, so no automatic check rejects them, and both are stored as
printed. They are listed here because a reader plotting that paper's sites should check them against
the original.

## How the sites were attached

| | Records |
|---|---|
| Paper used one site, so every record gets it | 9,381 |
| Split by the record's own environment code | 2,036 |
| Several sites, records cannot be split, all listed | 13,027 |

24,444 records in all. `SX_011` (Abdi et al.) is among them, so the 507 records whose traits were named
last week now also carry their growing location, such as it is: the paper gives coordinates and an
altitude but no place name, which is recorded as `partial`.

## Coverage after two batches

**95,016 of 158,887 records carry a location, 59.8%**, of which 49,816 have one exact site. 81,100
records name a country. China 33,624, Iran 9,992, Kazakhstan 7,536, France and Germany together 5,168,
India 4,860, Azerbaijan 4,376, Canada 2,626, United States 2,013, Mexico 1,476, South Korea 1,199.
