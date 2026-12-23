# DArT / DArTseq placement of atlas records (23 Dec 2026)
Records with only a chromosome and a DArT (wPt/tPt/rPt) or DArTseq clone ID in marker/name are placed from RefSeq v1.0 sequence alignments:
- Nov 2026 alignment (`curation/dart_positions_nov25`, map 4.0 tags + wPt clones): 553 records.
- Relaxed realignment (`aln_relaxed.py`, minimap2 sr k=11, >=60% of the tag at >=85% identity, only on the chromosome the source stated) of 297 Sansaloni 2020 (MOESM7) tags that missed the 90% cut: 90 tags placed, 65 more records. Table: `dart_extra_positions_refseq_v1.tsv.gz`.
Rule (`place_dart.py`): hit must lie on the stated chromosome; ambiguous multi-chromosome hits skipped; several markers span <= 20 Mb. Lifted to v2.1 and the 13 cultivars.
Result: 618 records placed; 109,895 records now have a v2.1 position (109,275 before). The wPt clones without a sequence in the Map folder (about 200 tags; DArT_Wheat.fasta is not in it) could not be aligned.
