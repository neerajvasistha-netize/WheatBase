# Round 10 (30 Dec 2026): the records still in the umbrella class "Grain quality"

After round 9 the class "Grain quality" still held 262 records from 56 sources (page count, 30 Dec 2026, 18:58 IST). Every one of them was read against its source paper
(text from pdftotext 24.02.0 in the container and 22.02.0 on the owner's Mac; tables read by eye). Same rule as rounds 5 and 9: a record gets the single trait that the paper prints for
its table row or block; a locus listed for several traits gets further records `<id>-t2`, `-t3`; stored PVE or statistics that disagree with the paper are noted, not changed.

- `r10_curated.py`: every decision `D` (atlas id, source, class, trait as printed, how read, why an earlier class is corrected, extra note, classes it may come from) and the flags `FL`.
- `apply_r10.py`: dry run by default, `--apply` writes the seed files, adds new classes to `DIS` in index.html and writes the flag note on the records in `FL`.
- `quote_check_r10.py` / `quote_check_r10.csv`: each trait named in a decision is looked up in the paper's text (68 of 68 found).
- `apply_remove_flagged_r10.py`: removes the records in `FL` (owner's request, 30 Dec 2026, 19:36 IST: "remove 118 flagged records"). Only records that carry the round-10 flag are removed.
  `removed_flagged_r10.csv` lists them with the reason; `removed_flagged_r10.json.gz` holds the complete records (all seed-file copies) so they can be put back.
- `decisions_r10.csv`, `trait_to_class_map_r10.csv`, `flagged_not_changed_r10.csv`, `duplicates_not_created_r10.csv`, `possible_duplicates_kept_r10.csv`, `pa_left_r10.json`: outputs of the apply step.
- `show_r10.py`, `cls.py`, `ids_r10.py`: helpers.

Result: 144 records were given the trait the paper prints (6 of them corrected from a wrong earlier class), 12 locus records were split into extra records (13 new records, 1 duplicate not created),
and 10 new classes were added: Particle size index, Farinograph development time, Farinograph stability time, Alveograph tenacity, Alveograph extensibility, Alveograph configuration ratio,
Damaged starch content (Quality); Maximum tiller number in spring (Agronomic); Grain arsenic (As) (Micronutrient); Grain width-to-length ratio (Grain).
118 records were not trait loci of their paper (text fragments, sentences from the Discussion, loci cited from other papers, multi-trait clusters and meta-QTL hotspots, linkage-disequilibrium and map-probe rows,
tables that list no trait) and were removed; the reason for each is in `removed_flagged_r10.csv`.

Left in "Grain quality": one record, EXB077519 (DellaPenna 2006, flagged on 30 Dec 2026; see `../dellapenna2006_dec30_2026/`), pending the owner's decision.
14 papers have no locus record left; their paper entries (`PA_...`) are still in the papers list: see `papers_without_records_r10.csv`.
