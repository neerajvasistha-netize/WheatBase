# Positions beyond the end of a chromosome (24 Dec 2026)

Request: "The marker positions beyond the end of chromosome for several markers, please correct it."

## What was wrong

1. **The chromosome-length table in index.html was wrong.** The RefSeq v1.0 values were cut to 0.1 Mb (6B stored as 720.9, true 720.988). The RefSeq v2.1 values were roughly the end of the last annotated gene, not the chromosome length (4D 514.9 against 518.333, 2A 787.2 against 787.782, and several others short by 0.06 to 0.58 Mb). Markers and loci near a chromosome end were therefore drawn or clamped past the end in the ideogram, the genome browser and the marker tools.
2. **Records whose own position is longer than their own assembly.** Most are RefSeq v2.1 positions labelled RefSeq v1.0. A few are source or extraction errors.
3. **Lift-over results beyond the target chromosome.** The gene-anchor lift-over moves a locus by the offset of the nearest anchor, so near a chromosome end it can land beyond the end of the cultivar, RefSeq v1.0 or RefSeq v2.1 chromosome.

## Exact lengths (`chr_lengths.json`)

- RefSeq v1.0 (GCA_900519105.1) and RefSeq v2.1 (GCA_018294505.1): exact lengths in bp from Ensembl Plants (REST `info/assembly`).
- RefSeq v2.1 for 5A and 5B uses the larger of the Ensembl length and the end of the last IWGSC gene or catalogue marker (5A 713.383 Mb, 5B 714.774 Mb). The IWGSC annotation and `markers_lite.json` have coordinates a few kb beyond the GenBank length on these two chromosomes, probably because the GenBank copy is trimmed of terminal Ns. This is an open inconsistency in the sources, not an atlas error.
- The 13 cultivar assemblies: lengths rounded to 0.1 Mb (spot-checked against Ensembl Plants), tolerance 0.05 Mb.

## Rules applied (`fix_positions.py`, re-runnable, `--dry` writes nothing)

- **P1, label.** Primary position beyond the v1.0 end but inside v2.1: the label is changed to RefSeq v2.1, the values are unchanged, the asm entries are rebuilt and a sentence is added to the note and the curation tag. 99 records.
- **P1, Zavitan.** Positions reported on Zavitan (wild emmer) V1.0 that lie beyond Chinese Spring: removed, grade D, 5 records (Yang 2024 NPH: EXB053289, EXB053358, EXB053542, EXB054230, EXB054231).
- **P2, impossible even on v2.1.** The impossible coordinate is removed (start and end together, or the peak alone); a record left with no position becomes grade D ("awaiting in silico placement"). One interval whose end was 1.6 Mb past the chromosome end (SX-01077, 2D) has its end set to the chromosome end. 23 records.
- **A, asm entries.** Any converted or cultivar entry beyond the end of its chromosome becomes `{chr: null, flag: unmapped}`. Nothing is clamped or invented. 2,696 entries in 1,126 records (Alchemy 464, Lancer 423, Stanley 341, Julius 327, ArinaLrFor 264, Paragon 210, SY Mattis 184, Norin 61 126, others fewer; RefSeq v2.1 32 and RefSeq v1.0 19 converted entries).
- 1,212 distinct records changed in all. Every change, with old and new values, is in `position_range_fix_log.csv`.
- `relift.py` (pangenome anchors) now rejects any lift result beyond the chromosome end, so a later run does not repopulate cleared entries.

## Checks

- Re-scan of all 159,551 page records against the exact lengths (`verify_positions.py <dump folder>`): 0 primary positions and 0 asm entries beyond a chromosome end.
- `fix_positions.py --dry` after the change reports 0 records changed.
- All 181,156 markers in `markers_lite.json` lie inside the new v2.1 lengths on the page.
- Headless page load: 159,551 records, trait menu present, Meta-QTL run completes, no page errors or failed requests.

## Live database (Claude page)

The Claude page overlays the live database on the seed files, so 15 live documents that held out-of-range values were corrected too (`db_docs_before.json` is their state before, `db_ops_applied.json` the writes): R134, S138-002, S168-005, S179-002, S44-088, S44-132, S44-155, S60-046, S60-097, S70-011, S70-078, S83-002, S83-060, S83-089, S93-002. `seed_live.json` carries the same corrections.

## For the owner to decide

- **RGC-029 (Pm69, 6B 748.68 Mb, "as the catalogue states")** is beyond the end of 6B in both assemblies (731.19 Mb in v2.1), so it is now position-less (grade D). Please check the catalogue value.
- **Yang 2024 NPH (emmer, Zavitan coordinates).** Only the 5 records beyond Chinese Spring were cleared. The other Yang 2024 records fit inside the chromosomes but probably carry the same Zavitan-assembly coordinates. Clearing them all needs a go-ahead.
- **Relabelled records (99).** The label change assumes the position is RefSeq v2.1. Where a paper states v1.0 explicitly, the paper should be checked.
- **v1.0 to v2.1 conversions near the end of 2A, 2D and 3A** that land beyond the v2.1 end (for example S44-155, S60-046, S93-002) are now unmapped on v2.1 although the v1.0 position is valid. A better conversion would restore them.

## Files

Seeds (about 100 `web/seed_*.json`), `web/index.html` (length table and its comment), `web/fast/core*`, `det*`, `asmc_*` (rebuilt). Website only, not in the Claude artifact: all `seed_*.json` except `seed_base.json`, and `fast/asmc_*`.


## Yang et al. 2024 (emmer wheat drought GWAS/eGWAS): positions cleared (24 Dec 2026, owner's go-ahead)
Source EX_10_1111_NPH_19589 (2,586 records, ids EXB05xxxx). The positions had been read from marker names such as chr1A_183251498 and labelled
RefSeq v1.0, but the paper works on the wild emmer (Zavitan) assembly: 1,266 of its records name TRIDC (Zavitan) genes and the owner's extraction
workbook marked rows as "Zavitan V1.0". Five records (positions beyond the Chinese Spring chromosome ends) had been cleared first; the other 2,581
are now cleared the same way by `clear_zavitan_yang2024.py` (log: `yang2024_zavitan_log.csv`, old position in Mb per record).
- grade D, `asm` = the one note entry, start/end/peak empty, marker name kept, note and curation tag updated.
- The paper's Methods text could not be opened (not in PMC; the publisher page was refused), so the assembly rests on the TRIDC gene IDs and the
  workbook notes. If the Methods show a Chinese Spring reference after all, restore the positions from the log.
- Awaiting a placement on RefSeq: the Zavitan genes (TRIDC ids) can be lifted over to Chinese Spring with the gene-anchor tools.
- Live DB: no EXB docs exist in the live `reports` collection, so nothing there overrides this.
