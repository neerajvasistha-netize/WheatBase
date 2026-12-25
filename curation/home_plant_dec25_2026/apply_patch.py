#!/usr/bin/env python3
"""Inserts (or refreshes) the Home wheat plant in web/index.html from plant_scene.svg, plant.css and plant_ui.js.
Run from the repo root:  python3 -I curation/home_plant_dec25_2026/apply_patch.py"""
import re, pathlib
here = pathlib.Path(__file__).parent
idx = pathlib.Path("web/index.html")
s = idx.read_text(encoding="utf-8")
svg = (here/"plant_scene.svg").read_text(encoding="utf-8")
css = (here/"plant.css").read_text(encoding="utf-8")
js = (here/"plant_ui.js").read_text(encoding="utf-8")

markup = ('<!-- plant:start -->\n<div class="panel plantpanel" id="plantPanel">\n'
 '  <h2>Loci by plant part <span class="muted small">· hover a part of the wheat plant to see the loci linked to it, click to open them in the Locus viewer</span></h2>\n'
 '  <div class="plantrow"><div class="plantfig">' + svg + '</div><div class="plantinfo" id="plantInfo" aria-live="polite"></div></div>\n</div>\n<!-- plant:end -->')

def swap(s, start, end, new, anchor_after=None, anchor_before=None):
    pat = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if pat.search(s):
        return pat.sub(lambda m: new, s, count=1)
    if anchor_after:
        assert s.count(anchor_after) == 1, anchor_after
        return s.replace(anchor_after, anchor_after + "\n" + new, 1)
    assert s.count(anchor_before) == 1, anchor_before
    return s.replace(anchor_before, new + "\n" + anchor_before, 1)

s = swap(s, "<!-- plant:start -->", "<!-- plant:end -->", markup, anchor_after='<div class="stats" id="stats"></div>')
s = swap(s, '<style id="plant-css">', '</style><!-- plant-css:end -->', '<style id="plant-css">\n' + css + '</style><!-- plant-css:end -->', anchor_before="</head>")
s = swap(s, '<script id="plant-js">', '</script><!-- plant-js:end -->', '<script id="plant-js">\n' + js + '</script><!-- plant-js:end -->', anchor_before='<script id="theme-toggle-js">')
# hooks: refresh the selection when the filters change, rebuild the counts when the data change
a = 'function renderLegend(){renderMapLegend(filtered());renderTraitMenu();}'
b = 'function renderLegend(){renderMapLegend(filtered());renderTraitMenu();if(typeof plantSync==="function")plantSync();}'
if a in s: s = s.replace(a, b, 1)
else: assert b in s
a = 'function renderAll(){setTimeout(()=>{try{metaAuto();}catch(e){}},0);renderAsm();'
b = 'function renderAll(){if(typeof plantReset==="function")plantReset();setTimeout(()=>{try{metaAuto();}catch(e){}},0);renderAsm();'
if a in s: s = s.replace(a, b, 1)
else: assert b in s
idx.write_text(s, encoding="utf-8")
print("web/index.html", len(s))
