# VIGS / HIGS compatible design and CRISPR site finder (25 Dec 2026)

Two new tools in Genomic tools. Files: `tools.js` (code), `panes.html` (the two panes), `apply_tools.py` (adds both to `web/index.html`, idempotent),
`validate_tools.py` (independent Python reference compared with the page code).

## VIGS / HIGS compatible design
Input: a target sequence (FASTA or plain). The tool scans every window of the chosen length (default 300 nt) and scores it:
- off-target hits: every 21-nt k-mer of the window is searched in the comparison sequences with 0, 1 or 2 mismatches (pigeonhole index);
- GC content, homopolymer runs and restriction sites that would interfere with cloning (penalties);
- an siRNA-friendly score from the rules of Ui-Tei et al. 2004 (Nucleic Acids Res 32:936-948). These rules come from mammalian cells; for plants the score is a heuristic only;
- greedy selection of non-overlapping best windows, end-anchored primers with the same thermodynamic model as the PCR tool, CSV and SVG profile.

## CRISPR site finder
PAM types: SpCas9 NGG, SpG/SpRY-like NG, SaCas9 NNGRRT, Cas12a TTTV, both strands. Off-target search up to 3 mismatches in the target and comparison sequences,
U6/U3 promoter start handling (leading G), exon-only filter, gene loader by TraesCS ID (website only). Score is rule based (no activity model).

## Limits
No genome-wide off-target search (only the sequences supplied); no trained activity model; the siRNA metric is a mammalian-derived heuristic.
On the Claude page the gene loader shows a note that points to the website (the page cannot fetch other sites there).

## Validation
`validate_tools.py` reimplements the scoring in Python and compares it with the page code on the same inputs: all checks passed.
Tools used: Python 3.13.18, Playwright for Python 1.63.0 with Chromium 158.0.8127.88.
