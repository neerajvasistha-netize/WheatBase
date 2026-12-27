#!/usr/bin/env python3
"""Build web/idmap/v11_v21.gz.txt, the gene ID table of the Coordinate and Gene ID Convertor.

Input : curation/liftover_tools/v11_to_v21_HC.tsv.gz  (v1.1 high-confidence gene ID <tab> v2.1 gene ID)
Output: web/idmap/v11_v21.gz.txt  (base64 of gzip of JSON {"c":[chromosome names],"r":[[chr11,num11,chr21,num21],...]})
Run from the repository root:  python3 -I curation/liftover_tools/build_idmap_v11_v21.py
A v1.1 gene that was split in v2.1 appears in more than one row (TraesCS1B02G169800).
"""
import base64, gzip, json, re, sys
CH = ["1A","1B","1D","2A","2B","2D","3A","3B","3D","4A","4B","4D","5A","5B","5D","6A","6B","6D","7A","7B","7D","U"]
ci = {c: i for i, c in enumerate(CH)}
rx = re.compile(r'^TraesCS([1-7][ABD]|U)0([23])G(\d+)$')
rows = []
for line in gzip.open('curation/liftover_tools/v11_to_v21_HC.tsv.gz', 'rt'):
    a, b = line.split()
    ma, mb = rx.match(a), rx.match(b)
    if not (ma and mb and ma[2] == '2' and mb[2] == '3'):
        sys.exit("unexpected line: " + line)
    rows.append([ci[ma[1]], int(ma[3]), ci[mb[1]], int(mb[3])])
txt = json.dumps({"c": CH, "r": rows}, separators=(',', ':'))
open('web/idmap/v11_v21.gz.txt', 'w').write(base64.b64encode(gzip.compress(txt.encode(), 9, mtime=0)).decode() + "\n")
print(len(rows), "pairs written")
