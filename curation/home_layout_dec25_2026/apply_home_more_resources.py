"""Home: add two cards to 'Related wheat resources' (owner requests 25 Dec 2026, 17:30: CIMMYT genebank and
Seeds of Discovery, and the Wheat Pangenome Database; 17:50: "give some other most useful resource", answered with Expression Atlas and
Triticeae-GeneTribe). The panel then holds ten cards, an even number, so the two-column grid has no empty slot.
The cards are kept in alphabetical order by name (owner, 25 Dec 2026 17:33: "resource should arrange alphabetically"), read left to right
and then down the two columns. A news entry records the change, which also takes up the extra height that the left column gains (apply_home_balance.py stretches
the left cards to the height of the right column).
Both sites were opened on 25 Dec 2026 and the one-line descriptions come from their own pages:
- CIMMYT, https://www.cimmyt.org/work/genetic-resources/ (page 'Genetic resources'): germplasm bank (about 150,000 wheat samples,
  not printed on the card so that it cannot go stale); describes the Seeds of Discovery (SeeD) project, which analyses and documents
  maize and wheat biodiversity for breeding.
- Wheat Pangenome Database, https://avena.pw.usda.gov/GG3pangenome/wheat/ABD/ (home and tutorial pages): 38 wheat varieties;
  pre-computed BLAST, JBrowse2, pairwise synteny, statistics, ortholog sequences.
- Expression Atlas, https://www.ebi.ac.uk/gxa/home (EMBL-EBI): "an open public repository of gene expression pattern data under different
  biological conditions"; Triticum aestivum is in its species list.
- Triticeae-GeneTribe, http://wheat.cau.edu.cn/TGT/: connects genome assemblies of the Triticeae tribe through their genes
  (13 species, 56 assemblies); gene description, Gene Ontology, gene pair, micro and macro collinearity, search by rice, maize or
  Arabidopsis symbol.
A small CSS rule lets the two lists of the 'Records by trait group' card share the extra height as row spacing, so no blank band appears.
Idempotent (each part checks its own marker). Run from the repo root after apply_home_resources.py, apply_home_trim.py and
apply_home_balance.py: python3 -I curation/home_layout_dec25_2026/apply_home_more_resources.py"""
import sys
P = "web/index.html"
h = open(P, encoding="utf-8").read()
done = []
R = [("C", "#6a4c93", "CIMMYT genebank", "https://www.cimmyt.org/work/genetic-resources/",
      "Wheat germplasm bank and Seeds of Discovery"),
     ("P", "#0f766e", "Wheat Pangenome Database", "https://avena.pw.usda.gov/GG3pangenome/wheat/ABD/",
      "BLAST, JBrowse2 and synteny for 38 wheat varieties"),
     ("Ex", "#b0527a", "Expression Atlas", "https://www.ebi.ac.uk/gxa/home",
      "Public gene expression data, wheat included"),
     ("T", "#5b7f2b", "Triticeae-GeneTribe", "http://wheat.cau.edu.cn/TGT/",
      "Gene homology and collinearity across Triticeae")]
GRID_END = '  </div>\n</div>\n<!-- res:end -->'
assert h.count(GRID_END) == 1, "panel end not found exactly once"
panel = h[h.index('id="mgRes"'):h.index(GRID_END)]
missing = [c for c in R if f'href="{c[3]}"' not in panel]
if missing:
    items = "".join(
        f'    <a class="mgdb" href="{u}" target="_blank" rel="noopener"><i style="background:{c}">{k}</i>'
        f'<div><b>{n}</b><span>{d}</span></div></a>\n' for k, c, n, u, d in missing)
    h = h.replace(GRID_END, items + GRID_END, 1)
    done.append("cards")
NEWS_OLD = ('          <li><time>25 Dec 2026</time><b>Related wheat resources now include the CIMMYT genebank with Seeds of Discovery '
            'and the Wheat Pangenome Database.</b></li>\n')
NEWS = ('          <li><time>25 Dec 2026</time><b>Related wheat resources now include the CIMMYT genebank with Seeds of Discovery, '
        'the Wheat Pangenome Database, Expression Atlas and Triticeae-GeneTribe.</b></li>\n')
if NEWS_OLD in h:
    h = h.replace(NEWS_OLD, NEWS, 1)
    done.append("news")
elif NEWS not in h:
    old = '<ul class="mgnews">\n'
    assert h.count(old) == 1, "news list not found exactly once"
    h = h.replace(old, old + NEWS, 1)
    done.append("news")
# alphabetical order of the resource cards (case-insensitive by name); running it again changes nothing
a = h.index('id="mgRes"')
tag = '<div class="mgdbs">\n'
s0 = h.index(tag, a) + len(tag)
e0 = h.index('  </div>\n</div>\n<!-- res:end -->', s0)
cards = h[s0:e0].splitlines(keepends=True)
assert cards and all(c.lstrip().startswith('<a class="mgdb"') for c in cards), "unexpected card markup"
srt = sorted(cards, key=lambda c: c.split("<b>")[1].split("</b>")[0].lower())
if srt != cards:
    h = h[:s0] + "".join(srt) + h[e0:]
    done.append("alphabetical order")
CSS = """/*home-balance2*/
.mgcard.rose>#mgTrait{flex:1 1 auto;display:flex;flex-direction:column}
.mgcard.rose>#mgTrait>.mgleg{flex:1 1 auto;display:flex;flex-direction:column;justify-content:space-between}
"""
if "/*home-balance2*/" not in h:
    i = h.index('<style id="plant-css">'); j = h.index('</style>', i)
    h = h[:j] + CSS + h[j:]
    done.append("list spacing")
if not done:
    print("already applied"); sys.exit(0)
open(P, "w", encoding="utf-8").write(h)
print("applied:", ", ".join(done))
