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
