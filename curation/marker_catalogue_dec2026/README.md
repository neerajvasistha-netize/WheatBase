# Physical marker positions from the owner's wheat marker catalogue (December 2026)

Source: `Wheat_Marker_Catalogue.xlsx` in the owner's `Downloads/Map` folder. Besides primer and consensus-map
sheets it holds three sheets of **physical** positions, taken from the published mapping of marker assays onto
the Chinese Spring pseudomolecules (IWGSC RefSeq v1.0):

| sheet | positions | source GFF |
|---|---|---|
| Physical SSR | 907 | Chinese_spring_pseudomolecules_v1.0.repeatmasked.{wmc,barc,wms,...}.ssr |
| Physical MAS | 76 | ...repeatmasked.mas.gff |
| Physical DArT | 52,709 | DArT_gbs.summary.gff, DArT_ver3, DArT_public |

After collapsing occurrences within 1 Mb: 29,669 markers carry a position, 19,898 of them a single locus.

- 137 unplaced records placed (63 wmc, 33 barc, 22 wPt, 11 numeric DArT, 6 cfd, 1 gdm, 1 gwm), each on the
  chromosome its own source stated; 328 records were left alone because the catalogue places their marker only
  on another chromosome, 6 because it gives several loci on the record's chromosome. Records are in
  `web/seed_mk03.json`, grade B, lifted to RefSeq v2.1 and the 13 cultivars.
- 15,121 positions added to `data/markerpos_all.json.gz` (markers with more than three loci left out).
- 58,462 single-locus markers added to `web/markers_lite.json`, the table the page's marker tools read, so
  wmc, barc, wPt and the numeric DArT markers now resolve there (181,156 entries, 238,074 lookup keys).

Still unplaced and needing other sources: records naming TraesCS gene models (2,043 - these could be placed
from the gene annotation), Affymetrix `AFFX`/`AX-` probes not in the table, and numeric or `chr...` SNP names
from GBS tables.

## Gene-model placement (23 Dec 2026)
`curation/gene_model_positions_dec2026.py`: 2,738 chromosome-only records whose marker or locus field names an IWGSC gene model (..02G, or ..03G mapped back to ..02G) were placed at the gene's RefSeq v1.0 position (v2.1 and the 13 cultivars lifted from it), only where the gene lies on the chromosome the source stated (150 left alone). Records with a v2.1 position: 104,990 of 158,578 (was 102,252). Still without a position (53,588): Axiom AX- probes 9.2k, no marker given 15.4k, QTL named by flanking markers or by name only, DArT/GBS tags, Kukri/Excalibur/BobWhite/wsnp names missing from the marker table, ..01G gene IDs.

## Marker tables, sequences and primers from the Map folder (23 Dec 2026)
Scripts: `curation/marker_tables_dec2026/build_tables.py` (tables), `prepare.py`, `run_chr.py`, `place_catalogue.py` (this folder).
Run order: `prepare.py` (queries for still-unplaced records) -> `run_chr.py` (one pass over each of the 21 IWGSC RefSeq v1.0
chromosomes, downloaded from Ensembl Plants) -> `place_catalogue.py <dump_dir> <scratch_dir> [--apply]` -> `relift.py`.

Position sources used, each only where the marker lies on the chromosome the record's own source stated (multi-marker
spans up to 20 Mb; a marker with loci more than 10 Mb apart is skipped):
- WM-800 SNP map (File_D, 27,006 markers, RefSeq v1.0). Checked against the Axiom 660K table: 4,621 of 4,825 shared AX markers agree.
- QTL hotspot flanking-marker table (Table S2, 140 markers).
- `Wheat_Marker_Catalogue.xlsx` sheets Physical SSR, Physical MAS and Physical DArT (764 rows for markers of unplaced records).
- Sequence alignment (mappy, short-read preset) of the catalogue's Consensus 90K, DArT and PCR sequences (1,661 queries; hit kept
  at >=80% of the sequence and >=92% identity, best hit within 2 of the next, hits more than 2 Mb apart treated as ambiguous): 78 records.
- In-silico PCR of 326 additional SSR primer pairs (durum consensus Table S2, catalogue SSR and SSR reference sheets, BARC),
  3' 15-mer exact match with partner 50-1,500 bp: 198 records (grade B).

Rejected: the positions in the Sci Rep MOESM2 Table S3 (113,963 markers). Against the Axiom 660K they agree for only 71,748 of 112,929
shared markers (35,847 on the same chromosome but a median 407 kb away, 5,334 on another chromosome), so they were not used.

Result: **1,119 records placed** (1,134 record copies; WM-800 458, Physical SSR 360, in-silico PCR 198, sequence alignment 78,
Physical DArT 23, hotspot table 2), all lifted to RefSeq v2.1 and the 13 cultivars. Left alone: 894 whose marker the files place only on
another chromosome or not at all, 91 whose span exceeds 20 Mb, 10 whose marker has loci more than 10 Mb apart.
Records with a v2.1 position: 121,004 -> 122,123 of 158,578. The curation note on each record reads "(marker file placement, Dec 2026)".
Intermediate results (`results_dec2026/`): `phys_positions.tsv`, `primers_new.json` (+ `_src`), `q.fa.gz`, `chromosome_scan_hits.tar.gz`.
