"""Home: keep six related wheat resources (owner, 25 Dec 2026: the last four are not required).
Removes Wheat Expression Browser, WheatExp, WheatOmics and WheatIS from the block made by apply_home_resources.py.
Idempotent. Run from the repo root: python3 -I curation/home_layout_dec25_2026/apply_home_trim.py"""
import re,sys
P="web/index.html"
h=open(P,encoding="utf-8").read()
n=0
for name in ("Wheat Expression Browser","WheatExp","WheatOmics","WheatIS"):
    m=re.search(r'\n    <a class="mgdb" href="[^"]*" target="_blank" rel="noopener"><i style="[^"]*">[^<]*</i><div><b>'+re.escape(name)+r'</b>.*?</a>',h)
    if m:
        h=h[:m.start()]+h[m.end():];n+=1
open(P,"w",encoding="utf-8").write(h)
print("removed",n)
