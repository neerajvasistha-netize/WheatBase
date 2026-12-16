# Tong et al. (2024): removed, then restored under the original studies

**Status, December 2026.** The removal described below was reversed on the owner's instruction.
The 1,234 loci were restored and re-attributed to the studies that first reported them, using this
folder's copy of the paper's own supplementary workbook: 906 rows matched sources already in the
atlas, 75 new `OS_*` sources were created from the workbook's printed citations, the original donor,
marker, LOD and R2/PVE values were taken from the workbook, 104 duplicates were dropped and 49 rows
that could not be matched stayed under the compilation. See `attribution.tsv` and
`duplicates_dropped.tsv`. The account below records why the removal was made and is kept for that
reason only.

---

## The original removal note

Tong J, Zhao C, Liu D, Jambuthenne DT, Sun M, Dinglasan E, Periyannan SK, Hickey LT, Hayes BJ
(2024) Genome-wide atlas of rust resistance loci in wheat. Theoretical and Applied Genetics 137:179.
https://doi.org/10.1007/s00122-024-04689-8

## Why it was removed

The paper is a **compilation**, not a study of its own: its Table S2 gathers rust resistance loci
reported by other people and anchors them to IWGSC RefSeq v2.1. Every record the atlas held under
this source said so in its own note ("Original study: Naz et al. 2008", and so on). That makes it
the wrong kind of entry for this atlas, for three reasons:

1. **Attribution.** The atlas keeps one record per locus per reference, and the reference is meant
   to be the study that found the locus. These 1,319 records credited Tong et al. for work done by
   221 other groups.
2. **Duplication.** 535 of the records carried a locus name that already exists in the atlas from
   another source on the same chromosome, and 160 of those also sat within 5 Mb of that other
   record, so they were counted twice in every statistic, map and meta-analysis.
3. **Precision.** The compilation gives one anchor point per locus, never an interval, so the
   records could not support interval-based analysis the way a primary extraction does.

## What was removed

- 1,319 records (807 QTL, 317 MTA, 113 designated genes; stripe rust 595, leaf rust 395, stem rust
  224, multiple rusts 23), from seed_base.json (1,237), seed_live.json (34), seed_ad64.json (34),
  seed_ad60.json (9), seed_ad98.json (3), seed_ad63.json (1), seed_ad96.json (1).
- The source entry `Tong2024TAG` and its paper entry.
- The same rows from the fast bundles; the record count falls from 153,604 to 152,457.

`removed_records.tsv` holds every removed record with its name, class, trait, chromosome, anchor
position, marker, PVE, statistic and the original study named in its note.

## What should happen next

155 of the 221 original studies are **not** otherwise in the atlas, so roughly 780 genuine loci are
no longer represented. They should come back the right way: by curating those primary papers
themselves, with their own intervals and evidence. `removed_records.tsv` is the work list, sorted
by original study.

The deletion is one `git revert` away if it turns out to be the wrong call.

## Still to review

`Sharma2024FPS` (269 records) also describes itself as compiled in its record notes and may be the
same kind of secondary source. It was left untouched pending the owner's decision.
