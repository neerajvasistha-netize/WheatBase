# Home page in the MaizeGDB-beta layout (25 Dec 2026)

Request: "See interface of https://beta.maizegdb.org/ I need this type" (screenshot supplied by the owner).
Only the layout idea is taken (search strip, welcome banner, tabbed icon tiles, side cards, number cards, release line);
colours, icons, wording and the wheat illustration are WheatBase's own.

- `apply_home.py` rebuilds the Home view `#v-browse` of `web/index.html` (idempotent), inserts `home_css.css`,
  the tile/search script (`<script id="mghome-js">`) and the new `renderStats` / `renderHomeTraits`
  (number cards and the "Records by trait group" bar come from the live records, `st.reports`).
- Search strip scopes: Loci and records (fills the Locus viewer search), Genome browser (gene, marker, region),
  Papers (fills the Papers search), Ask the assistant (opens the assistant panel and sends the question).
- Tabs: Quick Links (16 tools), Key Resources (8), Common Tasks (8). Tiles open views (`v:`), a Genetic/Genomic tool pane (`t:`)
  or an action (`a:` contribute, cite, data use, curation notice, guided tour).
- The plant panel (`<!-- plant:start -->` ... `<!-- plant:end -->`) is kept unchanged; there is no genome view or records table on Home.
- Tablet widths: the section tabs of the header scroll sideways instead of widening the page.

Run: `python3 -I curation/home_maizegdb_dec25_2026/apply_home.py web/index.html`

Tested (Playwright for Python 1.63.0, Chromium 158.0.8127.88): 160,054 records, no page errors; all 16 quick-link tiles, tabs,
the four search scopes, the guided tour tile and the plant hover/click; no horizontal overflow at 1400, 820 and 390 px.
