# Meta-QTL, Meta-GWAS and Mega locus viewer: independent trait choices (25 Dec 2026)
Problem: the Mega locus viewer was built from the displayed Meta-QTL / Meta-GWAS results, so a trait chosen in one tool also narrowed the other.
`apply_meta_indep.py` (idempotent): the two meta tools keep an all-trait base result (`PMQ_ALL`, `PMG_ALL`) that the Mega viewer reads; a stale-run guard stops an older automatic run from overwriting a newer user run.
The Mega viewer uses the settings of the two tools above but its own trait choice. Locus IDs in the Mega viewer refer to the all-trait analysis.
Tested: Meta-QTL with Spot blotch gave 41 regions while the all-trait result stayed 1027; Meta-GWAS with one trait gave 156 regions (all-trait 1628); Mega viewer with its own trait gave 351 mega loci without changing the other two.
