# LD and haplotype viewer (WheatBase, 28 Dec 2026)

New tool in the Genetic tools (`#tp-ldv` in `web/index.html`; code block "LD and haplotype viewer" before `/* vgcr:start */`).
It reads the user's own genotype file (VCF, VCF.gz, HapMap or a table) in the browser, because the atlas holds locus positions but no genotypes,
and draws a Haploview-style triangle with the atlas loci of the window above it.

Files here are the pure (no DOM) parts of the page code, kept for testing:
- `core.js`: pair statistics (D', r2, LOD, chi-square p, 90% interval of D'), blocks (Gabriel et al. 2002 confidence-interval rule),
  haplotype counts, multi-locus permutation test.
- `parse.js`: reading VCF, HapMap and tables (lazy: lines are indexed once, only the chosen window is decoded).
- `test_core.js`, `test_parse.js`: node tests; `validate_vs_numpy.py`: independent numpy/scipy recomputation.

Validation (28 Dec 2026): 91 pairs (14 markers, 120 inbred lines, 5% noise, 4% missing, synthetic) compared between core.js and numpy 2.5.3 / scipy 1.18.1
(Python 3.13.18; node v22.23.5): largest absolute differences D' 3.0e-8, r2 3.0e-8, LOD 8.4e-7, log10 p 3.5e-12, CI limits 2.9e-8.
The same genotypes were read back correctly from VCF, HapMap, 0/2 table, 0/1 table and nucleotide table.
Haploview itself was not run, so agreement with Haploview output is not verified.

Method references: Barrett et al. 2005, Bioinformatics 21(2):263-265 (doi 10.1093/bioinformatics/bth457); Gabriel et al. 2002, Science 296(5576):2225-2229.
Heterozygous calls are set to missing (inbred lines assumed). The multi-locus test uses 2,000 shuffles of each marker across lines, seed 12345.

## Chromosome and interval (28 Dec 2026)
The chromosome menu always lists all 21 wheat chromosomes (with the marker count, or "none in this file"). Any interval can be typed, "Whole chromosome" fills From and To with the first and last marker, and a chromosome with no markers in the file gives a plain message. The simulated example now carries 96 markers on each of the 21 chromosomes.
