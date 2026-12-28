"""Read the page's data bundles (web/fast) whether plain (.json) or packed (.json.gz.txt, see pack_fast.py).

    import fastio
    for f in fastio.files(WEB + "fast", "core0*.json"):   # logical names, plain or packed
        d = fastio.load(f)
"""
import base64, glob, gzip, json, os

SUF = ".gz.txt"

def files(d, pattern):
    names = set(glob.glob(os.path.join(d, pattern))) | {p[:-len(SUF)] for p in glob.glob(os.path.join(d, pattern + SUF))}
    return sorted(names)

def load(path):
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    return json.loads(gzip.decompress(base64.b64decode(open(path + SUF, "rb").read())).decode("utf-8"))
