# DArT / DArTseq placement of atlas records (23 Dec 2026)
Records with only a chromosome and a DArT (wPt/tPt/rPt) or DArTseq clone ID in marker/name are placed from RefSeq v1.0 sequence alignments:
- Nov 2026 alignment (`curation/dart_positions_nov25`, map 4.0 tags + wPt clones): 553 records.
- Relaxed realignment (`aln_relaxed.py`, minimap2 sr k=11, >=60% of the tag at >=85% identity, only on the chromosome the source stated) of 297 Sansaloni 2020 (MOESM7) tags that missed the 90% cut: 90 tags placed, 65 more records. Table: `dart_extra_positions_refseq_v1.tsv.gz`.
Rule (`place_dart.py`): hit must lie on the stated chromosome; ambiguous multi-chromosome hits skipped; several markers span <= 20 Mb. Lifted to v2.1 and the 13 cultivars.
Result: 618 records placed; 109,895 records now have a v2.1 position (109,275 before). The wPt clones without a sequence in the Map folder (about 200 tags; DArT_Wheat.fasta is not in it) could not be aligned.

## SNP probe sequences (23 Dec 2026)
iSelect 90K / Axiom probe sequences in `iselect_all.tdt.gz` (BobWhite, Kukri, Excalibur, RAC875, Tdurum, wsnp, BS codes; IWB ids mapped to names through pbi12288 Table S2) were aligned
(`aln_relaxed.py`, minimap2 sr; `post_iselect.py`: >=80% of the probe, >=92% identity) to the RefSeq v1.0 chromosome the source stated: 3,111 of 4,178 markers placed
(`snp_probe_positions_refseq_v1.tsv.gz`); `place_probe.py` placed 4,314 records (span <= 20 Mb). Together with the encoded names, 121,004 records now have a v2.1 position.
