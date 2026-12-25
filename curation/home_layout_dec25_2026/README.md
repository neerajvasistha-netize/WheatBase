# Home layout changes, 25 Dec 2026

Applied by `apply_home_layout.py` (idempotent, run after the earlier `apply_*.py` scripts in the sibling folders).

1. The "Contribute your data" link is removed from the Welcome box. The menu-bar "+ Contribute" button and the
   Common Tasks tile "Contribute data" remain.
2. The "Loci by plant part" panel moves to the top of the Home right column, above the Reference assembly card
   (the card stays below it). The right column is 440 px wide; below 1040 px the grid collapses to one column.
3. The drawn plant is replaced by two pictures supplied by the owner: `web/img/wheat_plant.jpg` (whole plant with
   spike, leaves, stem and tillers, roots; 640 x 960) and `web/img/wheat_grain_close.jpg` (close-up of one grain;
   480 x 409). Both were converted from the owner's WebP files with Pillow (white background kept). The owner
   supplied them; their original source and licence are not recorded here, so they are credited on the page only as
   "supplied by the WheatBase owner". Confirm the rights before any public release.
4. Hover and click areas are transparent shapes drawn over the pictures: ellipses for spike and roots, thick
   transparent strokes along leaf midribs and stems, rectangles for whole plant and grain. Coordinates are in the
   1280 x 1920 pixel space of the plant picture (scaled by 560/1920). The hover and click code (`plant-js`) is unchanged.
5. The ear symbols in the Welcome box need `<g id="spk">` and `<linearGradient id="pSpk">`, which used to live inside
   the plant SVG; they are now kept in a hidden `<svg id="spkDefs">`.

Checked with Python 3.13.18, Playwright for Python 1.63.0 with Chromium 158.0.8127.88 and Node (`node --check`) at
1400, 820 and 390 px: all eight parts highlight and open their card, click opens the Locus viewer, no page errors,
29 script blocks without syntax errors.

## Cards moved (later on 25 Dec 2026)

`apply_home_cards.py` (run after `apply_home_layout.py`) moves the Reference assembly, Records by trait group and
WheatBase news cards from the right column into the empty space under "Related wheat resources" in the left column
(two columns: Reference assembly over Records by trait group, and News beside them; one column below 700 px). The right
column now holds the plant panel only.

## Biotic stress on the plant picture (25 Dec 2026)

`apply_plant_biotic.py` (run after `apply_home_layout.py` and `apply_home_cards.py`) adds "Biotic stress" as a ninth entry
of the Loci by plant part panel: a pill on the picture (label only, like Abiotic stress) and a list row. It gathers every
locus of a class whose section is Biotroph, Hemibiotroph, Necrotroph, Virus, Bacterium, Nematode or Insect (20,470 loci,
44 traits, the same figure as the Records by trait group card). The loci also stay under the plant part they affect, so
Biotic stress overlaps with the organ parts; the list note says so. Clicking it shows the biotic classes in the Locus viewer.
Rebuild order from the 12a2c1d index.html: apply_home_layout.py, apply_home_cards.py, apply_plant_biotic.py, apply_home_resources.py, then (separate folder) ../network_pdf_dec25_2026/apply_net_pdf.py.

## Related wheat resources under the plant panel (25 Dec 2026)

Owner request: manage the space and add more wheat-related resources. `apply_home_resources.py` (run after
`apply_plant_biotic.py`) takes the "Related wheat resources" block out of the left column and puts it in the right
column under "Loci by plant part", as a compact two-column grid (one column below 380 px). Ten resources: GrainGenes,
Ensembl Plants, URGI, IWGSC, KOMUGI, Gramene, Wheat Expression Browser (expVIP), WheatExp, WheatOmics, WheatIS. Every
added site was opened on 25 Dec 2026 and its purpose taken from its own front page, or for WheatIS from the Wheat Initiative
page and Sen et al. 2020 (F1000Research 9:536). CerealsDB and the Triticeae Toolbox were not added because they could not be
read in this session.

