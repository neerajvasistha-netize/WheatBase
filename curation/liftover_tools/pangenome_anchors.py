#!/usr/bin/env python3
"""
Build anchor tables for pangenome assemblies by gene sequence matching.

For every Chinese Spring IWGSC v1.1 HC gene lying within FLANK Mb of an atlas
locus, the CDS (taken from IWGSC v2.1, linked by the v1.1 -> v2.1 ID mapping)
is matched against all CDS of a cultivar (Ensembl Plants *.cds.all.fa.gz) with
minimap2 (mappy). A cultivar gene is accepted as the counterpart when
identity >= MIN_ID, the alignment covers >= MIN_COV of the Chinese Spring CDS,
and it is the best-scoring hit; ties between homeologues are resolved by
keeping hits on the same chromosome as the Chinese Spring gene.

Output: pangenome/anchors_<assembly>.tsv  (v11_gene, chr, mid_Mb, identity)
The cultivar gene position comes from the Ensembl CDS header
(">... chromosome:<asm>:<chr>:<start>:<end>:<strand> gene:<id> ...");
if the header lacks it, the cultivar GFF3 is used.

Usage: python3 pangenome_anchors.py --atlas input/atlas_core.tsv --refs refs --pan pangenome [--cds-dir DIR]
"""
import argparse, csv, glob, gzip, os, re, sys
from collections import defaultdict
import mappy

FLANK = 6.0
MIN_ID = 0.95
MIN_COV = 0.6
V11 = re.compile(r"TraesCS(\d[ABD]|U)02G\d{6}")
HDR = re.compile(r"chromosome:[^:]+:([^:]+):(\d+):(\d+)")
GENE = re.compile(r"gene:(\S+)")


def chrname(c):
    m = re.search(r"([1-7][ABD])$", c.replace("chr", "").replace("Chr", ""))
    return m.group(1) if m else None


def fasta(path):
    op = gzip.open if path.endswith(".gz") else open
    name, seq = None, []
    with op(path, "rt") as fh:
        for line in fh:
            if line.startswith(">"):
                if name:
                    yield name, "".join(seq)
                name, seq = line[1:].strip(), []
            else:
                seq.append(line.strip())
    if name:
        yield name, "".join(seq)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--atlas", required=True)
    ap.add_argument("--refs", required=True)
    ap.add_argument("--pan", required=True)
    ap.add_argument("--one", action="store_true", help="stop after one new cultivar")
    ap.add_argument("--cds-dir", default=None, help="folder with cultivar cds.all.fa.gz (default: --pan)")
    a = ap.parse_args()
    cds_dir = a.cds_dir or a.pan

    import json
    qfa = os.path.join(a.pan, "_cs_query_cds.fa")
    cache = os.path.join(a.pan, "_cs_span.json")
    if os.path.exists(qfa) and os.path.exists(cache):
        span = {g: tuple(v) for g, v in json.load(open(cache)).items()}
        q = {n: s for n, s in fasta(qfa)}
        print("reusing cached Chinese Spring query:", len(q))
        return run(a, cds_dir, span, q, qfa)
    # loci (v1.0 frame)
    win = defaultdict(list)
    for r in csv.DictReader(open(a.atlas), delimiter="\t"):
        s, e = r["start_Mb"] or r["peak_Mb"], r["end_Mb"] or r["peak_Mb"]
        if s and r["chromosome"] and r["ref_version"].startswith("RefSeq v1"):
            win[r["chromosome"]].append((float(s) - FLANK, float(e) + FLANK))
        elif s and r["chromosome"]:  # v2.x reports: generous window, converted later
            win[r["chromosome"]].append((float(s) - FLANK - 30, float(e) + FLANK + 30))

    # v1.1 gene positions (v1.0 frame) from the GTF
    gtf = glob.glob(os.path.join(a.refs, "IWGSC_v1.1_HC*.gtf"))[0]
    span = {}
    for line in open(gtf):
        f = line.split("\t")
        if len(f) < 9:
            continue
        m = V11.search(f[8]); c = chrname(f[0])
        if not m or not c:
            continue
        g = m.group(0); lo, hi = int(f[3]), int(f[4])
        if g in span:
            span[g] = (c, min(span[g][1], lo), max(span[g][2], hi))
        else:
            span[g] = (c, lo, hi)
    need = {g for g, (c, lo, hi) in span.items()
            if any(w0 <= (lo + hi) / 2e6 <= w1 for w0, w1 in win.get(c, []))}
    print("Chinese Spring genes near loci:", len(need))

    # v1.1 -> v2.1 IDs, then CDS from the v2.1 fasta
    gff21 = glob.glob(os.path.join(a.refs, "*refseqv2.1*_HC.gff3"))[0]
    to21 = {}
    for line in open(gff21):
        if "\tgene\t" in line and "previous_id=" in line:
            m11 = re.search(r"previous_id=(TraesCS\w+?02G\d{6})(?![\dL])", line)
            m21 = re.search(r"ID=(TraesCS\w+?03G\d{7})", line)
            if m11 and m21 and m11.group(1) in need:
                to21[m21.group(1)] = m11.group(1)
    q = {}
    cds21 = glob.glob(os.path.join(a.refs, "*refseqv2.1*_HC_cds.fasta"))[0]
    for name, seq in fasta(cds21):
        gid = name.split()[0].split(".")[0]
        g11 = to21.get(gid)
        if g11 and (g11 not in q or len(seq) > len(q[g11])):
            q[g11] = seq
    print("CDS found:", len(q))
    with open(qfa, "w") as fh:
        for g, s in q.items():
            fh.write(">%s\n%s\n" % (g, s))
    json.dump({g: span[g] for g in q}, open(cache, "w"))
    return run(a, cds_dir, span, q, qfa)


