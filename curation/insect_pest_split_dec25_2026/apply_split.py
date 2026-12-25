#!/usr/bin/env python3
"""Split the generic trait class "Wheat insect pests" into one class per organism (Dec 2026).

Run from the repository root:  python3 -I curation/insect_pest_split_dec25_2026/apply_split.py
Idempotent: a second run finds no generic records and changes nothing.
Organism for every source paper was read from the paper's title, abstract and tables (papers on the owner's Mac,
PubMed, publisher pages); see README.md next to this file for the per-source table.
"""
import json, glob, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WEB = os.path.join(ROOT, "web")
GENERIC = "Wheat insect pests"

EAG, RWA, SUNN = "English grain aphid", "Russian wheat aphid", "Sunn pest"
HF, WBM, WSS = "Hessian fly", "Wheat blossom midge", "Wheat stem sawfly"
RLN, CCN = "Root lesion nematode", "Cereal cyst nematode"

BY_SOURCE = {
    "EX_10_1007_S00122_026_05377_5": EAG, "EX_10_3390_AGRONOMY14030637": EAG, "EX_10_1007_S00122_011_1704_7": EAG,
    "EX_10_1038_S41598_021_80996_0": RLN, "EX_10_1007_S00122_019_03495_X": RLN, "EX_10_1007_S001220050451": RLN,
    "EX_10_1046_J_1439_0523_2000_00451_X": RLN,
    "EX_10_1007_S00122_012_2037_X": HF, "EX_10_1371_JOURNAL_PONE_0191305": HF, "EX_10_3390_GENES14091812": HF,
    "EX_10_1002_CSC2_70020": HF, "EX_10_1002_CSC2_70104": HF, "EX_10_1007_S00122_020_03642_9": HF,
    "EX_10_1007_S00122_021_03936_6": HF, "EX_10_1007_S11032_019_0927_1": HF, "EX_10_1007_S11032_007_9119_5": HF,
    "EX_10_1007_S00122_019_03419_9": WBM,
    "EX_10_1007_S10681_010_0227_7": CCN, "EX_10_1007_S42976_021_00159_9": CCN, "EX_10_1094_PHYTO_02_16_0054_FI": CCN,
    "EX_10_1007_S00122_015_2512_2": RWA, "EX_10_2135_CROPSCI2011_06_0331": RWA, "EX_10_1155_2011_302543": RWA,
    "EX_10_2135_CROPSCI2014_12_0852": WSS,
}
# Two papers cover several organisms in one table: assigned record by record (ids from the tables in the PDFs).
def idnum(i): return int(i[3:]) if re.fullmatch(r"EXB\d{6}", i) else -1
MIXED = {
    "EX_10_1007_S11032_012_9790_Z": lambda n: CCN if 64380 <= n <= 64390 else RLN if 64391 <= n <= 64402 else None,   # Mulki 2012 Table 1a CCN, 1b P. neglectus
    "EX_10_1007_S11032_013_9924_Y": lambda n: SUNN if 19093 <= n <= 19099 else RWA if 19100 <= n <= 19101 else
                                              WSS if 19102 <= n <= 19106 else HF if 19107 <= n <= 19109 else None,    # Joukhadar 2013 Table 1
}
# Paper-list entries (PA_) of the two mixed papers carry one class: the organism with most records.
PA_MIXED = {"EX_10_1007_S11032_012_9790_Z": RLN, "EX_10_1007_S11032_013_9924_Y": SUNN}
# Paper entries kept in seed_ab01.json's papers dictionary (not as PA_ reports)
PAPERS_DICT = {"PA_EX_SIMKOVA2011": RWA}
# Duplicate classes folded into the class that names the same single trait.
FOLD = {"Hessian fly resistance": HF, "Cereal cyst nematode resistance": CCN}

SCHMIDT = dict(
    src="EX_10_1046_J_1439_0523_2000_00451_X",
    citation="Schmidt; McIntyre; Thompson; Seymour; Liu (2005) Quantitative trait loci for root lesion nematode (Pratylenchus thornei) resistance in Middle-Eastern landraces and their potential for introgression into Australian bread wheat. Australian Journal of Agricultural Research https://doi.org/10.1071/AR05016",
    url="https://doi.org/10.1071/AR05016", short="Schmidt et al. (2005)",
    title="Quantitative trait loci for root lesion nematode (Pratylenchus thornei) resistance in Middle-Eastern landraces and their potential for introgression into Australian bread wheat",
    journal="Australian Journal of Agricultural Research",
    names={"EXB077682": "gdm6.1", "EXB077698": "gdm43", "EXB077701": "gdm132"},      # P values match Table 1/2 rows exactly
    pve={"EXB077690": "16.0", "EXB077698": "5.0"},                                    # 2001 %Var of the row whose P value is stored
)

stats = {"records": 0, "pa": 0, "folded": 0, "by_class": {}}
def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False))

