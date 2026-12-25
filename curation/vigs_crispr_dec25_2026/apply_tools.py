"""Add the VIGS / HIGS compatible design pane and the CRISPR site finder pane to web/index.html (idempotent).
Run from the repository root:  python3 -I curation/vigs_crispr_dec25_2026/apply_tools.py web/index.html"""
import json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
path = sys.argv[1]
s = open(path, encoding="utf-8").read()
js = open(os.path.join(here, "tools.js"), encoding="utf-8").read().strip()
panes = open(os.path.join(here, "panes.html"), encoding="utf-8").read().strip()

# 1. remove an earlier insertion
s = re.sub(r"/\* vgcr:start \*/.*?/\* vgcr:end \*/\n?", "", s, flags=re.S)
s = re.sub(r"<!-- vgcr:panes:start -->.*?<!-- vgcr:panes:end -->\n?[ ]*", "", s, flags=re.S)

# 2. example sequence = the one used by the PCR example button
m = re.search(r'"tpEx": \["tpSeq", "((?:[^"\\]|\\.)*)"\]', s)
assert m, "PCR example sequence not found"
ex = json.loads('"' + m.group(1) + '"')
js = js.replace("/* vgcr:end */", "VC.EXSEQ=" + json.dumps(ex) + ";\n/* vgcr:end */")

# 3. panes before the marker mapping pane
k = s.index('<div class="tpane" id="tp-markers"')
s = s[:k] + panes + "\n    " + s[k:]

# 4. script before const ENZ
k = s.index("\nconst ENZ=[")
s = s[:k] + "\n" + js + s[k:]

# 5. tool bar entries
old = '["Promoter finder","pane","promo"]]'
if '["VIGS / HIGS compatible design","pane","vigs"]' not in s:
    assert old in s
    s = s.replace(old, '["Promoter finder","pane","promo"],["VIGS / HIGS compatible design","pane","vigs"],["CRISPR site finder","pane","crispr"]]', 1)

# 6. hooks
old = '["tgChr","teChr","tpChr"].forEach(tSel)'
assert old in s or '"tpChr","crChr"' in s
s = s.replace(old, '["tgChr","teChr","tpChr","crChr"].forEach(tSel)', 1)
if "hookVC();" not in s:
    assert "hookNET();" in s
    s = s.replace("hookNET();", "hookNET();hookVC();", 1)
open(path, "w", encoding="utf-8").write(s)
print("tools added:", len(s), "bytes")
