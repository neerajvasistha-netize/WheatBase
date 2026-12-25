# Network figure saved as PDF: white blobs, no gene names (25 Dec 2026)

Problem (owner report, 25 Dec 2026): the Gene network figure saved with "Save figure (PDF)" showed large white
blobs and no gene names.

Cause: network labels are drawn with a white outline behind the black text (`stroke="#fff"` plus
`paint-order="stroke"`). The PDF writer (svg2pdf.js) ignores `paint-order`, so the white outline was painted over the
black text.

Fix (`apply_net_pdf.py`, idempotent, marker `/*net-pdf-fix*/` in `web/index.html`, function `printable()` of the
`figpdf-js` script): in the copy of the figure that goes to the PDF, each such label is drawn twice, first a thin
halo copy (outline colour as fill and stroke, outline at most 2 units wide) and then the label itself with no
outline. The hint "Drag a node ..." is left out of the PDF. The caption height is now computed from the wrapped
line count, so the figure and its caption stay on one A4 page.

Checked on 25 Dec 2026 (Python 3.13.18, Playwright for Python 1.63.0, Chromium 158.0.8127.88, pypdfium2 for the
page images): all five figures of the Network and response map tool (functional response map, gene network, hub
genes, and the two others) export as a single page with every label readable.

Rebuild: after the Home scripts, `python3 -I curation/network_pdf_dec25_2026/apply_net_pdf.py` from the repo root.
