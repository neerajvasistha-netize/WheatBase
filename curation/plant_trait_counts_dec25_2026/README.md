# Number of traits on the wheat plant (25 Dec 2026, 18:26)

Owner: "number of trait should also reflect with wheat plants".

`apply_plant_trait_counts.py` (idempotent, patches `web/index.html`):
- the nine labels beside the Home plant (Flowering time, Spike, Leaves, Stem and tillers, Whole plant, Abiotic stress, Biotic stress,
  Roots and crown, Grain) are now two-line labels: the part name, and under it "N traits . M loci";
- the numbers are written by the plant script (`labels()` in `plant-js`) from `st.reports`, so they follow the data and are the same numbers as the
  hover card (loci = records of the part, traits = distinct trait classes of the part); the aria-label of each label carries them too;
- the label column was re-laid out (labels 210 x 42 units, 49 apart) so that all nine stand above the grain picture; leader lines to the plant are
  unchanged and the Grain label has a short leader down to its picture;
- the default list under the plant shows traits and loci for every part (columns aligned; on phones the bar is hidden to leave room).

Tested (Playwright for Python 1.63.0, Chromium 158.0.8127.88): label numbers equal the hover card for all nine parts, click on a label still opens the
Locus viewer, widths 390 / 820 / 1100 / 1288 / 1800 px without sideways scroll, Home gap scan unchanged (resource-panel blank 13 px at 860 to 1800 px),
30 inline scripts pass `node --check` (Node v22.23.5), no page errors.
