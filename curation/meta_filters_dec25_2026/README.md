# Meta-QTL, Meta-GWAS, Mega locus viewer: trait, chromosome and region filters (25 Dec 2026)

Owner request (16:55): "In menu of meta-QTL, Meta-GWAs and mega locus viewer, additional button of trait menu, chromosome menu and region interval is require".

`apply_meta_filters.py` (idempotent, marker `/*meta-filters*/`) puts one filter row at the top of each of the three tools, in the same look as the Locus viewer filters:
Trait/Character (the grouped popup that was already there, moved into the row), Chromosome, From (Mb), To (Mb) (RefSeq v2.1).
Each tool has its own boxes (`pmq*`, `pmg*`, `pmi*`); nothing is shared between the three tools.

| Tool | Chromosome | Region (From/To) | Applied |
|---|---|---|---|
| Meta-QTL | analyses that chromosome only (as before) | keeps meta-QTL whose 95% CI overlaps the window | Re-run button |
| Meta-GWAS | all chromosomes are analysed, the chosen one is shown, so Bonferroni and FDR do not change | keeps regions whose LD interval overlaps the window | Re-run button |
| Mega locus viewer | shows mega loci on the chosen chromosome | keeps mega loci whose overlap interval touches the window | immediately |

From/To are enabled once a chromosome is chosen; an empty box means no limit; From larger than To is swapped.
The full results are kept (`PMQ.all`, `PMG.all`) so the cross-links (Validation through GWAS, overlapping meta-QTL), the Mega locus viewer base and the assistant's region tool
never depend on what another tool is currently showing. A line "Region filter: k of N ..." above each result says what the view holds.

Checked with Playwright for Python 1.63.0 + Chromium 158.0.8127.88 (Python 3.13.18): Meta-QTL 3B:100-300 Mb gives 9 of 66; Meta-GWAS 2B:0-200 Mb gives 26 of 1,628
(Bonferroni and FDR unchanged); Mega locus viewer 3B gives 91 of 1,330 and 3B:0-150 Mb gives 32; an empty window gives 0 rows without errors;
filtering Meta-GWAS or Meta-QTL leaves the Mega locus viewer total at 1,330; no horizontal scroll at 390 px; no page errors.
