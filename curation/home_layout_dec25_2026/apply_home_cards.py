#!/usr/bin/env python3
"""Home: move the three right-column cards (Reference assembly, Records by trait group, WheatBase news) into the empty
space under 'Related wheat resources' in the left column. Run after apply_home_layout.py. Idempotent."""
import pathlib, re, sys

P = pathlib.Path(__file__).resolve().parents[2] / "web" / "index.html"
s = P.read_text(encoding="utf-8")
if 'class="mgcards"' in s:
    print("already applied"); sys.exit(0)

a = s.index('<div class="mgcard gold">')
b = s.index("</aside>", a)
cards = s[a:b]
g = cards.index('<div class="mgcard green">')
two, news = cards[:g].rstrip(), cards[g:].rstrip()
s = s[:a] + s[b:]                      # the aside keeps only the plant panel

# left column ends with: </div>\n      </div>\n    </div>\n    <aside class="mgside"
anchor = '</div>\n    </div>\n    <aside class="mgside"'
i = s.index(anchor)
block = ('</div>\n      <div class="mgcards">\n        <div class="mgcol">\n' + two + '\n        </div>\n' + news +
         '\n      </div>\n    </div>\n    <aside class="mgside"')
s = s[:i] + block + s[i + len(anchor):]

css = """
.mgcards{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px;align-items:start;margin-top:22px}
.mgcards .mgcol{display:flex;flex-direction:column;gap:16px}
@media (max-width:700px){.mgcards{grid-template-columns:1fr}}
"""
k = s.index('<style id="mghome-css">')
e = s.index("</style>", k)
s = s[:e] + css + s[e:]
P.write_text(s, encoding="utf-8")
print("applied")
