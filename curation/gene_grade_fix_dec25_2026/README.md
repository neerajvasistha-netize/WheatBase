# Gene-ID records: grade and class (25 Dec 2026)

Request: records such as TraesCS1D02G009500, TraesCS1D02G009800, TraesCS1D02G010000 and TraesCS1D02G010200 are genes. They
must have a place, must be found by Gene search and Candidate gene mapping, and must not be shown with MTAs, QTL, QTN or
major genes.

## What was wrong
- 2,740 of these records had been placed at the position of their gene model (24 Dec 2026, `curation/gene_model_positions_dec2026.py`)
  but kept grade D ("chromosome arm or bin only, not drawn"), so the page still described them as unplaced.
- Their class was the class of the table they came from (MTA 5,324, QTL 327, CG 258 in 25 seed files), so they were drawn,
  counted and analysed as GWAS markers, QTL and cloned genes (Meta-QTL, Meta-GWAS, class statistics).
- Gene search listed atlas loci within 1 Mb in file order, so the gene's own record was hidden behind the first few; Candidate gene
  mapping had no link between a gene and the records that name it.

## What was done
1. `raise_gene_grades.py`: grade D to B for 2,789 records that carry a position and either carry the "gene model position, Dec 2026"
   note or have a gene-model ID as locus name or marker (B is the grade of the 3,031 owner-workbook gene-ID records that came with
   a position). The 53 hand-curated "arm only" bin records stay at D. Log: `grade_raised_log.csv`.
2. `classify_gene_records.py`: records whose whole locus name is a gene-model ID (5,906 records, 5,909 copies in the seed files)
   get the new class **TG** (trait-linked gene, gene-model ID only). Real locus names that merely contain a gene ID
   (QFhb.haas-2DL (TraesCS...), Stb6 with marker TraesCS...) are untouched. Old class in `classified_log.csv`
   (set the class back from that file to undo).
3. `web/index.html`:
   - class TG added to the class menu, edit form, statistics labels and the GFF export (as "gene");
   - Gene search and Candidate gene mapping list "records naming this gene" first (found by gene ID in locus name or marker);
     several reports of the same name are one link with the report count; the CSV of Gene search has a new column;
   - TG records are not part of the evidence density of Candidate gene mapping and not listed as nearby loci;
   - Meta-QTL, Meta-GWAS, the Major genes explorer and the other locus analyses select by class, so they do not see TG.
4. Bundles rebuilt (`curation/fastload_dec2026/build_core.py`); only `fast/core01..08.json` changed.

## Checks (headless Chromium, Playwright for Python 1.63.0, Chromium 158.0.8127.88)
- 159,820 records; bundles equal the seed dump field by field (0 mismatches).
- Classes: MTA 103,802, QTL 41,781, QTN 7,052, TG 5,906, DG 1,149, CG 89, SG 36, MQTL 3, BSA 2.
- Gene search for each of the four genes: the record is listed first as "Named by this gene"; its drawer shows class TG, grade B.
- Meta-QTL: 999 clusters from 19,727 loci; Meta-GWAS: 1,621 regions; no page errors.

## Second step (owner's go-ahead, 25 Dec 2026): grade C for marker-placed records
`raise_marker_grades.py <dump dir>`: 8,701 records (8,712 seed copies) that carry a position from a placement script but were still
grade D are now grade C, the grade those scripts give a record they place. By method: SNP probe alignment 3,639, position taken from
the marker name 3,182, marker file placement 1,036, DArT tag alignment 599, Axiom probe position 256. Only records that are grade D
with a position in the loaded page were touched (a record id can sit in several seed files). Log: `grade_C_raised_log.csv`.
53 records that have a position stay at D (`kept_at_D.csv`): two "arm only" bin records (Tsc1 1AS, FCR 5DL region) and 51 hand-curated,
auto-placed or table-derived records whose note names none of the placement methods; they need a look by the owner.

Result (headless Chromium 158.0.8127.88, Playwright for Python 1.63.0): grades A 4,523, B 77,617, C 42,498, D 35,182 (none of the
D records except those 53 has a position); bundles equal the seed dump (0 mismatches); Meta-QTL 1,027 clusters from 22,472 loci,
Meta-GWAS 1,629 regions; no page errors.
