"""Dec 2026: record the trait extension of the expression module in curation/expression_degs/ (run in the scratch folder of build_traits.py).
Appends the new papers to papers_screened.tsv, rewrites contrasts_included.tsv from web/expr_degs.json and adds a trait section to README.md."""
import csv, json, glob, os, datetime, re
D = "/home/claude/wheatnhr-atlas/curation/expression_degs/"
WEB = "/home/claude/wheatnhr-atlas/web/"
screen = list(csv.DictReader(open("screen.tsv"), delimiter="\t"))
rep = dict(l.rstrip("\n").split("\t", 1) for l in open("build_traits_report.tsv"))
outs = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob("out/*.json")}
E = json.load(open(WEB + "expr_degs.json"))
used = {s["pmcid"]: s for s in E["S"]}
with open(D + "papers_screened.tsv", "a", newline="") as fh:
    w = csv.writer(fh, delimiter="\t")
    for r in screen:
        p = r["pmcid"]; o = outs.get(p)
        cand = r["deg"] == "True" and r["seq"] == "True" and r["host"] == "True" and int(r["nsup"]) > 0
        if not cand: dec = "not screened further: no host DEG study with supplementary files (pathogen-side, review, or no supplement)"
        elif o is None: dec = "not processed"
        elif not o["contrasts"]: dec = "no machine-readable DEG table (DEGs given as figures, PDF tables or without fold changes)"
        else: dec = rep.get(p, "")
        s = used.get(p)
        w.writerow([p, r["year"], r["first_author"], r["title"], r["journal"], r["doi"], r["traits"], "yes" if cand else "no", r["sup"], len(o["contrasts"]) if o else "", dec, s["id"] if s else "", s["disease"] if s else ""])
with open(D + "contrasts_included.tsv", "w", newline="") as fh:
    w = csv.writer(fh, delimiter="\t")
    w.writerow(["study_id", "citation", "trait", "pmcid", "doi", "contrast", "n_DEGs", "direction_only", "significance_column"])
    for c in E["C"]:
        s = E["S"][c[0]]
        w.writerow([s["id"], s["cite"], c[5] if len(c) > 5 else s["disease"], s["pmcid"], s["doi"], c[1], c[2], "yes" if c[3] else "no", c[4]])
txt = open(D + "README.md").read()
new = f"""
## Extension to all atlas traits (December 2026)
The module was extended from the 15 biotic diseases to every kind of trait the atlas holds. Scripts: `traits_dec2026/` (`search_traits.py`, `screen_traits.py`, `extract.py`, `build_traits.py`, `curation_traits.py`).
1. **Search.** PubMed Central open-access, wheat AND RNA-seq/transcriptome/DEG AND one query per trait (53 queries; the trait label equals the atlas trait-class name so that DEGs link to loci of the same trait). {len(screen)} new candidate papers beyond the 574 disease papers (`papers_screened.tsv`, 'diseases_searched' column holds the traits matched).
2. **Screen and extract.** As for the diseases (host DEG study with supplementary tables holding IWGSC gene IDs and fold changes).
3. **Filter.** As for the diseases. The abiotic-stress exclusion no longer applies. Excluded: meta-analyses, nanoparticle/biochar/biostimulant/chitosan/priming/elicitor/fungicide/mycotoxin treatment studies, pangenome and genome-wide family-identification papers, and GO/KEGG, epigenetic and non-coding tables.
4. **Trait.** Each study takes the atlas trait class whose keywords occur most in its title (weight 100) and abstract; a contrast gets its own trait when its label names one other trait that the study also covers (e.g. salt in a drought and salt paper).
5. **Result.** {len(E['S'])} studies, {len(E['C'])} contrasts, {len(E['G']):,} genes (expr_degs.json built {E['built']}).
"""
marker = "\n## Files"
txt = txt.replace(marker, new + marker, 1) if "## Extension to all atlas traits" not in txt else txt
txt = txt.replace("- `contrasts_included.tsv`: every contrast in the atlas, with its study, DEG count and significance column.", "- `contrasts_included.tsv`: every contrast in the atlas, with its study, trait, DEG count and significance column.")
open(D + "README.md", "w").write(txt)
print("papers appended;", len(E["S"]), "studies;", len(E["C"]), "contrasts")
