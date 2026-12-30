# Positions for unplaced records from the maps downloaded on 30 Dec 2026

Records that had a chromosome and a marker name but no position on RefSeq v1.0 or v2.1 were placed from the marker names, using every position table in the
repository plus the tables and maps the owner downloaded on 30 Dec 2026 (folders `Map/`, `All_Final/` and the loose `Table 1..6` files).
Script: `place_new.py` (dry run without `--apply`), anchors in `anchors.py`, parsing in `parse_new_maps.py` and `new_physical.py`, note text in `note.py`,
`fix_notes.py` (one-off rewrite of the note wording, positions unchanged), `remaining_audit.py` (what is left, by marker family).

## Files used
| File | Use |
|---|---|
| `All_Final/Consensus_map_2026.txt` (owner's MapChart consensus map, 21 chromosomes, 177,065 markers) | genetic map for interpolation; 91,904 markers have a physical anchor |
| `Map/pbi12288-sup-0005-tables2.xlsx` (Maccaferri et al. 2015, durum consensus map v1, 56,919 marker names) | genetic map for interpolation; 37,962 anchored |
| `Additional_Wheat_Physical_Maps/.../Liu_2024_BAAFS_90K_Appendices.xlsx`, Appendix H (44,334 Affx markers, RefSeq v2.1 bp) | physical anchors, lifted from v2.1 to v1.0 (42,529 liftable); no overlap with the older tables to compare, cM against Mb is collinear on every chromosome (Spearman 0.6-0.99, 5D-1 and 5D-2 left out) |
| `Map/Data Sheet 3 (1).xlsx`, Supplementary Table 3 (19,320 markers, RefSeq v2.0 = v2.1 coordinates) | physical anchors lifted to v1.0; 90.7 % agree (within 5 Mb, same chromosome) with the older tables where the marker is in both |
| Hu et al. 2021, Agronomy 11:227, Table S1 (2,367 IWB markers, RefSeq v1.0) | physical anchors; 95.5 % agree |
| earlier consensus maps (`consensus_maps_nov25`: Wen 2017 Table S6, Integrated MQTL map, Maccaferri 2014, Marone 2012, KOMUGI composite) | re-anchored with the full table and added to the interpolation |
| Wen et al. 2017 Tables S1-S6 | S6 was already in use; S2 carries the same cM as S6 |

Not usable: the 23 GrainGenes population maps (`Wheat_Genetic_maps/*.csv`; columns marker, cM, sequence, no chromosome, so a marker cannot be assigned to a chromosome or
anchored), `sd03` (9K SNPs already positioned), `sd02`/`sd05` (not maps), `ers138_Supplementary_Data.zip`, `science.abm0717_data_s1.zip` (no marker maps),
the Consensus archives, `3.3M_IWGSC_SNPs.txt` (787 MB, not read).

## Rules (same as the earlier placement modules)
* a marker counts only when its position is on the chromosome the record states; markers with positions more than 10 Mb apart on that chromosome are skipped;
* a marker without a position is read from the genetic maps: at least 15 collinear anchors on the chromosome (longest increasing run of Mb against cM), then the
  Mb range of the anchors within 1 cM (two or more) or of the two flanking anchors (each within 2 cM); ranges over 10 Mb not used; maps that disagree by more than 20 Mb dropped;
* several markers give an interval when they lie within 30 Mb; wider spans are skipped (187 records);
* position-named markers (`chr7A_538011693`) are not read here (see `encoded_positions_dec2026`), records with `asm._note` (position on another assembly, deliberately
  not placed) and records whose note says rejected are not touched; an arm stated in the record (S or L) that lies on the other side of the centromere rejects the placement (13);
* grade C when the record has none; the curation note names each marker and how it was placed, and any marker named but not positioned.

## Result
2,697 records placed (2,855 record copies in the seed files): 1,405 from a direct position table hit, 1,261 by interpolation on a map, 31 by both. Of the direct hits 210 come
from Liu 2024, 107 from Data Sheet 3 and 11 from Hu 2021; interpolation tokens: Consensus_map_2026 350, Integrated MQTL map 319, Maccaferri 2015 299, Wen 2017 257,
Maccaferri 2014 48, KOMUGI 19, Marone 2012 19. All 2,697 have RefSeq v1.0; 2,694 have RefSeq v2.1; lifted to the 13 cultivars with `pangenome_anchors_dec2026/relift.py`.
Leave-one-out test of the interpolation (6,103 anchored markers hidden in turn, 2,776 interpolated): the true position is inside the range for 86.0 %, within 5 Mb of the range for 99.1 %,
within 10 Mb for 99.5 %.
Records without any position: about 35,100 before, 32,606 after. Still unplaced with a chromosome and a marker: 16,711 (digit-led DArTseq or probe IDs 4,237, rs IDs 1,418, AX- probes not in the 660K table 1,328, Affx- not in Liu 2024 1,008, wPt 794, gwm 735, TraesCS gene IDs 496, wmc 471, iniaGBS 362, barc 311, others); another 14,360 records name no marker, so no map can place them.
