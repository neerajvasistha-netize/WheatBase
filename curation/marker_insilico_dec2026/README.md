# Genome-wide in-silico PCR of published SSR primers (December 2026)

The owner supplied `SSR_marker_sequences.xlsx` (Downloads/Map) with forward and reverse primers for the atlas's
unplaced SSR markers, plus the full GWM (IPK, US patent 6720137) and BARC (USDA-ARS) primer lists. The
sequences matched the lists already in `curation/marker_insilico_nov2026/` exactly, but those were only ever run
on a few target chromosomes. With the December bulk import the atlas had 42,577 unplaced records, 29,740 of them
naming a marker, so all 508 primer pairs (GWM 278, BARC 168, WMC 58, 4 others)
were run against all 22 IWGSC RefSeq v1.0 sequences.

- `epcr.py` - the scan (each primer located by its 3' 15 bases, partner 50-1500 bp away in the opposite orientation)
- `primers_all.json` - the primer pairs scanned
- `products_refseq_v1.json` - every product found: 2712 products for 437 markers
- `place_epcr.py` - how records were placed, `epcr_ambiguous.json` - the ones left alone

Results: 437 of 508 pairs amplify somewhere in Chinese Spring.
427 records placed (243 GWM, 143 BARC, 41 WMC), 3 left unplaced because their marker gives several products more
than 10 Mb apart on the record's own chromosome. A product on another chromosome never moves a record: the atlas
keeps the chromosome the source stated. New unique products were added to `data/markerpos_all.json.gz`
(2,364 positions).

A further 545 records were placed from positions the atlas marker table already held (90K/35K/660K SNP maps and
the curated SSR positions), where the marker's position sits on the record's own chromosome; markers more than
30 Mb apart on the same record fall back to the first marker. Both sets are in `web/seed_mk01.json`
(970 records, grade B for in-silico PCR, grade C from the marker table), listed last in index.html's seed list so
they override the records the import files carry.
