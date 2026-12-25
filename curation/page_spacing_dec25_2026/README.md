# Empty space removed (25 Dec 2026, 18:03: "no empty space require")

`apply_page_spacing.py` (idempotent) removes the blank areas found by measuring every page at 1288 px wide (Playwright for Python 1.63.0,
Chromium 158.0.8127.88):
- all pages: 132 px of empty page under the footer is now 72 px (the 72 px stay clear for the two floating buttons); 44 px above the footer is 28 px;
- Locus viewer: heading card 94 px high is now 56 px; blank strip under the chromosome picture removed (viewBox height 345 to 322);
- Locus viewer filter row: the label "Search name, marker, gene, trait or source" no longer runs into "Chromosome";
- About page on phones: the "How to fill" table no longer pushes the page sideways (it scrolls inside its own box).
The footer columns were rebalanced separately (`curation/footer_balance_dec25_2026`).
After the change: no horizontal scroll at 390, 820, 1100, 1288 and 1800 px on Home, Locus viewer, Downloads and About; no page errors.
