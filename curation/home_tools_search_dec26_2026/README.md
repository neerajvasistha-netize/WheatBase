# Home tools, icons, Map viewer and search (26 Dec 2026)

Owner request (26 Dec 2026): modernise the old-fashioned icons on the Home buttons; let the search bar find anything;
group the Home tool buttons into Genetic tools and Genomic tools; rename "Locus viewer" to "Map viewer".

## What changed (all in `web/index.html`)
1. **Map viewer.** "Locus viewer" is now "Map viewer" in the tiles, links, buttons, page heading, Tools menu (`TG`), tour and plant-panel texts
   and news. "Mega locus viewer" keeps its name; internal ids (`#locus`, `v:locus`, `data-gid="locus"`) are unchanged so bookmarks still work.
2. **Icons.** The gradient squircles with white outline icons were replaced by a hidden SVG sprite (`#mgSprite`, 36 duotone line symbols,
   `<symbol id="mgi-...">`) drawn as soft tinted tiles that fill with the category colour on hover. Colours: Genetic tools emerald, Genomic tools
   cerulean, Key Resources amber, Common Tasks coral; separate dark-theme values. Each tool has its own metaphor (folded map, staggered
   intervals, Manhattan dots, layers, magnifier over a gene arrow, ruler, map pin, tag, star, DNA helix, sequence sheet, exon-intron gene,
   opposing primers on a template, scissors, crosshair, heat grid, sorted bars, network, hairpin, target, bent arrow, leaf, swap arrows).
3. **Home tools grouped.** Quick Links now has two headed sections, in the same order as the Tools menu:
   Genetic tools (9: Map viewer, Meta-QTL, Meta-GWAS, Genomic interval search, Candidate gene mapping, Marker mapping, Annotate GWAS/QTL hits,
   Major genes explorer, Mega locus viewer) and Genomic tools (14: Genome browser and BLAST, Sequence toolkit, Genes, PCR primer design,
   CAPS enzyme finder, Coordinate converter, Enrichment, Network and response map, In-silico expression, miRNA finder, miRNA targets,
   Promoter finder, VIGS / HIGS design, CRISPR site finder). Sequence toolkit, CAPS enzyme finder and miRNA targets had no Home tile before.
   Tile grid is `auto-fill` (5 columns at desktop width, 2 on phones).
4. **Search everything.** The header search has a new default scope "Everything" (the other scopes remain). While typing it lists, grouped:
   tools and pages (with extra search words, e.g. "primer", "blast", "liftover"), traits with record counts, named and cloned genes,
   loci and records (name, marker, source and trait match), papers in the atlas (from the source list) and in Papers to curate, a Genome browser
   lookup and the assistant. Enter opens the best match: region or TraesCS id goes to the Genome browser, a question to the assistant,
   a record match to the Map viewer, otherwise a trait, tool, papers list or the Genome browser. Arrow keys move through the list.
   Code: `hsall_block.html` (inserted before `</body>`), plus `window.WTM_go` and the `all` branch in the Home script's `search()`.

## Check
`headless_check.py` (Playwright) opens every Home tile through `WTM_go`, and runs the search flows; no page errors; 160,065 records loaded.
Tools: Python 3.13, Playwright for Python 1.63.0 with Chromium 158.0.8127.88, git 2.43.0.
