# Round 9 (30 Dec 2026): traits read from the downloaded papers

The owner downloaded the papers behind the records that were still in umbrella trait classes (list: `WheatBase_unresolved_trait_references.xlsx`,
papers in `~/Downloads/WheatBase_Papers_unresolved/<DOI with / as _>/Paper.pdf`). Text was extracted with poppler pdftotext 22.02.0 (`-layout`, run in the Claude Science VM on the
owner's Mac) and the loci tables were read by eye. A record gets the single trait that the paper prints for its table row or block
(same rule as round 5); where the table row holds several traits and the record's stored value is the cell of one of them, the cell was matched
(Breseghello and Sorrells 2006 Tables 5 and 6; Bektas et al. 2020 Table 3), and the decision says so.

- `r9_curated.py`: every decision (atlas id, source, class, trait as printed, how read, why an earlier class is corrected, extra note) and the records left as they are.
- `apply_r9.py`: dry run by default, `--apply` writes the seed files and adds new classes to `DIS` in index.html (engine of round 5: record keeps its id and first trait,
  further traits become `<id>-t2`, `-t3`; PA_ paper entries are set when a paper ends in one class).
- `quote_check_r9.py` / `quote_check_r9.csv`: each trait definition used is looked up in the paper's text (37 of 37 found).
- `decisions_r9.csv`, `trait_to_class_map_r9.csv`, `left_unchanged_r9.csv`, `possible_duplicates_kept_r9.csv`, `pa_left_r9.json`: outputs.
- `show_r9.py`, `cls.py`: helpers (print a source's umbrella-class records; search class names).

Result: 102 records given their trait, 13 corrected (earlier round had put them in a wrong class: Lin et al. 2021 QGns per spikelet, Turner et al. 2004 Table 1 protein rows,
Bektas et al. 2020 deep root weight, Breseghello and Sorrells 2006 Table 6 milling traits, Campbell et al. 2001 flour protein rows), 13 new records (a locus the paper lists for several traits,
Suliman et al. 2021), 6 new classes: Root hair length, Deep root weight (Root); Copper tolerance (Abiotic); Alveograph strength, Friability, Gliadin polypeptides (Quality).

Not changed: see `left_unchanged_r9.csv` (TaTB1 candidate genes; marker IWB23253 that sits in several QTL rows; the Nigro et al. 2017 candidate-gene SNP rows, which have no trait in the table;
one Campbell et al. 2001 record whose locus is not in Table 1) and three papers whose PDF is not downloaded yet.

Stored PVE or statistics that are not PVE or LOD of the locus (the paper's own table cells were identified): Bektas et al. 2020 (four stored PVE are the Additive column),
Breseghello and Sorrells 2006 (a map position and P-values of other traits), Redaelli et al. 1994 (34.0 and 5.0 are fragments of the 6D row of Table 2). They are stated in each record's note; the values are not changed.
