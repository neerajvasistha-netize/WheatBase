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

## Batch 3 (papers 76 to 175), loaded 22 Dec 2026

Source: `batch03_raw.tsv` (227 rows, 100 papers, from ChatGPT; columns as batches 1 and 2). Loaded by `load_batch.py`
(`WITHHOLD="SX_023:Shijiazhuang" python3 -I load_batch.py batch03_raw.tsv loc-2026-12-22c --apply`), tag `loc-2026-12-22c`.

- Rows loaded 226 of 227. Skipped: `EX_10_1371_JOURNAL` (incomplete DOI, `pdf_not_found`, no site); that source is not in the atlas.
- 99 papers matched; 18,904 records (19,220 seed copies, every copy updated) received `locx`.
- How sites were attached (records): single-site paper 9,321; several sites split by the record's own environment code (codes of 3+ characters only) 585; several sites listed without a split 8,998.
- Confidence: 203 rows stated, 12 partial, 12 not stated. Status: 170 ok, 55 supplementary_missing, 1 no_methods_section, 1 pdf_not_found.
- Coordinates not stored (a `coord_note` explains why): only one coordinate printed or valid (Al-Matana, Bushland, Uvalde, Luoyang, Dayangdian, Lincoln NZ, Xinjiang Wheat Breeder Base); SX_023 Shijiazhuang printed 37.45 N 113.5 E, about 112 km from the city, withheld. Whole-degree pairs (e.g. Yangzhou 32, 119) are kept with a note that they are approximate.
- Cross-batch check (same locality and country, coordinates more than 30 km apart): Luoyang 48 km, Bushland 34 km, Beijing 34 km, Yangzhou 59 km; all coarse or different stations, kept as printed.
- Country: where a record already held a stated country that differs from the new list, the existing value was kept (278 copies: SX_048 Iran, SX_036 New Zealand; Canada).
- Coverage after the batch: 113,909 of 158,887 records carry a location (95,016 before); rust records with a location 3,396 of 8,449 (match on disease name).

## Batch 4 (papers 176 to 675), loaded 22 Dec 2026

Source: `batch04_raw.tsv` (1,049 rows, 500 papers). Tag `loc-2026-12-22d`. Loaded with
`WITHHOLD="GM_Rathan2022:New Delhi,EX_10_3389_FPLS_2021_806295:Linfen,EX_10_1038_S41598_021_87182_2:New Delhi" python3 -I load_batch.py batch04_raw.tsv loc-2026-12-22d --apply`.

- Rows: 1,024 loaded; 25 skipped (`pdf_not_found`). Status: 1,017 ok, 4 supplementary_missing, 3 no_methods_section, 25 pdf_not_found. Confidence: 926 stated, 36 partial, 87 not stated.
- 475 papers matched; 24,266 records (25,631 seed copies) received `locx`.
- Attachment (records): single-site paper 11,131; split by environment code 169; all sites listed 12,966.
- Coordinates not stored: one coordinate only (Khartoum x2, Qionglai, Chengdu, Yuanyang x2, Mount Vernon); three printed positions that do not fit the named place withheld (Rathan 2022 and EX_10_1038_S41598_021_87182_2 "New Delhi", 115 and 62 km off; Linfen 80 km off).
- Cross-batch check found no other errors; Tel Hadya here (36.0 N 36.9 E) is correct and replaces the earlier swapped-looking value noted before.
- Coverage: 138,104 of 158,887 records with a location (113,909 before); rust records 4,647 of 8,449.

## Batch 5 (papers 676 to 2675, draft file), loaded 22 Dec 2026

Source: `batch05_raw.tsv` (2,804 rows, 2,000 papers; file named "draft"). Tag `loc-2026-12-22e`. Loaded with
`WITHHOLD="DX_WB_B39_1903:Linfen,DX_WB_B11_0546:Lind,DX_WB_B4_0161:Xinxiang,TH_W1858:Luoyang,V_Liu2016:Qingshui,V_Liu2016:Anyang,EX_10_3389_FPLS_2018_01136:Anyang,DX_WB_B12_0585:Foggia,EX_10_3389_FPLS_2020_549743:New Delhi,Fv2022:Shangqiu,A_FHB_049:Shangqiu" python3 -I load_batch.py batch05_raw.tsv loc-2026-12-22e --apply`.

- Status: 2,509 ok, 3 supplementary_missing, 292 pdf_not_found (skipped). Confidence: 1,949 stated, 853 not stated, 2 partial. About 800 rows give only the first author's affiliation country.
- 1,708 papers matched; 16,094 records (18,367 seed copies) received `locx`.
- Attachment (records): single-site 10,796; split by environment code 15; all sites listed 5,283.
- Eleven printed coordinates that lie 60 to 660 km from the named place withheld (list above); 4 rows printed one coordinate only.
- Existing stated country kept over "Not stated (affiliation)" in 20 copies (SX_015, SX_031, SX_017).
- Coverage: 153,841 of 158,887 records with a location (138,104 before); rust records 6,541 of 8,449.

## Batch 6 (papers 2676 to 3866, draft file), loaded 22 Dec 2026

Source: `batch06_raw.tsv` (1,402 rows). Tag `loc-2026-12-22f`. Loaded with `python3 -I load_batch.py batch06_raw.tsv loc-2026-12-22f --apply` (no coordinates withheld).

