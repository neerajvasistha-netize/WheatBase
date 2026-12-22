# Searchable trait pickers (22 Dec 2026)

The owner reported that the full trait list appeared only in the records section, not in the genetic
tools. That was accurate, and the cause was two different things.

**The meta tools already had every trait, but as a wall of checkboxes.** Meta-QTL, Meta-GWAS and the
Mega locus viewer each render one checkbox per trait class. With 165 classes that is 495 checkboxes
across the three tools, in one long unsorted-looking run, with no way to find a trait except to read
every label.

**The other tools are scoped to their own data, which is correct but was invisible.** The Major genes
explorer offers 55 traits because that is what its gene catalogue covers; the R genes catalogue 22;
the three expression tools 15 or 16, being limited to the diseases in `expr_degs.json`; the papers
filter 118, built from each paper's primary topic. Only Downloads, built straight from the records,
offered all 165. Listing all 165 everywhere would offer choices that return nothing, so the scopes
stay and are now searchable instead.

## What was added

One self-contained block at the end of index.html, after the existing `tTab` wrapper. It is
idempotent and touches no existing function.

* A checkbox wall gets a filter field, a live count ("5 of 165 ticked", or "165 traits, none ticked
  (all are used)"), and **tick all shown** and **clear** buttons. Typing `rust` narrows 165 labels to
  5, and **tick all shown** then selects exactly those 5. The checkboxes remain the source of truth
  that `runPMQ`, `runPMG` and `runPMI` read, so no analysis code changed.
* A select with 10 or more options gets a type-to-search field beside it. It caches the full option
  list once and rebuilds the options on each keystroke, keeping the current value when it survives
  the filter, so every existing `$("#mgDis").value` style read still works untouched.
* Options arrive late in some panes, because the expression tools fetch their dataset when their tab
  first opens. Each trigger therefore schedules passes at 120 ms, 900 ms, 2.6 s and 6 s, and a select
  with too few options yet is left unwired so a later pass still catches it.

## Verified on a headless load

All three checkbox walls carry a filter and 165 labels. All seven selects carry a search field and
restore their full list when it is cleared: Major genes 56, R genes 23, papers 119, downloads 166,
and the three expression selects 16, 15 and 16. Filtering on `rust` and clearing again leaves each
list as it was. No page errors.

## Two small things noticed in passing, not changed

* The papers filter held two blank options, with empty value and empty label, from papers whose
  `disease` field is empty. The search field drops them, which is why that list reads 117 after a
  search round-trip rather than 119.
* The same filter lists both `Aluminium toxicity` and `Aluminum Tolerance`, which are one trait under
  two spellings in the paper entries. Worth merging when the paper list is next tidied.