for path in sorted(glob.glob(os.path.join(WEB, "seed_*.json"))):
    txt = open(path, encoding="utf-8").read()
    if GENERIC not in txt and not any(k in txt for k in FOLD) and SCHMIDT["src"] not in txt:
        continue
    d = json.loads(txt)
    if not isinstance(d, dict) or "reports" not in d:
        continue
    changed = False
    for r in d["reports"]:
        i, dis, src = str(r.get("id", "")), r.get("disease"), r.get("source")
        if i.startswith("PA_"):
            s = i[3:]
            if dis == GENERIC:
                new = PA_MIXED.get(s) or BY_SOURCE.get(s)
                if not new: sys.exit("no class for paper entry " + i)
                r["disease"] = new; stats["pa"] += 1; changed = True
                if s in PA_MIXED:
                    r["notes"] = (r.get("notes", "") + "; paper covers several organisms: each record sits under its own organism class").lstrip("; ")
                if s == SCHMIDT["src"]:
                    r["authors"], r["title"], r["journal"] = SCHMIDT["short"], SCHMIDT["title"], SCHMIDT["journal"]
                    r["link"] = SCHMIDT["url"]
                    r["notes"] = "22 locus records imported in the December 2026 bulk import; citation corrected Dec 2026 (the extraction workbook gave DOI 10.1046/j.1439-0523.2000.00451.x, but the PDF and every P value match Schmidt et al. 2005)"
            continue
        if dis in FOLD:
            r["disease"] = FOLD[dis]; stats["folded"] += 1; changed = True
            continue
        if dis != GENERIC:
            continue
        if src in MIXED:
            new = MIXED[src](idnum(i))
        else:
            new = BY_SOURCE.get(src)
        if not new: sys.exit("no class for record %s of %s" % (i, src))
        r["disease"] = new
        r["note"] = r["note"].replace("Insect/pest resistance", new + " resistance")
        r["evidence"] = "trait as reported: Insect/pest resistance; organism taken from the paper (Dec 2026): " + new
        if src == SCHMIDT["src"]:
            r["note"] = r["note"].replace("reported by DOI 10.1046/j.1439-0523.2000.00451.x", "reported by " + SCHMIDT["short"])
            if i in SCHMIDT["names"]:
                old = r["name"]; r["name"] = r["marker"] = SCHMIDT["names"][i]
                r["note"] = r["note"].replace("Peak marker: %s." % old, "Peak marker: %s." % r["marker"])
                r["note"] += " Marker name corrected Dec 2026 (stored as the chromosome only; the P value identifies the table row)."
            if i in SCHMIDT["pve"]:
                r["pve"] = SCHMIDT["pve"][i]
                r["note"] += " Variance explained corrected Dec 2026 to the %Var of the same table row as the stored P value."
        stats["records"] += 1; stats["by_class"][new] = stats["by_class"].get(new, 0) + 1; changed = True
    pp = d.get("papers")
    if isinstance(pp, dict):
        for k, v in pp.items():
            if v.get("disease") == GENERIC:
                v["disease"] = PAPERS_DICT[k]; stats["pa"] += 1; changed = True
    if SCHMIDT["src"] in (d.get("sources") or {}):
        e = d["sources"][SCHMIDT["src"]]
        e["citation"], e["url"], e["short"] = SCHMIDT["citation"], SCHMIDT["url"], SCHMIDT["short"]; changed = True
    if changed:
        dump(path, d); print("wrote", os.path.basename(path))

# expression studies (expr_degs.json): four studies carry the generic class
EXPR = {"E039": "Maize weevil", "E109": "Greenbug", "E116": "Greenbug", "E154": "Cereal leaf beetle"}
p = os.path.join(WEB, "expr_degs.json"); t = open(p, encoding="utf-8").read(); n = 0
for k, v in EXPR.items():
    pat = re.compile(r'("id":"%s",[^{}]*?"disease":)"%s"' % (k, GENERIC))
    t, c = pat.subn(r'\1"%s"' % v, t); n += c
open(p, "w", encoding="utf-8").write(t); print("expression studies re-classed:", n)

# index.html: class list, umbrella list, plant-part rule
p = os.path.join(WEB, "index.html"); s = open(p, encoding="utf-8").read(); o = s
for old in ['["Wheat insect pests","#c07a2a","Insect"],', '["Hessian fly resistance","#9a6b2f","Insect"],',
            '["Cereal cyst nematode resistance","#8a6d3b","Nematode"],']:
    s = s.replace(old, "")
if '["Russian wheat aphid"' not in s:
    s = s.replace('["Wheat stem sawfly","#a9682b","Insect"],',
                  '["Wheat stem sawfly","#a9682b","Insect"],["Russian wheat aphid","#d08a2e","Insect"],["Greenbug","#c9a227","Insect"],'
                  '["Sunn pest","#8c5a2b","Insect"],["Cereal leaf beetle","#a3772f","Insect"],["Maize weevil","#7d6a4f","Insect"],', 1)
s = s.replace('"Vegetation indices",\n "Wheat insect pests","Tillering', '"Vegetation indices",\n "Tillering')
s = s.replace('case "Insect":return T(/stem sawfly|hessian fly/)?"stem":T(/blossom midge/)?"spike":"plant";',
              'case "Insect":return T(/stem sawfly|hessian fly/)?"stem":T(/blossom midge|sunn pest|maize weevil/)?"spike":T(/russian wheat aphid|greenbug|cereal leaf beetle/)?"leaf":"plant";')
if s != o:
    open(p, "w", encoding="utf-8").write(s); print("index.html updated")
print(stats)
