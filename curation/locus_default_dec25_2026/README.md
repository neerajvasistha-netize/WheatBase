# Locus viewer: default trait and plant tap (25 Dec 2026, 18:53)

Owner: "in locus viewer, pigmentation should be default. but during the taping of trait on plants, record should open and restrict.
If we want see record from home, that should be open by default trait."

The default trait of the Locus viewer was already Pigmentation (11 trait classes, `mapDefault()`), but a tap on the Home plant left its
restriction in place for every later visit and left the records table collapsed.

`apply_locus_default.py` (idempotent, patches `web/index.html`):
- **Plant tap** (a label, a plant part, or "Show these loci in the Locus viewer"): search, chromosome, interval, grade and curation filters are
  cleared, the Locus viewer opens restricted to the part's traits, the records table is opened ("Hide records") and the page scrolls to the filter
  row above the records.
- **Plain visits** (Home tiles and links, Tools menu, tool pill bar) first call `window.WTM_locusDefault()` (new script `locus-default-js`): it presses
  "Clear filters" (default trait Pigmentation, no filters) and collapses the records. Nothing happens when the Locus viewer is already open.
- Visits that carry their own state are unchanged: Home search with scope "Loci and records", Major genes hits, the assistant, the tour.

Tested headless (Playwright for Python 1.63.0, Chromium 158.0.8127.88), one fresh page per scenario: Tools menu on a fresh page gives Pigmentation (11) with
records collapsed; tap on Roots gives 26 traits, 7,619 records, records open; Home tile, Home card link, Tools menu and the pill bar from Region search
after a tap all give Pigmentation (11) with records collapsed; Home search for Rht keeps its query; no page errors; 31 inline scripts pass `node --check`
(Node v22.23.5).
Note: a tap on a large part renders every record row (Grain 49,179, Spike 21,133), which takes a few seconds and a lot of memory; this is unchanged.
