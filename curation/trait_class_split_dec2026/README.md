# Splitting the conflated trait classes (21 Dec 2026)

The owner listed sixteen class names that merge distinct traits under one label and asked for individual
trait descriptions. Twelve were split or renamed; 15,908 records were reassigned, each decided from its own
trait text, QTL name code or source note, never from the class it happened to sit in.

## Two were not splits but mislabels

* **"Photosynthesis and gas exchange"** holds no gas-exchange records at all. All 151 are the effective
  photochemical quantum yield of photosystem II, which is chlorophyll fluorescence. Renamed
  **Chlorophyll fluorescence**.
* **"Falling number and alpha-amylase activity"** holds no amylase records. All 10 are Hagberg falling
  number. Renamed **Falling number**.

## The splits

| was | became | records |
|---|---|---|
| Stem strength and lodging resistance | Lodging resistance / **Stem strength** | 3,728 / 2,163 |
| Pre-harvest sprouting and dormancy | Pre-harvest sprouting / **Seed dormancy** | 5,704 / 34 |
| Spike compactness and density | Spike compactness / **Spike density** / **Spike internode length** | 2,245 / 7 / 115 |
| Starch and amylose content | Amylose content / **Starch content** | 271 / 16 |
| Grain colour and pigments | Grain colour / **Flour colour** / 3 to Red grain colour | 284 / 37 / 3 |
| Spike number per plant or area | Spike number per plant / **Spike number per unit area** | 135 / 1 |
| Days to anthesis (flowering) | Days to flowering / **Days to anthesis** | 284 / 10 |
| Vernalization and photoperiod response | Vernalization response / **Photoperiod response** | 10 / 6 |
| Tillering and plant architecture | Plant architecture / **Plant growth habit**, plus 77 to Plant height, 66 to Leaf morphology, 39 to Tiller number | 384 / 47 |
| Spike branching and supernumerary spikelets | **Supernumerary spikelets** (all four are supernumerary spikelet / multirow spike) | 4 |

Anthesis and flowering were made two classes, each record following the word its own paper used, on the
owner's statement that they are different traits. The owner left that question unanswered and was told the
assumption.

## How the undecided records were decided

1,156 records gave no clue in their trait text. Two further sources were used before any default:

* **The QTL name code.** `QPhs.*` is pre-harvest sprouting, `QSod.*` seed dormancy, `QScn.*` and `QCmp.*`
  spike compactness, `QTtn.*` and `QPtn.*` tiller number, `QFla.*` flag leaf area, `QSnpp.*` spike number
  per plant, `QPh.*` plant height. This resolved most of them.
* **The source note**, with the atlas's own "Trait class changed ... to X" sentence stripped out first,
  because that sentence quotes the old class name and would otherwise have matched itself. An early pass
  that missed this looked as though 155 of the 294 anthesis records named both anthesis and flowering;
  with the sentence removed the real figures are 10 and 87.

Where neither gave an answer, the record went to the larger side of its split, and its note records that
the class was split and how this record was placed.

## The four left alone

**Spike and grain traits (trait not stated)** 1,567, **Yield components (trait not stated)** 2,876,
**Grain number (unit not stated)** 92 and **Grain micronutrients (several elements)** 2 are not
conflations: the sources never stated the trait, and the two micronutrient records are a genuine
multi-trait MTA reported for grain iron and zinc together. Splitting them needs the papers re-read, not a
rename. The 100 papers behind the records that could not be resolved from their own text are listed in
`unresolved_sources.json`, largest first.

Classes 161 -> 171. Records 158,745, unchanged. No page errors.
