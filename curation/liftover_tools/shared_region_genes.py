#!/usr/bin/env python3
"""
Gene content of the shared multi-disease regions and its presence/absence across the pangenome.

Inputs (in ~/data/WheatNHR_liftover):
  shared_regions.json                    regions in the RefSeq v1.0 frame (from the atlas)
  output/_ref_cache.json                 Chinese Spring v1.1 HC gene positions
  pangenome/_cs_span.json                genes that have a CDS used for matching
  pangenome/anchors_*.tsv                Chinese Spring genes matched in each cultivar
  FUNC                                   IWGSC RefSeq v1.0 functional annotation (HC, representative)
Outputs:
  output/shared_region_genes.tsv         every HC gene in every region: class, presence in each cultivar
  output/shared_region_summary.tsv       per region: gene counts by class, % present per cultivar, NLRs absent somewhere
"""
import csv, glob, json, os, re, sys
from collections import defaultdict, Counter

FUNC = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
    "~/mnt/For_database/annotation/iwgsc_refseqv1.0_FunctionalAnnotation_v1/iwgsc_refseqv1.0_FunctionalAnnotation_v1__HCgenes_v1.0-repr.TEcleaned.TAB")


def gene_class(pf, desc):
    s = (pf + " " + desc).lower()
    if "pf00931" in s or "nb-arc" in s or "disease resistance protein" in s and "rpp" in s:
        return "NLR"
    if "pf13947" in s or "pf14380" in s or "gub_wak" in s or "wall-associated" in s:
        return "WAK/WAKL"
    kin = "pf00069" in s or "pf07714" in s or "kinase" in s
    lrr = "pf00560" in s or "pf13855" in s or "pf08263" in s or "leucine-rich" in s or "lrr" in s
    if kin and lrr:
        return "LRR-RLK"
    if "pf00954" in s or "s-locus" in s or "pf01453" in s or "lectin" in s and kin:
        return "lectin/S-locus RLK"
    if "pf01061" in s and "pf08370" in s or "pleiotropic drug resistance" in s:
        return "ABC transporter (PDR)"
    if kin:
        return "other kinase"
    if "chitinase" in s or "glucanase" in s or "thaumatin" in s or "pathogenesis-related" in s:
        return "PR protein"
    return "other"


def main():
    regions = json.load(open("shared_regions.json"))
    ref = json.load(open("output/_ref_cache.json"))["ref"]
    tested = set(json.load(open("pangenome/_cs_span.json")))
    cls = {}
    with open(FUNC, encoding="utf-8", errors="replace") as fh:
        r = csv.DictReader(fh, delimiter="\t")
        for row in r:
            g10 = row["Gene-ID"].split(".")[0]
            g11 = g10.replace("01G", "02G")
            cls[g11] = (gene_class(row.get("Pfam-IDs", "") + " " + row.get("Pfam-IDs-(Description)", ""),
                                   row.get("Human-Readable-Description", "")), row.get("Human-Readable-Description", ""))
    cult = {}
    for f in sorted(glob.glob("pangenome/anchors_*.tsv")):
        name = re.sub(r"^anchors_Triticum_aestivum_", "", os.path.basename(f))[:-4].split(".")[0]
        d = {row["v11_gene"]: row for row in csv.DictReader(open(f), delimiter="\t")}
        if len(d) > 500:
            cult[name] = d
    names = list(cult)
    rows, summ = [], []
    for R in regions:
        genes = sorted((p, g) for g, (c, p) in ref.items() if c == R["chr"] and R["lo"] <= p <= R["hi"])
        cnt = Counter(); pres = defaultdict(int); n_test = 0; nlr_var = []
        for p, g in genes:
            c, desc = cls.get(g, ("unannotated", ""))
            cnt[c] += 1
            row = {"region": R["id"], "chr": R["chr"], "gene": g, "pos_Mb": round(p, 4), "class": c, "description": desc}
            if g in tested:
                n_test += 1
                miss = []
                for n in names:
                    m = cult[n].get(g)
                    ok = bool(m and m["chr"] == R["chr"])
                    row[n] = "1" if ok else "0"
                    pres[n] += ok
                    if not ok:
                        miss.append(n)
                if c in ("NLR", "WAK/WAKL") and miss:
                    nlr_var.append("%s(%s: absent in %d)" % (g, c, len(miss)))
            else:
                for n in names:
                    row[n] = "NA"
            rows.append(row)
        s = {"region": R["id"], "chr": R["chr"], "start_Mb": R["lo"], "end_Mb": R["hi"], "diseases": "; ".join(R["diseases"]),
             "HC_genes": len(genes), "NLR": cnt["NLR"], "WAK/WAKL": cnt["WAK/WAKL"], "LRR-RLK": cnt["LRR-RLK"],
             "lectin/S-locus RLK": cnt["lectin/S-locus RLK"], "other kinase": cnt["other kinase"],
             "ABC transporter (PDR)": cnt["ABC transporter (PDR)"], "PR protein": cnt["PR protein"], "genes_tested": n_test}
        for n in names:
            s["%present_" + n] = round(100 * pres[n] / n_test, 1) if n_test else ""
        s["NLR/WAK genes absent in >=1 cultivar"] = len(nlr_var)
        s["examples"] = ", ".join(nlr_var[:6])
        summ.append(s)
    with open("output/shared_region_genes.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["region", "chr", "gene", "pos_Mb", "class", "description"] + names, delimiter="\t")
        w.writeheader(); w.writerows(rows)
    with open("output/shared_region_summary.tsv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(summ[0].keys()), delimiter="\t")
        w.writeheader(); w.writerows(summ)
    print("regions", len(summ), "genes", len(rows), "cultivars", len(names))
    for s in summ:
        print(s["region"], s["chr"], s["start_Mb"], s["end_Mb"], "genes", s["HC_genes"], "NLR", s["NLR"], "WAK", s["WAK/WAKL"], "var", s["NLR/WAK genes absent in >=1 cultivar"])


if __name__ == "__main__":
    main()
