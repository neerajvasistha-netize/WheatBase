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
