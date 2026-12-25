#!/usr/bin/env python3
"""Home layout, 25 Dec 2026 (idempotent; run from the repo root on web/index.html).

1. Welcome box: remove the "Contribute your data" link (the menu bar already has "+ Contribute").
2. "Loci by plant part" moves from the full-width strip below Quick Links to the top of the right
   column (.mgside), above the Reference assembly card; the right column is 440 px wide (was 340).
3. The drawn plant is replaced by two pictures supplied by the owner (web/img/wheat_plant.jpg, whole plant, and
   web/img/wheat_grain_close.jpg, close-up of a grain), with transparent hotspots and labelled pills for the eight
   plant parts and the two stress groups; hover/click code (plant-js) unchanged.
4. The wheat-ear symbol #spk (used by the Welcome box) is kept in a small hidden <svg id="spkDefs">.
"""
import re, sys, pathlib

P = pathlib.Path("web/index.html")
s = P.read_text(encoding="utf-8")
if 'id="plantphoto"' in s:
    print("already applied"); sys.exit(0)

# 1 ---------------------------------------------------------------------------------------------
link = '<a data-go="a:contribute" role="link" tabindex="0">Contribute your data</a>'
assert s.count(link) == 1
s = s.replace(link, "")

# 2a: cut the old plant block ---------------------------------------------------------------------
a = s.index("<!-- plant:start -->"); b = s.index("<!-- plant:end -->") + len("<!-- plant:end -->")
old = s[a:b]

# 4: keep the ear symbol and its gradient ---------------------------------------------------------
g0 = old.index('<g id="spk">')
depth = 0; i = g0
for m in re.finditer(r"<g\b|</g>", old[g0:]):
    depth += 1 if m.group(0) == "<g" else -1
    if depth == 0:
        g1 = g0 + m.end(); break
spk = old[g0:g1]
grad = re.search(r'<linearGradient id="pSpk".*?</linearGradient>', old, re.S).group(0)
defs = ('<svg id="spkDefs" width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">'
        "<defs>" + grad + spk + "</defs></svg>\n")
s = s[:a] + s[b:]
s = s.replace("<!-- mghome:start -->\n", "<!-- mghome:start -->\n" + defs, 1)

# 3: the new panel -------------------------------------------------------------------------------
S = 560 / 1920.0     # plant picture: 1280 x 1920 px shown 373 x 560 units tall, top at y = 10
def PT(x, y): return round(x * S, 1), round(y * S + 10, 1)
def pts(*xy): return " ".join(("M" if i == 0 else "L") + "%s %s" % PT(x, y) for i, (x, y) in enumerate(xy))

