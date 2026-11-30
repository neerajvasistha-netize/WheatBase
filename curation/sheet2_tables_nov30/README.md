# Update from Sheet2 of the owner's workbook (30 Nov 2026)

Source: `WheatTraitMap_unpositioned_records_and_missing_LOD.xlsx`, sheet "Sheet2" (16,475 rows): QTL tables summarised from the papers,
one table after another, papers in alphabetical order; "Reference:" lines and citations mark which paper a table belongs to.

1. `m1.py`/`m2.py`: split Sheet2 into tables, give headerless continuation tables the header of the table before, and use the
   reference lines as alphabetical anchors so each table can be tied to a range of first authors.
2. `m3e.py` (LOD): a record matches a table row when its QTL name equals a cell of the row (or, only next to a reference line of the
   same first author, when its markers and chromosome are in the row). LOD is read only from columns headed LOD (not "LOD interval",
   "support" or "threshold") and only from purely numeric cells; several environments give the highest value.
3. `p1.py` + `place_s2.py` (positions): markers and physical positions from the matched rows, plus the markers/positions read from the
   papers by the paper-reading pass of 26 Nov (`agents.json`, only papers that matched their citation). Markers were placed with the
   atlas marker tables, in-silico PCR and the consensus maps (same rules as `consensus_maps_nov25`); placements on the wrong arm rejected.
4. `build97.py`: checks every Sheet2 LOD value and every Sheet2 marker against the text of the paper PDF in the papers folder; values
   not found there were not used (`skipped97.json`). Writes `web/seed_ad97.json`; pangenome positions converted as before.

Result (`changes97.json`): LOD added to 230 QTL (103 from paper reading, 127 from Sheet2); positions for 105 records
(27 physical positions printed in the papers, 3 from Sheet2 tables, 75 in silico from markers).

## All resistance loci of Sheet2 (30 Nov 2026, seed_ad98.json)
- `attr3.py`: every table is tied to the paper named in the reference line that follows it ("Reference: ...", a plain citation,
  or the PDF file name), matched to the papers of Sheet1 by first author, year (±1) and title words. `val3.py` checks each table
  against the text of that paper's PDF; 75 tables whose QTL/marker names are absent from the referenced paper but present in a
  neighbouring paper were moved to that paper (for example QYr.spa tables placed under a Bian et al. 2026 reference).
- `loci3.py`: rows read with their own header (new header rows inside a table are recognised); agronomic rows (DA, PH, HD, GY...)
  dropped; one locus per paper, name and chromosome, with all markers, the highest LOD and PVE, and any physical position.
- `build98.py`: a locus already in the atlas from the same paper (same name and chromosome, the name in its notes, or a shared marker),
  or in the Tong et al. 2024 compilation, updates that record (only empty LOD, PVE, markers or position are filled); others become new
  records SH-xxxx. Rows of one paper on the same chromosome within 1 Mb are merged as one locus (redundant). Positions: the physical
  position printed in the table (RefSeq v1.0 or v2.1), otherwise markers placed by the atlas marker tables, earlier in-silico PCR,
  new in-silico PCR of published SSR primers (`epcr98.py`) and the consensus maps; placements on the wrong arm rejected.
- `changes98.json`: every record added or updated, with paper and Sheet2 locus name.

### Revision (30 Nov 2026, owner's instruction): each table follows the reference given under it
`attr4.py` ties each table to the reference row that follows it in Sheet2 (Reference line, full citation, or PDF file name),
matched to the atlas sources by DOI or by first author, year and title; a reference not yet in the atlas becomes a new source
(5: Zhou et al. 2010, Vasistha et al. 2026, Bhadana et al. 2024, Sheikh et al. 2025, Kaur et al. 2023). No table is moved to another
paper on the basis of PDF text. `loci4.py` + `build99.py` rebuild the loci from this attribution; V0095 marker corrected to Snn4.
