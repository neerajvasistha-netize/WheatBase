"""Pack the page's data bundles (core, det, asmc) as gzip + base64 text, so that the Claude page (256 MiB cap)
and the website (GitHub Pages 1 GB cap) can carry them.

    python3 -I curation/fastload_dec2026/pack_fast.py web/fast            pack, verify, delete the plain files
    python3 -I curation/fastload_dec2026/pack_fast.py web/fast --keep     same, keep the plain files
    python3 -I curation/fastload_dec2026/pack_fast.py --unpack web/fast OUTDIR   write the plain JSON back to OUTDIR

core01.json becomes core01.json.gz.txt: the gzip of the JSON file (level 9, mtime 0, so a rebuild gives the same
bytes), written as one line of base64. The page (index.html, FUNPACK) reads a file whose name ends in .gz.txt that
way and any other name as plain JSON. manifest.json, community.json, pa.json, rare.json, sources.json and
papers.json stay plain. The manifest is rewritten to list the packed names. Every packed file is unpacked again
and compared byte for byte with its source before the plain file is deleted. The text form is the one the
artifact host accepts (as for idmap/*.gz.txt)."""
import base64, glob, gzip, json, os, sys

PATTERNS = ("core*.json", "det*.json", "asmc_*.json")
SUF = ".gz.txt"

def pack_bytes(b):
    return base64.b64encode(gzip.compress(b, 9, mtime=0))

def unpack_bytes(t):
    return gzip.decompress(base64.b64decode(t))

def rn(name):
    return name if name.endswith(SUF) else name + SUF

def pack_dir(d, keep=False):
    n = raw_total = packed_total = 0
    for pat in PATTERNS:
        for f in sorted(glob.glob(os.path.join(d, pat))):
            raw = open(f, "rb").read()
            out = pack_bytes(raw)
            if unpack_bytes(out) != raw:
                raise SystemExit("verification failed for " + f)
            with open(f + SUF, "wb") as g:
                g.write(out)
            if unpack_bytes(open(f + SUF, "rb").read()) != raw:
                raise SystemExit("verification failed after writing " + f + SUF)
            if not keep:
                os.remove(f)
            n += 1; raw_total += len(raw); packed_total += len(out)
    mp = os.path.join(d, "manifest.json")
    m = json.load(open(mp, encoding="utf-8"))
    m["core"] = [rn(x) for x in m["core"]]
    m["det"] = [[rn(x[0])] + list(x[1:]) for x in m["det"]]
    m["asmc"] = {a: [[rn(x[0])] + list(x[1:]) for x in L] for a, L in m["asmc"].items()}
    m["packed"] = "gzip+base64, files end in .gz.txt"
    with open(mp, "w", encoding="utf-8") as g:
        json.dump(m, g, separators=(",", ":"))
    print("packed %d files: %.1f MiB -> %.1f MiB" % (n, raw_total / 2**20, packed_total / 2**20))

def unpack_dir(d, out):
    os.makedirs(out, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(d, "*" + SUF))):
        open(os.path.join(out, os.path.basename(f)[:-len(SUF)]), "wb").write(unpack_bytes(open(f, "rb").read()))

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if "--unpack" in sys.argv:
        unpack_dir(a[0], a[1])
    else:
        pack_dir(a[0], keep="--keep" in sys.argv)
