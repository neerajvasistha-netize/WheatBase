"""GEAR / Dual-GEAR tail, 25 Dec 2026 (owner's instruction): the tail is ACCACCAATGGAGTATCAGTATATC (25 nt), the reverse complement of the
zebrafish gata1 sequence GATATACTGATACTCCATTGGTGGT supplied by the owner. It replaces the computer-designed 40-nt placeholder tail, so the tailed
product is 25 bp longer (not 40 bp). Run from the repository root:
  python3 -I curation/gear_tail_dec25_2026/apply_gear_tail.py web/index.html      (idempotent)"""
import re
import sys
path = sys.argv[1]
s = open(path, encoding="utf-8").read()
n = 0
TAIL = "ACCACCAATGGAGTATCAGTATATC"
assert len(TAIL) == 25
def rep(old, new, count=None):
    global s, n
    c = s.count(old)
    if c == 0:
        return
    if count is not None:
        assert c == count, (old[:60], c)
    s = s.replace(old, new); n += c
rep("a 40-nucleotide (nt) non-plant tail", "a 25-nucleotide (nt) non-plant tail", 2)
rep("so that its product is 40 base pairs (bp) longer", "so that its product is 25 base pairs (bp) longer", 1)
rep("where the tailed allele runs 40 base pairs (bp) higher", "where the tailed allele runs 25 base pairs (bp) higher", 1)
rep("Tail sequence (40 nucleotides, non-plant)", "Tail sequence (25 nucleotides, non-plant)", 2)
rep('placeholder="enter the 40-nucleotide tail used in your laboratory"', 'placeholder="enter the 25-nucleotide tail used in your laboratory"', 2)
NOTE = ('The Tail box starts with the WheatBase default tail, ' + TAIL + ' (25 nucleotides): a non-plant sequence, the reverse complement of the zebrafish gata1 sequence '
        'GATATACTGATACTCCATTGGTGGT, supplied by the WheatBase curator. It has not been tested on a gel in this tool. Replace it with the tail used in your laboratory if you have another.</p>')
for p in ("gr", "dg"):
    pat = re.compile(r'(<p class="small muted" id="%sTailNote">)(.*?)(</p>)' % p, re.S)
    m = pat.search(s)
    assert m, p
    new = m.group(1) + NOTE
    if m.group(0) != new:
        s = s.replace(m.group(0), new); n += 1
rep("a 40-nt non-plant tail on the 5' end of one allele-specific primer (the resistant allele in the paper) makes its product 40 bp longer",
    "a 25-nt non-plant tail on the 5' end of one allele-specific primer (the resistant allele in the paper) makes its product 25 bp longer", 1)
rep("const GEAR_TAIL=40;", "const GEAR_TAIL=25;", 1)
rep('const GEAR_TAIL_DEFAULT="GCTACTCACCTGCAAACACGGTCATAGATTAGCCTCCTTC";', 'const GEAR_TAIL_DEFAULT="' + TAIL + '";', 1)
rep("The tail is the WheatBase default: a synthetic ${GEAR_TAIL}-nt sequence designed on the computer, with no known plant source and not tested on a gel. Replace it with your laboratory's tail if you have one.",
    "The tail is the WheatBase default: a ${GEAR_TAIL}-nt non-plant sequence derived from the zebrafish gata1 gene, not tested on a gel in this tool. Replace it with your laboratory's tail if you have another.", 1)
open(path, "w", encoding="utf-8").write(s)
print("changes:", n)
