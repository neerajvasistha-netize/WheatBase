#!/usr/bin/env python3
"""Home wheat plant: show the number of traits (and loci) on every plant-part label.

Owner request, 25 Dec 2026 18:26: "number of trait should also reflect with wheat plants".
Idempotent patch of web/index.html (guards: class="pc" in the label block, CSS marker /*plant-trait-counts*/).

1. The nine labels beside the plant become two-line labels: the part name, and under it
   "<n> traits . <m> loci" (filled in by the plant script from st.reports, so it follows the data).
   The label column is re-laid out (labels 42 units high, 49 apart, 210 wide) so that all nine stand above the grain picture;
   leader lines are kept (same plant targets), the Grain label gets a short leader down to its picture.
2. plant-js: labels() writes the counts and the aria-label of each label; render() calls it.
3. The default list under the plant also shows the number of traits of each part.
Counts are the same numbers as the hover card (loci = records of the part, traits = distinct trait classes).
"""
import sys, pathlib
P = pathlib.Path(__file__).resolve().parents[2] / "web" / "index.html"
h = P.read_text(encoding="utf-8")

# ---- 1. label block ------------------------------------------------------------------------------------------------
a = h.index('<g class="plabels">')
b = h.index('\n</svg>', a)
old_block = h[a:b]
if 'class="pc"' in old_block:
    print("labels already applied")
else:
    X, W, H, Y0, PITCH = 386, 210, 42, 4, 49
    CX = X + W / 2
    spec = [("time", "Flowering time", (205, 58)), ("spike", "Spike", (196, 132)), ("leaf", "Leaves", (262, 262)),
            ("stem", "Stem and tillers", (216, 342)), ("plant", "Whole plant", None), ("stress", "Abiotic stress", None),
            ("biotic", "Biotic stress", None), ("root", "Roots and crown", (268, 488)), ("grain", "Grain", "photo")]
    leader = 'fill="none" stroke="#7d6a2a" stroke-width="1.6" stroke-dasharray="1 4.5" stroke-linecap="round"'
    out = ['<g class="plabels">']
    for k, (pid, name, tgt) in enumerate(spec):
        y = Y0 + PITCH * k
        path = ""
        if tgt == "photo":
            path = f'<path d="M{CX:g} {y+H} L{CX:g} 462" {leader}/>'
        elif tgt:
            path = f'<path d="M{X} {y+H//2} L{tgt[0]} {tgt[1]}" {leader}/>'
        out.append(
            f'<g class="part plab" data-part="{pid}" tabindex="0" role="button" aria-label="{name}: show its loci">{path}'
            f'<rect x="{X}" y="{y}" width="{W}" height="{H}" rx="12"/>'
            f'<text class="pn" x="{CX:g}" y="{y+18}" text-anchor="middle">{name}</text>'
            f'<text class="pc" x="{CX:g}" y="{y+35}" text-anchor="middle"></text></g>')
    out.append('</g>')
    h = h[:a] + "".join(out) + h[b:]
    print("labels rebuilt")

# ---- 2. CSS ----------------------------------------------------------------------------------------------------------
css = """/*plant-trait-counts*/
.plantsvg .plab text.pn{font-size:18px}
.plantsvg .plab text.pc{font:600 16px var(--body,system-ui,sans-serif);fill:#6f5f27;pointer-events:none}
.plantsvg .plab text.pc .pt{font-weight:800;fill:#3d3209}
.pi-row .tr{font-size:12px;color:var(--muted);white-space:nowrap;text-align:right}
.pi-row b{text-align:right}
.plantinfo .pi-row{grid-template-columns:14px minmax(0,1.2fr) minmax(36px,1fr) 62px 50px}
@media (max-width:480px){.plantinfo .pi-row{grid-template-columns:14px minmax(0,1fr) 62px 50px}.plantinfo .pi-row .bar{display:none}}
"""
if "/*plant-trait-counts*/" in h:
    print("css already applied")
else:
    i = h.index('id="plant-css"')
    j = h.index("</style>", i)
    h = h[:j] + css + h[j:]
    print("css added")

# ---- 3. plant-js -----------------------------------------------------------------------------------------------------
old_render = ('function render(){const el=document.getElementById("plantInfo");if(!el)return;try{el.innerHTML=CUR?cardHTML(CUR):listHTML();}'
              'catch(e){el.innerHTML=\'<p class="muted small">The plant-part summary could not be drawn.</p>\';}}')
new_render = ('''function labels(){
  const S=stats(),NS="http://www.w3.org/2000/svg";
  document.querySelectorAll("#plantSvg .plab").forEach(g=>{
    const o=S.P[g.dataset.part],t=g.querySelector("text.pc"),nm=g.querySelector("text.pn");if(!o||!t||!nm)return;
    const nt=Object.keys(o.tr).length,a=document.createElementNS(NS,"tspan"),b=document.createElementNS(NS,"tspan");
    a.setAttribute("class","pt");a.textContent=fmt(nt)+(nt===1?" trait":" traits");b.textContent=" \\u00b7 "+fmt(o.n)+" loci";
    t.textContent="";t.appendChild(a);t.appendChild(b);t.style.fontSize="";
    const w=t.getComputedTextLength?t.getComputedTextLength():0;if(w>192)t.style.fontSize=(16*192/w).toFixed(2)+"px";
    g.setAttribute("aria-label",nm.textContent+": "+fmt(nt)+" traits, "+fmt(o.n)+" loci. Show its loci");});}
function render(){const el=document.getElementById("plantInfo");if(!el)return;try{labels();}catch(e){}try{el.innerHTML=CUR?cardHTML(CUR):listHTML();}'''
              '''catch(e){el.innerHTML='<p class="muted small">The plant-part summary could not be drawn.</p>';}}''')
if "function labels(){" in h:
    print("js already applied")
else:
    assert h.count(old_render) == 1, "render() not found exactly once"
    h = h.replace(old_render, new_render)
    print("js patched")

# ---- 4. default list: traits per part -------------------------------------------------------------------------------
old_row = '<span class="nm">${esc(p.name)}</span><span class="bar"><i style="width:${Math.max(2,S.P[p.id].n/mx*100).toFixed(1)}%;background:${p.col}"></i></span><b>${fmt(S.P[p.id].n)}</b></button></li>'
new_row = '<span class="nm">${esc(p.name)}</span><span class="bar"><i style="width:${Math.max(2,S.P[p.id].n/mx*100).toFixed(1)}%;background:${p.col}"></i></span><span class="tr">${fmt(Object.keys(S.P[p.id].tr).length)} traits</span><b>${fmt(S.P[p.id].n)}</b></button></li>'
if 'class="tr">${fmt(Object.keys(S.P[p.id].tr).length)}' in h:
    print("list already applied")
else:
    assert h.count(old_row) == 1, "list row not found exactly once"
    h = h.replace(old_row, new_row)
    print("list patched")

P.write_text(h, encoding="utf-8")
