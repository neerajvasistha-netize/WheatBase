# Footer without blank space (25 Dec 2026, 17:59)

Owner sent a screenshot of the footer with the note "access space" (excess space): the institution and citation columns ended far above the
long Data use column.

`apply_footer_balance.py` (idempotent, CSS only, marker `/*foot-balance*/`):
- above 1180 px: columns 0.95fr / 0.95fr / 1.6fr, so Data use wraps to about six lines instead of eight or nine;
- 901 to 1180 px: institution and citation side by side, Data use across the full width below;
- 900 px and below: unchanged (one column);
- the link row is a wrapping flex row and each link stays on one line.

Measured headless (Playwright for Python 1.63.0, Chromium 158.0.8127.88) as the difference between the tallest column's content and each other
column's content: before, 80 to 180 px blank at 950 to 1800 px; after, 40 px or less at every width from 950 to 1800 px (footer 337 px high at
1288 px before, 277 px after). No horizontal scroll at 360 to 1800 px, no page errors, 30 inline scripts pass `node --check` (Node v22.23.5).
