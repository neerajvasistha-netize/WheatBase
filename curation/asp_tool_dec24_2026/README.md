# Allele-specific primer design tool (24 December 2026)

The Genomic tools menu entry "KASP primer design" was replaced by "Allele-specific primer design" (`web/index.html`: tab and pane `asp`, designer `designASP`, runner `runASP`). The CAPS enzyme finder and the standard primer design are unchanged.

## What the tool does
- Input: flanking sequence with the SNP written `...ACGT[A/G]ACGT...`, target Tm, product size range (default 60 to 300 bp).
- For each strand: two allele-specific primers whose 3' base is the SNP allele (18 to 30 nt, Tm closest to the target), and one common primer on the other strand inside the product range.
- Optional second mismatch: base 3 from the 3' end, or base 2 for C/G SNPs (the site rule of Liu et al. 2012, Plant Methods 8:34, doi:10.1186/1746-4811-8-34). The paper's table of best substituted bases could not be read in full from the open text, so the tool lists all three substitutions and does not rank them. If the table is supplied, a ranked "best primer per SNP type" can be added.
- Tm: nearest-neighbour model already used by the page (SantaLucia 1998 parameters, 50 mM Na+, 0.25 uM primer).
- No genome-wide specificity check; the page tells the user to check the A, B and D homoeologs with the Genome browser and BLAST tool.

## Test (`asp_test.py`)
Runs the page headless, designs primers for the 12 allele pairs on random flanks (168 designs), and checks independently in Python that the 3' base is the allele, the primer matches the flank, the common primer is the reverse complement of the product end, the product size is inside the limits, the mismatch variants differ from the primer at exactly the expected base, and the site rule holds; then opens the pane through the page route, loads the example, and confirms the CAPS finder still runs. Result: 168 designs, 0 failures, no page errors.

## Tools and versions used
Python 3.13.18 (`python3 -I --version`), Playwright for Python 1.63.0, Chromium 158.0.8127.88, Node.js v22.23.5, git 2.43.0. Citation checked with Crossref (REST API, through the sci-core-lit-review helpers of the claude-science plugin 0.7.74): the DOI resolves, is not retracted and has no correction notices. The paper text was read through the web fetch tool's summaries of the PMC and publisher pages, not as the full text.