def run(a, cds_dir, span, q, qfa):
    idx = mappy.Aligner(qfa, preset="asm10")
    if not idx:
        sys.exit("could not build index")

    for cds in sorted(glob.glob(os.path.join(cds_dir, "*.cds.all.fa.gz"))):
        asm = os.path.basename(cds).split(".cds.all")[0]
        if asm.startswith("Triticum_aestivum.IWGSC"):
            continue  # Chinese Spring RefSeq v1.0 itself
        if os.path.exists(os.path.join(a.pan, "anchors_%s.tsv" % asm)):
            continue  # already done
        gpos = {}
        gffs = [g for g in glob.glob(os.path.join(a.pan, asm + "*.gff3.gz")) if ".chr" not in g and "abinitio" not in g]
        best = {}
        n = 0
        for name, seq in fasta(cds):
            n += 1
            m = HDR.search(name); gm = GENE.search(name)
            gene = gm.group(1) if gm else name.split()[0]
            pos = (chrname(m.group(1)), (int(m.group(2)) + int(m.group(3))) / 2e6) if m else None
            for h in idx.map(seq):
                ident = h.mlen / max(h.blen, 1)
                cov = (h.r_en - h.r_st) / max(len(q[h.ctg]), 1)
                if ident < MIN_ID or cov < MIN_COV:
                    continue
                sc = h.mlen
                cs_chr = span[h.ctg][0]
                same = pos is not None and pos[0] == cs_chr
                key = (same, sc)
                if h.ctg not in best or key > best[h.ctg][0]:
                    best[h.ctg] = (key, gene, pos, round(ident, 4))
                break  # primary hit only
        if any(v[2] is None for v in best.values()) and gffs:
            for line in gzip.open(gffs[0], "rt"):
                f = line.split("\t")
                if len(f) > 8 and f[2] == "gene":
                    gm = re.search(r"ID=gene:([^;]+)", f[8])
                    if gm:
                        gpos[gm.group(1)] = (chrname(f[0]), (int(f[3]) + int(f[4])) / 2e6)
        out = os.path.join(a.pan, "anchors_%s.tsv" % asm)
        k = 0
        with open(out, "w") as fh:
            fh.write("v11_gene\tchr\tmid_Mb\tidentity\tcultivar_gene\n")
            for g, (key, gene, pos, ident) in best.items():
                pos = pos or gpos.get(gene)
                if pos and pos[0]:
                    fh.write("%s\t%s\t%.4f\t%s\t%s\n" % (g, pos[0], pos[1], ident, gene)); k += 1
        print("%s: %d cultivar CDS scanned, %d of %d Chinese Spring genes matched -> %s" % (asm, n, k, len(q), out))
        if a.one:
            return


if __name__ == "__main__":
    main()
