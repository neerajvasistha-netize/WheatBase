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
