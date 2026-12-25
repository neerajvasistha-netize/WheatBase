"""Header and Home search strip, 25 Dec 2026 (owner's request): the lab name and department were shown in the header and again in the page footer,
and the Downloads / Contribute buttons in the Home search strip repeat the Downloads tab and the Contribute button of the menu bar.
This removes the three duplicates, lets the colour and theme buttons sit at the right of the header and lets the search box use the full width of its strip.
Run from the repository root:  python3 -I curation/header_trim_dec25_2026/apply_header_trim.py web/index.html   (idempotent)"""
import re
import sys
path = sys.argv[1]
s = open(path, encoding="utf-8").read()
n = 0
def cut(old):
    global s, n
    if old in s:
        assert s.count(old) == 1
        s = s.replace(old, ""); n += 1
cut('    <div class="inst"><div class="inst-txt"><b>Plant Informatics</b><br><span>Dept. of Genetics and Plant Breeding, Rajiv Gandhi University, Itanagar</span></div></div>\n')
cut('    <div class="mgpills"><button type="button" data-go="v:downloads">Downloads</button><button type="button" data-go="a:contribute">Contribute</button></div>\n')
CSS = '<style id="headtrim-css">html body header.top.hero .hero-in>.palbtn{margin-left:auto}html body .mgs-form{max-width:none}</style>\n'
m = re.search(r'<style id="headtrim-css">.*?</style>\n', s)
if m and m.group(0) != CSS:
    s = s.replace(m.group(0), CSS); n += 1
elif not m:
    assert s.count("</body>") == 1
    s = s.replace("</body>", CSS + "</body>"); n += 1
open(path, "w", encoding="utf-8").write(s)
print("changes:", n)
