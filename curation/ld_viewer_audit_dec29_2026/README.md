# Audit of the LD and haplotype viewer (29 Dec 2026)

Audit of the Genetic tools pane "LD and haplotype viewer" (added 28 Dec 2026). The page code was compared with independent
implementations; the corrections went into `web/index.html` (viewer version 1.1).

## What was checked and found correct
- Pairwise statistics (N, D, r², D′, LOD, χ², p): 3,000 random pairs with missing data against an independent Python
  calculation (`check_pairs.py`, `ref.py`); largest difference LOD 2.8e-14, p 9e-12 (relative).
- Multi-locus test (G statistic, haplotype counts, permutation p): independent calculation for 2, 3 and 5 markers; for two markers
  G = 2·ln10·LOD exactly; 400 runs under independence gave P(p ≤ 0.05) of 0.035 (k = 2) and 0.060 (k = 3).
- File reading: table, table.gz, VCF, VCF.gz and HapMap of the same 96 markers give identical results (96 markers, 4,560 pairs,
  3,100 significant, identical blocks); BOM, CRLF, delimiters, chromosome names, phased and haploid VCF.
- In the browser: tooltips equal the stored values, PNG and CSV downloads are valid, atlas overlay equals an independent filter of
  the records (151 of 151, none missing or extra), v1.0 conversion round trip.

## Faults found and corrected
| # | Fault | Correction |
|---|---|---|
| 1 | 90% interval of D′ one 0.01 step too narrow on each side compared with Haploview and PLINK (`blox.cpp`); 182 of 3,000 test pairs were classed differently as strong LD | limits now as in Haploview and PLINK (lower: one step below the 5% tail, upper: one step above, at most 1.00) |
| 2 | block fraction "at least 95%" | "more than 95%", as in Haploview and PLINK |
| 3 | block rule differed from the cited method for 2-, 3- and 4-marker blocks (ten windows: page 9 two- and 6 three-marker blocks, Haploview with its length limits 1 and 0) | exact Haploview rule (cut-offs 0.80 / 0.50 / 0.70 inside the block, minimum informative pairs 1 / 3 / 6); its 20 kb and 30 kb length limits for two- and three-marker blocks are not applied (human SNP density); stated in the method text. 14 of 14 windows equal an independent port of `blox.cpp` without those limits (`check_blocks.py`) |
| 4 | VCF indels (single ALT) were read as markers although the pane says they are skipped; sites without GT were dropped silently | only A/C/G/T SNPs with one ALT are read; ALT "." counted monomorphic; sites without GT counted and reported; polyploid GT such as 0/0/0/1 is heterozygous |
| 5 | fractional dosages (0.9) were cut to 0 (Int8Array) | non-integers set to missing and counted |
| 6 | nucleotide table whose first call in a row was an IUPAC code or NN lost the whole row; A/G and A\|G not read | `ldNuc` reads A, AA, A/A, A\|A, AG, A/G, A\|G and IUPAC codes (heterozygous = missing) |
| 7 | quoted marker names kept their quotes | quotes stripped |
| 8 | black dots for significant pairs were not drawn above 192 markers, including the default 200 | drawn at every size (checked at 100, 200 and 300 markers) |
| 9 | line counts held in Int16 (overflow above 32,767 lines); failure message did not say that heterozygous or fractional calls were removed | Int32; message states the counts and the 0/1/2 rule |
| 10 | label "60 markers or fewer" for printed values (applies up to 64) | label corrected |

## Not changed (judgement calls)
- Atlas loci are drawn for the span of the first to the last marker drawn, not for the typed window; loci whose v1.0 conversion
  fails are left out silently.
- A marker called B3 would be shadowed by block B3 in the multi-locus box; duplicate marker names resolve to the last one.
- Heterozygous calls are always set to missing (inbred lines assumed), stated in the pane.

## Running the scripts
`python3 extract_core.py` writes `ldcore.js` from `web/index.html`; `node mk_example.js` writes the simulated example
(`example.tsv`); then `python3 check_pairs.py`, `python3 check_blocks.py`, `node test_parser.js`.
