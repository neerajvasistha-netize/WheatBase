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
Rebuild order from the 12a2c1d index.html: apply_home_layout.py, apply_home_cards.py, apply_plant_biotic.py.