- 284 rows `pdf_not_found` skipped. 907 papers matched; 1,005 records (1,177 seed copies) received `locx`.
- Attachment (records): single-site 839; all sites listed 166.
- Only 74 rows carry coordinates; all lie inside their country and agree within each named place (the 1,100 km spread under Sichuan Agricultural University is its three real sites: Chongzhou, Wenjiang, Xishuangbanna).
- Coverage: 154,514 of 158,578 records with a location (153,532 before); rust records 6,901 of 8,449.

## Workbook `WheatBase_experiment_locations.xlsx`, loaded 23 Dec 2026

Source: `WheatBase_experiment_locations_dec23.xlsx` (owner's workbook, 603 studies, 4,064 records). Tag `loc-2026-12-23b`. Loaded with `python3 -I load_xlsx_dec23.py <workbook> --apply`; site strings are read by `xlsx_sites.py` (a general rule plus an explicit list for rows it cannot read), first-author address countries by `xlsx_aff.py`.

- 131 studies with an identified experiment site (Reported site 122, Supplement 1, Abstract 8; 1,974 records) received sites. No coordinates, because the workbook gives none. Evidence page or section goes to `where` and is shown as "Source: ...".
  Confidence: `stated` for Reported site and Supplement; `partial` for the 8 Abstract studies (methods not verified) and for the three whose site is not named (PM_23200200679x, OS_PonceMolina2018, CGS_10973 for Washington).
- Sites are taken literally from the workbook text; an admin area is not copied from the last segment to earlier ones (for example "Tai'an; Jining, Shandong").
- Studies with a per-disease site list are split by the record's disease: OA_Khan2024genome (19 sites with disease codes; the 4 stripe rust records get the 10 stripe rust sites), K8_yto05190159r (leaf rust 3 Canadian sites; stripe rust Creston, Lethbridge, Lincoln, Njoro), OA_Li2024mappin (powdery mildew Beijing and Changping; stripe rust Qingshui). WU2025NG lists its 5 sites with trial codes and seasons from Table S5 (stripe rust trials only; the 20YL leaf rust trial is not used); its 437 records cannot be assigned to one site.
- Attachment (records): single site 688; all sites listed 1,323.
- 311 studies with first-author address only (Affiliation: limited access 217, text searched 94; 1,321 records) keep "Not stated (affiliation: <country>)"; the country comes from the address string (`locx.aff`) and is never treated as a site. Each carries a note: "Only the bibliographic record or a preview could be read ..." (limited access) or "No experiment site was found in the searchable text." (text searched).
- 159 Unresolved and 2 Candidate studies (769 records) were not touched.
- Every seed copy of a record id was updated (3,690 copies; 3,367 ids, 72 of them older copies of ids the page supersedes plus 2 records added the same day). Three records that already had a stated country were left as they were.
- Coverage after the load: 3,294 records carry this batch (1,958 stated, 16 partial, 1,320 not stated); 769 records have none.
- Page change: the drawer now shows "Source: <page or section>" when a site has no quote, and the list view names a site by its locality when `site` is empty.

## 23 Dec 2026 (evening): first-author affiliation where no experiment site is stated (owner request)

"Anywhere experimental location is not given please put the name of the location of the affiliation of first author."
This deliberately relaxes the earlier rule of never showing the affiliation as a site. The two are kept apart by
**marking**: such a site has `conf: "affiliation"`, the table shows it in muted text with "(first author's affiliation)",
the drawer says "Location (first author's affiliation)" and that it is not the trial site, and the CSV columns carry the same
suffix. `country` stays `Not stated (affiliation: <country>)`, so "country of study" is never claimed.

Files, all in `affiliation_dec2026/` and `load_affiliation_sites.py`:

| step | file |
|---|---|
| sources without a usable site (1,647 sources, 27,441 records) | `missing_sources.tsv` |
| first-author affiliation from OpenAlex (by DOI; by title + year + first-author name for sources without a DOI) | `fetch_openalex.py` -> `openalex_works.json`, `openalex_inst.json` |
| place from the **printed address** (city = a part that is exactly a GeoNames city of that country; US state used to choose between namesakes; region names and ward names ignored; several affiliations in one string cut at the first) | `parse_affiliation.py` |
| write into every seed copy of each record, formatting round-tripped | `load_affiliation_sites.py` (`--apply`), tag `loc-2026-12-23c` |
| one row per source with the place, how it was found, and the printed text | `affiliation_places.tsv` |

OpenAlex's own institution city is used only when it is also printed in the address (it gives the head-office city of
CIMMYT, CAAS, AAFC, CSIRO, USDA-ARS), or for a university whose OpenAlex name appears in the address and no city is printed.
Sources with no OpenAlex work (203), no first-author affiliation (70), a first author that disagrees with the atlas citation
(`WangH2025NG`), a wrong DOI (`P95_j14390523200100561x`) or no first author (`V_P2025`) are left as they were.
Result: 1,371 sources, 23,712 distinct records now show a first-author place (76 of them country only); 1,442 records stay
"Not stated". Records that already have a real site (stated or partial), and any country a paper stated, are never touched.
Bundles rebuilt per `curation/fastload_dec2026/README.md` (record count 159,013 unchanged).
