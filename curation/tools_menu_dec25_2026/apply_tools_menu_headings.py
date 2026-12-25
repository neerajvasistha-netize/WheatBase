"""Tools menu: the 'Genetic tools' and 'Genomic tools' headings are active (owner, 25 Dec 2026 18:11: "in tool section both genetic and genomic
tool writup are not active").
In the Tools drop-down the two column headings were plain <h4> text. Each heading is now a button (same look, an arrow and a hover colour) that
opens that group's Tools page (#genetic or #genomic: the routes already exist, the page opens on the group's first tool and its intro text).
Edits (idempotent, marker class tmhd): fill() in script tmenu-js writes the heading as a button with data-gk="group"; go() handles data-gk="group";
CSS appended to the tmenu style block. Run from the repo root: python3 -I curation/tools_menu_dec25_2026/apply_tools_menu_headings.py"""
import sys
P = "web/index.html"
h = open(P, encoding="utf-8").read()
if 'class="tmhd"' in h:
    print("already applied"); sys.exit(0)
k = h.index('<script id="tmenu-js">'); e = h.index('</script>', k)
js = h[k:e]
OLD1 = """'"><h4>'+G.title+'</h4>'+"""
NEW1 = """'"><h4><button type="button" role="menuitem" class="tmhd" data-gk="group" data-gid="'+g+'" data-gg="'+g+'" title="Open '+G.title+'">'+G.title+'</button></h4>'+"""
OLD2 = """close();
  if(k==="view"){location.hash="#"+id;return;}"""
NEW2 = """close();
  if(k==="group"){TG.grp=g;if(location.hash!=="#"+g)location.hash="#"+g;else route();return;}
  if(k==="view"){location.hash="#"+id;return;}"""
assert js.count(OLD1) == 1 and js.count(OLD2) == 1
js = js.replace(OLD1, NEW1).replace(OLD2, NEW2)
h = h[:k] + js + h[e:]
CSS = """ html body .tmenu-pop .tmcol h4{margin:0 0 4px}
 html body .tmenu-pop .tmcol h4 button.tmhd{display:inline-flex;align-items:center;gap:6px;width:auto;padding:5px 8px;border-radius:8px;font:700 11px/1.2 var(--body);letter-spacing:.1em;text-transform:uppercase;color:var(--muted);cursor:pointer}
 html body .tmenu-pop .tmcol h4 button.tmhd::after{content:"\\2192";font-size:13px;letter-spacing:0;transition:transform .12s}
 html body .tmenu-pop .tmcol h4 button.tmhd:hover,html body .tmenu-pop .tmcol h4 button.tmhd:focus-visible{background:var(--accent-soft);color:var(--brand-strong)}
 html body .tmenu-pop .tmcol h4 button.tmhd:hover::after{transform:translateX(3px)}
"""
j = h.rfind('</style>', 0, k)
h = h[:j] + CSS + h[j:]
open(P, "w", encoding="utf-8").write(h)
print("applied")
