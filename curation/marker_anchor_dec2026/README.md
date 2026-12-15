# SSR marker sequences mapped to RefSeq v1.0 (December 2026)

Source: `Wheat_SSR_RefMap_110101.csv` from the owner's `Downloads/Map` folder - the GrainGenes wheat SSR
reference map list, 4,172 rows of marker name and sequence covering gpw, cfb, WMS (= Xgwm), cfe, cfd, cfa,
WMM, NW, PSP, DW and gpb. The list writes marker names without the leading X, and Xgwm appears as WMS.

Two sequences are given for most markers - they are the primer pair - so the scan treats them as such:

- `anchor_scan.py` finds every exact occurrence of each sequence on both strands of one chromosome
  (Aho-Corasick over the streamed Ensembl Plants FASTA, same approach as the in-silico PCR scan).
- `place_anchor.py` pairs occurrences on opposite strands 50-1500 bp apart into a product; a marker with a
  single sequence is only anchored by its exact match. Occurrences within 1 Mb count as one locus.

Results (2,157 markers, 4,155 sequences, all 22 RefSeq v1.0 sequences scanned):

- 2,068 markers match the genome somewhere; 1,543 resolve as a primer-pair product.
- 1,568 markers resolve to exactly one locus, 221 to two, and 129 were dropped as too repetitive
  (more than six loci).
- 96 unplaced records placed: 58 from a product (grade B), 38 from a unique sequence match (grade C),
  each on the chromosome the source itself stated. 171 records were left alone because their marker matches
  only another chromosome, and one because its marker gives several loci on the record's own chromosome.
- 1,947 positions added to `data/markerpos_all.json.gz`, which will place records imported later.

The records are in `web/seed_mk02.json`, listed after `seed_mk01.json` in index.html's seed list.
