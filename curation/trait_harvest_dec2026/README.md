# Trait harvest import, 21 Dec 2026

Source: `WheatBase_trait_records.xlsx`, the owner's automated harvest of previously indexed PDFs and
supplements: 10,176 candidate rows from 153 documents over 15 trait groups. The workbook's own Guide calls
these candidate rows and says that no genome build was inferred and that units and coordinate systems were
not re-checked, which is reflected in how they were imported.

## How the 10,176 rows were split

Each row was matched to the atlas by DOI, then by marker, then by trait:

| | rows | action |
|---|---|---|
| marker and trait already in the atlas, trait already specific | 3,115 | skipped, nothing written |
| marker already in the atlas under a generic or umbrella trait | 1,162 | the existing record was named, no new record |
| marker new for that paper, or paper new to the atlas | 5,899 | new record |

The skipped rows are genuine re-finds: the Root diameter / RAD rows, for instance, are the Li et al. (2025)
PUE paper resolved earlier this month. The 1,162 rows that named an existing record resolved **1,312 record
entries** (several harvest rows, one per environment or model, can point at one record): 658 also had their
class corrected off an umbrella such as "Yield components (trait not stated)", and 654 kept their class and
gained a trait.

## The 5,899 new records

Written to `web/seed_th01.json` and `web/seed_th02.json`, ids `THV-00001` to `THV-05899`, and listed in
index.html's seed list.

* **796 carry a physical position.** A position was stored only where the row names its unit (Mb or bp) *and*
  the paper's other atlas records agree on a single assembly, which is then used and named in the note.
  Nothing was placed on a guessed build.
* **5,103 are chromosome-only**, as the owner chose. Where the row gave a genetic position, an unlabelled
  number, or nothing, the note says which and keeps the figure as printed.
* **5,044 have a chromosome.** 248 of those were recovered from the locus name or marker (`Qsd-5A.1` to 5A)
  after the Chr column came up blank. 855 still have none; they carry a marker, so marker mapping can place
  them later.
* Grades: C where placed, D otherwise. Every note says the row comes from an automated harvest whose units
  and coordinate system were not re-checked against the paper.

**23 papers new to the atlas** gained source entries, every citation fetched and checked against Crossref.

## Five trait classes added

| class | section | records |
|---|---|---|
| Glaucousness and cuticular wax | Agronomic | 532 |
| Stem diameter | Agronomic | 214 |
| Spike width | Spike | 119 |
| Stomatal traits | Physiology | 51 |
| Floret number | Spike | 1 |

Everything else mapped to classes the atlas already had: spike length, awn traits, spike weight, spikelet
number per spike, grain number per spike, leaf morphology, chlorophyll content (SPAD), vegetation indices,
tiller number, root system architecture, and cold and frost stress for the seven winter-survival rows.
Classes come from each row's own trait description, not from its label, which matters because `SW` is spike
weight on 925 rows and spike width on 117.

## One page change: the trait menu no longer hides unmapped traits

`trNames`, which builds the trait menu and the genetic-tool trait pickers, filtered on `mapNames()` - the
list of classes with **anchored** records. Four of the five new classes are almost entirely chromosome-only,
so they, and the 5,103 records under them, would never have appeared in the menu. `trNames` now uses a new
`traitNames()`, which counts every record whatever its position. `mapNames()` is untouched, so the genome
view still shows only traits it can actually draw.

## Checked on the page

152,792 -> 158,691 records; 156 -> 161 classes. All 5,899 new records carry a trait. All five new classes
appear in their section of the trait menu and in the tool pickers. Selecting Stem diameter renders its 214
records, marked "chromosome only", grade D, against Rabieyan et al. (2024). No page errors.

## Not imported

The Review sheet's 609 withheld rows (combined labels such as `SPAD/RDI`, suspected line breaks, grouped
labels) stay in the workbook. The harvest's own inconsistencies were left as the source wrote them rather
than resolved: `SN` is spikelet number on 16 rows and spike length on others, and `KNS` is kernel number per
spike on most rows and per spikelet on 18. Each record's trait text repeats what its own row said.
