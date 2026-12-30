# Guan et al. 2020: candidate-gene notes (30 Dec 2026)

Source: Guan et al. (2020) Theor Appl Genet 133:2639-2653, doi 10.1007/s00122-020-03622-z (main PDF supplied by the owner, 30 Dec 2026;
read with pdftotext 24.02.0, poppler, in the container).

The nine records SX-G0006 .. SX-G0014 are the wheat orthologues (Table S8) of nine cloned rice chromosome 3 grain-shape genes that lie in the
4B QTL interval (28.69-586.46 Mb). The paper (Discussion, pp. 2649-2650) says:

- the nine genes might be the candidate genes of the 4B QTL cluster; no consistent differential expression was found among them between the two NIL pairs;
- no sequence difference between the parents ND3338 and JD6 (whole-genome resequencing data, data not shown) was found for TraesCS4B02G152700, TraesCS4B02G221000,
  TraesCS4B02G231000 and TraesCS4B02G236200, so these four are "not likely the candidate genes";
- more detailed studies are needed to validate whether the remaining five (TraesCS4B02G044600, TraesCS4B02G181700, TraesCS4B02G272300, TraesCS4B02G287900,
  TraesCS4B02G292300) are true candidate genes.

`apply_guan_notes.py` adds exactly these statements to the `note`, `evidence` and `curation` fields of the nine records in `web/seed_sx18.json`.
The trait class (Thousand grain weight, the trait of the QTL cluster named in the abstract), the gene IDs and the positions are unchanged; the nine gene IDs in the
atlas match the nine IDs in the paper. The fast bundles were rebuilt afterwards (160,430 records; only these nine records differ in the detail files;
Meta-QTL 968 clusters / 12,918 collapsed loci and Meta-GWAS 1,626 regions unchanged).
