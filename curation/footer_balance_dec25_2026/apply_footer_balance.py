"""Footer: no large blank areas under the short columns (owner, 25 Dec 2026 17:59, screenshot of the footer: "access space").
Cause: the three footer columns (institution, how to cite, data use) had widths 1.3fr 1fr 1fr, so the long Data use text wrapped into
eight to nine lines while the other two columns ended 80 to 180 px higher (measured at 950 to 1800 px wide).
Fix (idempotent, CSS marker /*foot-balance*/ appended to the plant-css block, no markup change):
 - above 1180 px: three columns with the widest one for Data use (0.95fr 0.95fr 1.6fr), so that column wraps to about six lines;
 - 901 to 1180 px: institution and citation side by side, Data use across the full width below them;
 - 900 px and below: unchanged (one column);
 - each footer link stays on one line ("Contribute data", "Join the group" no longer split across two lines); the link row becomes a
   wrapping flex row (the anchors have no whitespace between them in the markup, so plain nowrap would make one unbreakable chunk).
Run from the repo root: python3 -I curation/footer_balance_dec25_2026/apply_footer_balance.py"""
import sys
P = "web/index.html"
h = open(P, encoding="utf-8").read()
if "/*foot-balance*/" in h:
    print("already applied"); sys.exit(0)
CSS = """/*foot-balance*/
@media (min-width:901px){.foot-grid{grid-template-columns:minmax(0,.95fr) minmax(0,.95fr) minmax(0,1.6fr);column-gap:28px}}
@media (min-width:901px) and (max-width:1180px){.foot-grid{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.foot-grid>div:nth-child(3){grid-column:1/-1}}
.foot-links{display:flex;flex-wrap:wrap;gap:4px 14px}
.foot-links a{margin-right:0;white-space:nowrap}
"""
i = h.index('<style id="plant-css">'); j = h.index('</style>', i)
h = h[:j] + CSS + h[j:]
open(P, "w", encoding="utf-8").write(h)
print("applied")