## 25 Dec 2026, later: six resources, balanced columns
Rebuild order after apply_home_resources.py (now six resources: GrainGenes, Ensembl Plants, URGI, IWGSC, KOMUGI, Gramene; owner: the last four are not required): `apply_home_trim.py` (removes the four from an older build), `apply_home_balance.py` (two news items; the left column stretches to the height of the right one), `apply_home_types.py` ("Records by type" in the Records card, counted live), then `../plant_radium_dec25_2026/apply_radium.py`. Measured at 1400, 1200, 1100, 820 and 390 px: both columns end at the same line, no horizontal scroll.

## Two more Quick Links tiles (25 Dec 2026, 16:49 request "here two hide button may also come")
`apply_home_tiles.py` adds a "miRNA finder" tile (`t:genomic:mirfind`) and a "Promoter finder" tile (`t:genomic:promo`) in front of
"Coordinate converter". Quick Links now has 20 tiles: five full rows of four (ten rows of two on phones), no empty slot.
Both tools were already in the Tools menu; only the Home tile was missing. Still reachable only from the Tools menu:
miRNA targets, Sequence toolkit, CAPS enzyme finder.
Checked with Playwright for Python 1.63.0 + Chromium 158.0.8127.88 (Python 3.13.18): grid 4 x 5 at 1400/1000/820 px, 2 x 10 at 480 and 390 px,
each new tile opens its tool pane, no page errors.

## More resources, alphabetical order (25 Dec 2026, 17:30 and 17:33)
`apply_home_more_resources.py` adds two cards to "Related wheat resources": CIMMYT genebank with Seeds of Discovery
(https://www.cimmyt.org/work/genetic-resources/) and the Wheat Pangenome Database (https://avena.pw.usda.gov/GG3pangenome/wheat/ABD/).
Both pages were opened on 25 Dec 2026 and the card text follows what they say (CIMMYT: germplasm bank and the Seeds of Discovery project;
Wheat Pangenome Database: 38 wheat varieties with BLAST, JBrowse2 and pairwise synteny). The eight cards are sorted alphabetically by name
(case-insensitive, left to right, then down), a news entry records the change, and a small CSS rule (`/*home-balance2*/`) lets the two lists of
the "Records by trait group" card share the spare height as row spacing. Run it after `apply_home_balance.py`; it can be run again safely.
Checked headless at 1400, 1200, 1100, 820 and 390 px: eight cards in two columns, both Home columns end on the same line at 1400, 1200 and 1100 px,
no horizontal scroll, no page errors, 29 inline scripts pass `node --check`.

## Two more resources and no blank band (25 Dec 2026, 17:49 and 17:50)
Owner: "fill this gap" (screenshot: blank space under the last row of resource cards) and "give some other most useful resource".
- `apply_home_more_resources.py` now also adds **Expression Atlas** (https://www.ebi.ac.uk/gxa/home, EMBL-EBI: public gene expression data,
  Triticum aestivum in its species list) and **Triticeae-GeneTribe** (http://wheat.cau.edu.cn/TGT/: connects Triticeae genome assemblies through
  their genes, 13 species and 56 assemblies, micro and macro collinearity, gene description, Gene Ontology). Both pages were opened on 25 Dec 2026.
  Ten cards, in alphabetical order, an even number so the two-column grid has no empty slot.
- `apply_home_fit.py` removes the blank band. Cause: the right column is stretched to the height of the left one, and at widths of about
  1050 to 1300 px the left column is up to 360 px taller (news and trait cards wrap onto more lines). The script chooses how many news entries are
  shown (three at least; all stay under "More news and changes") by measuring the blank space for each count, lets the resource card grid and the
  news entries share any remaining height, and re-runs on width changes, when the Home view is shown again and when the trait card is drawn.
- Checked headless (Playwright for Python 1.63.0, Chromium 158.0.8127.88) at 860 to 1800 px: blank band under the resource cards 13 px (the panel
  padding) at every width, both columns end on the same line, no horizontal scroll, no page errors, 29 inline scripts pass `node --check` (Node v22.23.5).
