# WheatBase stability pass, 24 Dec 2026

Click-through of every section and button, a check of the database load path, and fixes for what turned up.
All scripts are Playwright (Node) and expect `web/` served on 127.0.0.1:8781 (the committed version on 8782 for the
before/after comparisons). Run headless with `--disable-gpu` (see "Test notes").

## Fixed
- About page: the "How to contribute" heading was swallowed by a broken closing `</ul>` tag and showed as plain text inside the list.
- Gene search and every gene table (Genes of a region, Homologs, Annotate, Candidate gene mapping): the number of atlas loci near
  each gene was found by scanning all 159,551 records for every gene row (Gene search froze the page for about 36 s). A sorted
  index per chromosome is now built once and rebuilt when records are replaced or edited. Gene search: 36 s to 0.3 s. Output identical
  on 1,650 test queries (`check_locinear_identical.js`).
- Meta-QTL, Meta-GWAS, Meta-integration: the notes that decide a record's position basis (interpolated or not) arrive after first paint.
  A run made before they arrived was never repeated, so opening the pane in the first seconds gave a different Meta-QTL set
  (same 998 loci, different values) than opening it later. The runs are now repeated once when the notes have loaded
  (`check_meta_early_vs_late.js`: early and late runs now give the same result).
- Meta-QTL fit: same arithmetic in the same order, so the 21-chromosome result is identical to the digit (`check_metaqtl_identical.js`), but
  faster (exp() skipped where it is exactly 0, one block of memory, one pass in the M-step): full re-run 43 s to 16 s on the 2-core test machine.
  The fit now hands control back to the page after every model size, so the page stays responsive during the run (longest block about 1 s, was 5.9 s).
- Meta-GWAS region search: sliding window instead of rebuilding a set for every association (identical 1,634 regions, `check_metagwas_identical.js`).
- Record drawer: the loci of the whole atlas and the records near the opened one were recomputed on every open (about 0.65 s median). They
  are now built once per record set and assembly, and the list of assemblies is cached. Drawer text identical on 120 records on two
  assemblies (`check_drawer_identical.js`); median open 0.65 s to 0.06 s. The first open after loading still builds the index (about 0.6 s).

## Checked, no change needed
- Click-through (`crawl_sections.js`) of Browse, Region, Fine map, Sequence, Papers, Downloads (except the 130-300 MB exports, tested one per fresh page),
  About and every tool pane: no script errors, no failed requests, no "undefined/NaN/[object Object]" in the output.
- Only console note: `genome/v2.1/<chr>.seq` returns 404 on the website; it is an optional file and the page falls back to the stored 6 kb sequences / NCBI.
- Downloads of the big CSV/JSON exports take 1.5-3 s with a peak heap of 470-800 MB each; all work when run one at a time.

## Test notes
- A headless Chromium with software GL showed an 18 s gap before the second animation frame after clicking "Major genes explorer".
  With `--disable-gpu` the same click paints in 0.1 s and the pane is only 343 nodes, so this is the test browser, not the page.
- Tests that compare Meta results must wait for `__FAST.detDone` first (the notes arrive in the background).