def pill(part, label, x, y, leader=None):
    w = max(76, round(len(label) * 9.9 + 28))
    ld = ""
    if leader:
        d = f"M{leader[0]} {leader[1]} L{leader[2]} {leader[3]}"
        ld = f'<path d="{d}" fill="none" stroke="#7d6a2a" stroke-width="1.6" stroke-dasharray="1 4.5" stroke-linecap="round"/>'
    return (f'<g class="part plab" data-part="{part}" tabindex="0" role="button" aria-label="{label}: show its loci">{ld}'
            f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="15"/><text x="{x + w / 2:.1f}" y="{y + 21}" text-anchor="middle">{label}</text></g>')

def line(w, *xy):
    return f'<path class="pline" stroke-width="{w}" d="{pts(*xy)}"/>'

def ell(cx, cy, rx, ry, rot=0):
    cx, cy = PT(cx, cy); rx = round(rx * S, 1); ry = round(ry * S, 1)
    t = f' transform="rotate({rot} {cx} {cy})"' if rot else ""
    return f'<ellipse class="preg" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"{t}/>'

leaves = "".join([
    line(11, (350, 420), (480, 520), (580, 700), (635, 850)),
    line(11, (290, 710), (420, 860), (540, 1020), (630, 1160)),
    line(9, (345, 715), (400, 880), (470, 1020), (525, 1135)),
    line(9, (445, 650), (480, 820), (510, 1000), (540, 1140)),
    line(9, (850, 600), (790, 780), (740, 960), (730, 1100)),
    line(11, (660, 1010), (760, 890), (850, 858), (900, 890), (960, 1050), (1025, 1245)),
    line(9, (970, 925), (850, 990), (760, 1100), (690, 1230)),
    line(9, (375, 1250), (470, 1290), (570, 1370)),
    line(9, (440, 1150), (520, 1230), (580, 1330))])
stems = "".join([line(15, (645, 700), (645, 1000), (640, 1300), (635, 1430)),
                 line(13, (540, 1130), (570, 1300), (610, 1420)), line(13, (735, 1000), (715, 1250), (670, 1400))])

svg = f"""<svg class="plantsvg" id="plantSvg" viewBox="0 0 600 590" role="group" aria-label="A wheat plant and a heap of grain: hover a part to see the loci mapped to it" preserveAspectRatio="xMidYMid meet">
<defs><clipPath id="pcGrain"><rect x="412" y="456" width="160" height="132" rx="10"/></clipPath></defs>
<rect width="600" height="590" rx="12" fill="#fff" stroke="#e4e0cf"/>
<image class="pimg" href="img/wheat_plant.jpg" x="0" y="10" width="373.3" height="560" preserveAspectRatio="xMidYMid meet"/>
<image class="pimg" href="img/wheat_grain_close.jpg" x="412" y="456" width="160" height="132" preserveAspectRatio="xMidYMid meet" clip-path="url(#pcGrain)"/>
<g class="part" data-part="plant"><rect class="preg" x="6" y="12" width="366" height="556" rx="8"/></g>
<g class="part" data-part="root">{ell(620, 1660, 480, 240)}</g>
<g class="part" data-part="spike">{ell(590, 350, 150, 340, -10)}</g>
<g class="part" data-part="stem">{stems}</g>
<g class="part" data-part="leaf">{leaves}</g>
<g class="part" data-part="grain"><rect class="preg" x="413.5" y="457.5" width="157" height="129" rx="9"/></g>
<g class="plabels">{pill("time","Flowering time",392,20,(392,34,205,58))}{pill("spike","Spike",392,64,(392,78,196,132))}{pill("leaf","Leaves",392,150,(392,164,262,262))}{pill("stem","Stem and tillers",392,270,(392,284,216,342))}{pill("plant","Whole plant",392,312)}{pill("stress","Abiotic stress",392,348)}{pill("biotic","Biotic stress",392,384)}{pill("root","Roots and crown",392,420,(392,434,268,488))}{pill("grain","Grain",420,464)}</g>
</svg>"""

panel = f'''  <!-- plant:start -->
<div class="panel plantpanel" id="plantPanel"><span id="plantphoto" hidden></span>
  <h2>Loci by plant part</h2>
  <div class="plantrow"><div class="plantcol"><div class="plantfig">{svg}</div>
  <p class="plantcred">Plant and grain pictures supplied by the WheatBase owner.</p></div>
  <div class="plantinfo" id="plantInfo" aria-live="polite"></div></div>
</div>
<!-- plant:end -->
'''
aside = '<aside class="mgside" aria-label="WheatBase highlights">\n'
assert s.count(aside) == 1
s = s.replace(aside, aside + panel, 1)

# CSS ---------------------------------------------------------------------------------------------
c0 = s.index('<style id="plant-css">'); c1 = s.index("</style><!-- plant-css:end -->")
css = s[c0:c1]
# remove the layout rules of the drawn plant, keep the info card rules
css = re.sub(r"\.plantpanel\{margin-bottom:14px\}\n", "", css)
css = re.sub(r"\.plantrow\{[^\n]*\n@media \(max-width:900px\)\{\.plantrow\{[^\n]*\}\}\n", "", css)
css = re.sub(r"\.plantfig\{[^\n]*\n", "", css)
css = re.sub(r"\.plantsvg \.plab text\{[^\n]*\n", "", css)
css = re.sub(r"\.plantinfo\{min-height:360px;", ".plantinfo{", css)
new = """#v-browse .mgside .plantpanel{margin:0;padding:14px 16px 12px;border-top:3px solid #3f8a3a}
#v-browse .mgside .plantpanel h2{font:800 15px/1.2 var(--display);letter-spacing:0;margin:0 0 10px}
#v-browse .mgside .plantpanel h2::before{display:none}
.plantrow{display:grid;grid-template-columns:minmax(0,1fr);gap:12px;align-items:start}
@media (min-width:700px) and (max-width:1040px){.plantrow{grid-template-columns:minmax(0,1.05fr) minmax(280px,1fr)}}
.plantfig{line-height:0}
.plantcred{margin:6px 0 0;font-size:11px;line-height:1.35;color:var(--muted)}
.plantcred a{color:inherit;text-decoration:underline;text-underline-offset:2px}
.plantsvg .pline{fill:none;stroke:rgba(255,200,40,0);stroke-linecap:round;stroke-linejoin:round;transition:stroke .16s ease}
.plantsvg .part.hot .pline{stroke:rgba(255,200,40,.62)}
.plantsvg .part.sel .pline{stroke:rgba(46,160,84,.55)}
.plantsvg .preg{fill:rgba(255,255,255,0);stroke:rgba(255,255,255,0);stroke-width:3;transition:fill .16s ease,stroke .16s ease}
.plantsvg .part.hot .preg{fill:rgba(255,214,70,.18);stroke:#ffd23f;stroke-width:2.5}
.plantsvg .part.sel .preg{fill:rgba(46,160,84,.16);stroke:#35b062;stroke-width:2.5}
.plantsvg .part[data-part="plant"] .preg{fill:rgba(255,255,255,0)!important}
.plantsvg .plab text{font:700 18px var(--body,system-ui,sans-serif);fill:#4a3d12;pointer-events:none}
"""
s = s[:c0] + css.rstrip("\n") + "\n" + new + s[c1:]

# column width ------------------------------------------------------------------------------------
old_grid = ".mgmain{display:grid;grid-template-columns:minmax(0,1fr) 340px;"
assert old_grid in s
s = s.replace(old_grid, ".mgmain{display:grid;grid-template-columns:minmax(0,1fr) 440px;")
s = s.replace("#v-browse .plantpanel{margin:0 0 6px}\n", "")

# tour text ---------------------------------------------------------------------------------------
t0 = "Home shows the wheat plant. Hover a part (spike, grain, leaves, stem and tillers, roots, flowering time, abiotic stress or the whole plant)"
if t0 in s:
    s = s.replace(t0, "Home shows photographs of wheat plants, seedling roots and grain. Hover a part (spike, grain, leaves, stem and tillers, roots, flowering time, abiotic stress or the whole plant)")

P.write_text(s, encoding="utf-8")
print("applied")
