"""Empty space removed page by page (owner, 25 Dec 2026 18:03: "no empty space require"; follows the footer fix in curation/footer_balance_dec25_2026).
Measured at 1288 px wide, each part is idempotent and checked on its own marker:
1. Page bottom (all pages): 132 px of empty page under the footer (main has 60 px bottom padding and body another 72 px kept clear for the
   floating 'Take WheatBase tour' / 'Search WheatBase' buttons) and 44 px between the last Home row and the footer. main loses its own bottom
   padding (the body's 72 px stays, or the floating buttons would cover the copyright line at the end of the page); footer 28 px under content.
2. Locus viewer heading card: padding 26 px top and bottom plus a 14 px heading margin made a one-line heading 94 px high; now about 56 px.
3. Locus viewer genome view: the chromosomes end at y=316 of the 345 unit viewBox (top 26 + height 290), leaving a 29 unit blank strip; the
   viewBox is now 322 units high (the drawing code in renderIdeo is unchanged).
4. Locus viewer filter row: the label 'Search name, marker, gene, trait or source' is wider than its 230 px box and ran into 'Chromosome'; the
   label now sizes to its text (the rule #homeFilt label[for=q] fixed it at flex 0 0 230px) and the box follows it.
5. About page on phones (found while scanning, not a spacing fault): the 'How to fill' table was 458 px wide at 390 px and made the page scroll
   sideways; at 600 px and below the table now scrolls inside its own box (its grid cell had min-width:auto, so the cell grew to the table's width).
Run from the repo root: python3 -I curation/page_spacing_dec25_2026/apply_page_spacing.py"""
import sys
P = "web/index.html"
h = open(P, encoding="utf-8").read()
done = []
if "/*page-spacing*/" not in h:
    CSS = """/*page-spacing*/
html body main{padding-bottom:0}
html body .foot{margin-top:28px}
html body .panel.locushd{padding-top:14px;padding-bottom:14px}
html body .panel.locushd h2{margin-bottom:0}
html body #homeFilt label[for="q"]{flex:0 0 auto;width:max-content;max-width:100%}
html body #homeFilt label[for="q"] input{width:100%;min-width:230px}
@media (max-width:600px){html body #v-about .grid2>*{min-width:0}html body #v-about table{display:block;max-width:100%;overflow-x:auto}}
"""
    i = h.index('<style id="plant-css">'); j = h.index('</style>', i)
    h = h[:j] + CSS + h[j:]
    done.append("css")
OLD = '<svg class="ideo" id="ideo" viewBox="0 0 1000 345"'
NEW = '<svg class="ideo" id="ideo" viewBox="0 0 1000 322"'
if OLD in h:
    assert h.count(OLD) == 1
    h = h.replace(OLD, NEW)
    done.append("ideo viewBox")
if done:
    open(P, "w", encoding="utf-8").write(h)
print("applied: " + ", ".join(done) if done else "already applied")
