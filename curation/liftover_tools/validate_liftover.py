#!/usr/bin/env python3
"""
Leave-one-out validation of the gene-anchor position conversion.

For each target assembly, each anchor gene (a Chinese Spring v1.1 HC gene with a known
position in the target) is hidden in turn; its position is predicted from the remaining
anchors with exactly the same lift() used for the atlas, and compared with its true position.

Step 1 (cache): python3 validate_liftover.py cache   -> output/_ref_cache.json (v1.0 and v2.1 positions)
Step 2 (run):   python3 validate_liftover.py run [N] -> output/validation_*.tsv  (N genes per assembly, default 3000)
"""
import csv, glob, json, os, random, statistics, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import liftover_atlas as L

OUT = "output"
CACHE = os.path.join(OUT, "_ref_cache.json")


def cache():
    v11 = L.find(["IWGSC_v1.1_HC*.gtf"], "refs")
    ref = {}
    for f in v11:
        ref.update(L.read_gff_genes(f, L.V11))
    v21 = L.find(["*refseqv2.1*_HC.gff3", "*refseqv2.1*IDmapping.csv"], "refs")
    pos21, map21 = {}, {}
    for f in v21:
        pos21.update(L.read_gff_genes(f, L.V21))
        map21.update(L.read_v11_to_v21(f))
    tgt21 = {g: pos21[n] for g, n in map21.items() if n in pos21}
    json.dump({"ref": ref, "v21": tgt21}, open(CACHE, "w"))
    print("cached", len(ref), "v1.0 genes,", len(tgt21), "on v2.1")


def run(n):
    c = json.load(open(CACHE))
    ref = {g: tuple(v) for g, v in c["ref"].items()}
    targets = {"RefSeq_v2.1": {g: tuple(v) for g, v in c["v21"].items()}}
    for f in sorted(glob.glob("pangenome/anchors_*.tsv")):
        d = {r["v11_gene"]: (r["chr"], float(r["mid_Mb"])) for r in csv.DictReader(open(f), delimiter="\t")}
        if len(d) > 500:
            targets[os.path.basename(f)[18:-4]] = d
    random.seed(1)
    rows, summ = [], []
    for name, tgt in targets.items():
        genes = [g for g in tgt if g in ref and ref[g][0] == tgt[g][0]]   # same-chromosome anchors only
        sample = random.sample(genes, min(n, len(genes)))
        base_anchor = defaultdict(list)
        for g, (ch, p) in ref.items():
            base_anchor[ch].append((g, (ch, p)))
        errs, chr_ok, placed = [], 0, 0
        for g in sample:
            ch, p = ref[g]
            t = dict(tgt); t.pop(g)                       # hide the gene
            res = L.lift(ch, p, p, base_anchor, t)
            if "start" not in res:
                continue
            placed += 1
            if res["chr"] == tgt[g][0]:
                chr_ok += 1
                e = abs((res["start"] + res["end"]) / 2 - tgt[g][1])
                errs.append(e)
                rows.append((name, g, ch, round(p, 4), round(tgt[g][1], 4), round((res["start"] + res["end"]) / 2, 4), round(e, 4), res["flag"]))
        errs.sort()
        q = lambda x: errs[min(len(errs) - 1, int(x * len(errs)))] if errs else float("nan")
        summ.append((name, len(sample), placed, chr_ok, round(statistics.median(errs), 4) if errs else "",
                     round(q(0.95), 3), round(100 * sum(e <= 0.5 for e in errs) / max(len(errs), 1), 1),
                     round(100 * sum(e <= 1 for e in errs) / max(len(errs), 1), 1),
                     round(100 * sum(e <= 5 for e in errs) / max(len(errs), 1), 1)))
        print(summ[-1], flush=True)
    with open(os.path.join(OUT, "validation_summary.tsv"), "w") as fh:
        fh.write("assembly\tgenes_tested\tplaced\tright_chromosome\tmedian_error_Mb\tp95_error_Mb\tpct_within_0.5Mb\tpct_within_1Mb\tpct_within_5Mb\n")
        for s in summ:
            fh.write("\t".join(map(str, s)) + "\n")
    with open(os.path.join(OUT, "validation_genes.tsv"), "w") as fh:
        fh.write("assembly\tgene\tchr\tv10_Mb\ttrue_Mb\tpredicted_Mb\terror_Mb\tflag\n")
        for r in rows:
            fh.write("\t".join(map(str, r)) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "cache":
        cache()
    else:
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 3000)
