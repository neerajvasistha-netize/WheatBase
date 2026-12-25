"""Home plant: hovering a part makes it glow like radium (owner, 25 Dec 2026: "during hovering on plant it should reflect like radium, not simply colour filling").
Before: a flat translucent yellow fill, a hard outline and a drop-shadow. Now: the part's region is turned into a soft luminous aura by an SVG filter
(three blurs of the shape's alpha: a wide green halo, a lime middle and a pale hot core; the shape itself is not drawn, so there is no flat fill and no hard edge),
it breathes slowly (opacity 0.82 to 1; off with prefers-reduced-motion) and the photo dims a little so the light stands out. A selected part keeps a steady green glow.
Idempotent (marker id="plRad"). Run from the repo root: python3 -I curation/plant_radium_dec25_2026/apply_radium.py"""
import sys
P="web/index.html"
h=open(P,encoding="utf-8").read()
if 'id="plRad"' in h:
    print("already applied");sys.exit(0)
def swap(h,old,new):
    assert h.count(old)==1,(old[:80],h.count(old))
    return h.replace(old,new,1)
FIL=('<filter id="plRad" filterUnits="userSpaceOnUse" x="-90" y="-90" width="780" height="770" color-interpolation-filters="sRGB">'
 '<feGaussianBlur in="SourceAlpha" stdDeviation="15" result="w"/><feGaussianBlur in="SourceAlpha" stdDeviation="6" result="m"/><feGaussianBlur in="SourceAlpha" stdDeviation="1.8" result="c"/>'
 '<feFlood flood-color="#3df04f" flood-opacity=".75"/><feComposite in2="w" operator="in" result="gw"/>'
 '<feFlood flood-color="#a6ff2e" flood-opacity=".9"/><feComposite in2="m" operator="in" result="gm"/>'
 '<feFlood flood-color="#f4ffc8" flood-opacity=".95"/><feComposite in2="c" operator="in" result="gc"/>'
 '<feMerge><feMergeNode in="gw"/><feMergeNode in="gm"/><feMergeNode in="gc"/></feMerge></filter>'
 '<filter id="plRadSel" filterUnits="userSpaceOnUse" x="-90" y="-90" width="780" height="770" color-interpolation-filters="sRGB">'
 '<feGaussianBlur in="SourceAlpha" stdDeviation="11" result="w"/><feGaussianBlur in="SourceAlpha" stdDeviation="3" result="m"/>'
 '<feFlood flood-color="#1fb85a" flood-opacity=".7"/><feComposite in2="w" operator="in" result="gw"/>'
 '<feFlood flood-color="#7fe89a" flood-opacity=".85"/><feComposite in2="m" operator="in" result="gm"/>'
 '<feMerge><feMergeNode in="gw"/><feMergeNode in="gm"/></feMerge></filter>')
h=swap(h,'<defs><clipPath id="pcGrain"><rect x="412" y="456" width="160" height="132" rx="10"/></clipPath></defs>',
         '<defs><clipPath id="pcGrain"><rect x="412" y="456" width="160" height="132" rx="10"/></clipPath>'+FIL+'</defs>')
h=swap(h,'<rect width="600" height="590" rx="12" fill="#fff" stroke="#e4e0cf"/>','<rect class="pbg" width="600" height="590" rx="12" fill="#fff" stroke="#e4e0cf"/>')
# CSS: replace the flat-colour rules
h=swap(h,'.plantsvg .part.hot{filter:drop-shadow(0 0 5px rgba(255,206,64,.95)) drop-shadow(0 0 1.5px rgba(255,160,0,.95))}',
         '.plantsvg .part.hot.plab{filter:drop-shadow(0 0 6px rgba(90,240,70,.95)) drop-shadow(0 0 2px rgba(190,255,80,.95))}')
h=swap(h,'.plantsvg .plab.hot rect{fill:#ffe9a8;stroke:#8f6f12}','.plantsvg .plab.hot rect{fill:#efffc9;stroke:#3f8f1c}')
h=swap(h,'.plantsvg .part.sel:not(.plab){filter:drop-shadow(0 0 4px rgba(38,160,84,.95))}','.plantsvg .part.sel:not(.plab){filter:none}')
h=swap(h,'.plantsvg .part.hot .pline{stroke:rgba(255,200,40,.62)}\n.plantsvg .part.sel .pline{stroke:rgba(46,160,84,.55)}\n',
         '.plantsvg .part.sel .pline{stroke:#fff;filter:url(#plRadSel)}\n.plantsvg .part.hot .pline{stroke:#fff;filter:url(#plRad);animation:plPulse 2s ease-in-out infinite}\n')
h=swap(h,'.plantsvg .part.hot .preg{fill:rgba(255,214,70,.18);stroke:#ffd23f;stroke-width:2.5}\n.plantsvg .part.sel .preg{fill:rgba(46,160,84,.16);stroke:#35b062;stroke-width:2.5}\n.plantsvg .part[data-part="plant"] .preg{fill:rgba(255,255,255,0)!important}\n',
         '.plantsvg .part.sel .preg{fill:#fff;fill-opacity:.08;stroke:#fff;stroke-width:3.5;filter:url(#plRadSel)}\n'
         '.plantsvg .part.hot .preg{fill:#fff;fill-opacity:.1;stroke:#fff;stroke-width:4;filter:url(#plRad);animation:plPulse 2s ease-in-out infinite}\n'
         '.plantsvg .part[data-part="plant"] .preg,.plantsvg .part[data-part="grain"] .preg{fill-opacity:0!important}\n'
         '.plantsvg .pimg{transition:filter .25s ease}.plantsvg .pbg{transition:fill .25s ease}\n'
         '.plantsvg.hot .pimg{filter:brightness(.82)}.plantsvg.hot .pbg{fill:#d1d1d1}\n'
         '@keyframes plPulse{0%,100%{opacity:.8}50%{opacity:1}}\n'
         '@media (prefers-reduced-motion:reduce){.plantsvg .part.hot .preg,.plantsvg .part.hot .pline{animation:none}}\n')
open(P,"w",encoding="utf-8").write(h)
print("applied")
