"""Dec 2026: add the non-disease traits to web/expr_degs.json (the file built in Nov 2026 for 15 biotic diseases is kept as it is; new studies are appended).
Run in the scratch folder holding screen.tsv, out/*.json (extract.py) and txt/*.txt:  python3 build_traits.py /path/to/web/
A study gets the atlas trait class whose keywords occur most in its title (x100) and abstract; a contrast gets its own trait when its label names a single other
trait the study also covers (e.g. 'salt' in a drought + salt paper). Filters as in scripts/build.py: |log2FC| >= 1 and p < 0.05 where a p column exists, >= 10 genes."""
import csv, json, glob, re, sys, datetime
from collections import Counter, defaultdict
WEB = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/wheatnhr-atlas/web/"
DKW = {  # biotic diseases of the Nov 2026 build (scripts/build.py); a new study whose title names one of them is filed under that disease
 "Fusarium head blight": r"fusarium head blight|\bFHB\b|head blight|F(usarium|\.) graminearum|scab",
 "Fusarium crown rot": r"crown rot|F(usarium|\.) pseudograminearum|F(usarium|\.) culmorum",
 "Spot blotch": r"spot blotch|Bipolaris sorokiniana|B\. sorokiniana|Cochliobolus sativus",
 "Tan spot": r"tan spot|Pyrenophora tritici-repentis|ToxA",
 "Septoria nodorum blotch": r"(Para)?stagonospora nodorum|Septoria nodorum|P\. nodorum",
 "Septoria tritici blotch": r"Zymoseptoria|Septoria tritici|Mycosphaerella graminicola|Z\. tritici|\bSTB\b",
 "Wheat blast": r"wheat blast|Magnaporthe oryzae|Pyricularia oryzae",
 "Sharp eyespot": r"sharp eyespot|Rhizoctonia cerealis",
 "Eyespot": r"(?<!sharp )eyespot|Oculimacula",
 "Take-all": r"take-all|Gaeumannomyces",
 "Leaf rust": r"leaf rust|Puccinia triticina|P\. triticina|\bLr\d",
 "Stripe rust": r"stripe rust|yellow rust|Puccinia striiformis|P\. striiformis|\bPst\b|\bYr\d",
 "Stem rust": r"stem rust|Puccinia graminis|P\. graminis|\bPgt\b|\bSr\d",
 "Powdery mildew": r"powdery mildew|Blumeria|\bBgt\b|\bPm\d",
 "Common bunt": r"common bunt|Tilletia caries|Tilletia foetida",
 "Dwarf bunt": r"dwarf bunt|Tilletia controversa",
 "Karnal bunt": r"karnal bunt|Tilletia indica",
 "Wheat streak mosaic virus": r"wheat streak mosaic|\bWSMV\b",
 "Barley yellow dwarf virus": r"barley yellow dwarf|\bBYDV\b",
 "Wheat dwarf virus": r"wheat dwarf virus|\bWDV\b",
 "Wheat yellow mosaic virus": r"wheat yellow mosaic|\bWYMV\b",
 "Soil-borne cereal mosaic virus": r"soil-borne (cereal|wheat) mosaic|\bSBCMV\b|\bSBWMV\b",
 "Bacterial leaf streak": r"bacterial leaf streak|Xanthomonas translucens",
 "Cereal cyst nematode": r"cereal cyst nematode|Heterodera (avenae|filipjevi)",
 "Root-knot nematode": r"root-knot|Meloidogyne",
 "Root lesion nematode": r"root lesion nematode|Pratylenchus",
}
KW = {  # specific atlas classes first: ties go to the earlier (more specific, stress before development) entry
 "Drought stress": r"drought|water[- ](deficit|deficiency|stress|shortage|limit)|\bPEG\b|osmotic",
 "Heat stress": r"heat[- ](stress|shock|tolerance|wave)|high[- ]temperature|terminal heat|thermotoleran",
 "Cold and frost stress": r"cold[- ](stress|acclimation|tolerance|hardiness)|freez|frost|chilling|low[- ]temperature",
 "Salinity stress": r"\bsalt\b|salinity|\bNaCl\b",
 "Waterlogging stress": r"waterlogg|submerg|hypoxi|flooding",
 "Cadmium Toxicity": r"cadmium|\bCd\b",
 "Aluminium toxicity": r"alumin(i)?um|\bAl3\+",
 "Nitrogen use efficiency": r"nitrogen|nitrate|\bNUE\b|ammonium|N[- ]deficien",
 "Phosphorus use efficiency": r"phosph(orus|ate)[- ]?(deficien|starv|use)|\bPi\b[- ]starv|low P\b|phosphate",
 "Potassium use efficiency": r"potassium|K\+[- ]deficien|low[- ]K\b",
 "Grain zinc (Zn)": r"\bzinc\b(?![- ]finger)|\bZn\b|iron and zinc|biofortification",
 "Grain iron (Fe)": r"iron[- ](deficien|homeost|uptake|content)|grain iron|\bFe\b",
 "Grain selenium (Se)": r"selenium",
 "Water use efficiency": r"water[- ]use efficiency|transpiration efficiency|\bWUE\b",
 "Vernalization response": r"vernali[sz]ation|\bVRN\d",
 "Photoperiod response": r"photoperiod|day[- ]?length|\bPPD",
 "Earliness per se": r"earliness per se|\bEps\b",
 "Days to anthesis": r"anthesis (date|time)|days to anthesis",
 "Days to flowering": r"flowering (time|date)|days to flowering",
 "Days to heading": r"heading (date|time)|days to heading|floral transition|spike development|reproductive transition|spikelet initiation",
 "Grain filling period": r"grain[- ]filling (period|duration)|duration of grain filling",
 "Grain filling rate": r"grain[- ]filling|grain development|endosperm development|seed development|kernel development",
 "Pre-harvest sprouting": r"pre-?harvest sprouting|\bPHS\b|sprouting",
 "Seed dormancy": r"dormancy|dormant",
 "Germination and seedling vigour": r"germination|seedling vigou?r|seed vigou?r|\bimbibition",
 "Coleoptile length": r"coleoptile",
 "Leaf senescence": r"senescence|stay-green",
 "Stem strength": r"stem strength|basal stem",
 "Lodging resistance": r"lodging|stem lignin",
 "Plant height": r"plant height|dwarf|\bRht|stem elongation|internode",
 "Tiller number": r"tillering|tiller number|tiller bud|\btiller",
 "Glaucousness and cuticular wax": r"cuticular wax|glaucous|epicuticular|\bwax\b|cuticle",
 "Leaf rolling": r"leaf rolling",
 "Plant architecture": r"leaf angle|plant architecture|leaf (shape|size|width)",
 "Spike length": r"spike length",
 "Spike compactness": r"compact(ed)? spike|dense[- ]spike|spike compactness|spike density",
 "Supernumerary spikelets": r"supernumerary spikelet|paired spikelet",
 "Spikelet number per spike": r"spikelet number",
 "Spike morphology": r"spike (morphology|architecture)|branched spike|spikelet",
 "Grain number per spike": r"grain number per spike|kernel number per spike",
 "Fertile spikelet number": r"fertile spikelet|floret",
 "Awn traits": r"\bawn",
 "Anther extrusion": r"anther extrusion",
 "Female sterility": r"female steril",
 "Restorer of fertility": r"restorer|fertility restor|\bRf\d",
 "Apomixis": r"apomix",
 "Male sterility and cytoplasmic male sterility": r"male[- ]steril|anther|pollen|thermo-?sensitive genic|photo-?thermo-?sensitive|\bTGMS\b|\bCMS\b",
 "Hybrid necrosis": r"hybrid necrosis|hybrid weakness",
 "Grain length": r"grain length|kernel length",
 "Grain width": r"grain width|kernel width",
 "Grain area and shape": r"grain (shape|area)",
 "Thousand grain weight": r"grain (weight|size)|kernel (weight|size)|thousand[- ]grain|\bTGW\b",
 "Grain protein content": r"grain protein|protein content|storage protein",
 "Amylose content": r"amylose",
 "Starch content": r"starch|amylopectin",
 "Dough rheology": r"dough|rheolog",
 "Gluten strength and content": r"gluten|gliadin|glutenin",
 "Grain hardness": r"grain hardness|puroindoline|kernel hardness|\bPin[ab]\b",
 "Late maturity alpha-amylase": r"late maturity alpha-amylase|\bLMA\b",
 "Falling number": r"falling number",
 "Yellow pigment content": r"yellow pigment|carotenoid|flour colou?r|lipoxygenase",
 "Blue aleurone": r"blue aleurone",
 "Purple pericarp": r"purple (grain|pericarp)",
 "Grain colour": r"grain colou?r|red grain",
 "Anthocyanin pigmentation of coleoptile, culm and auricle": r"anthocyanin|flavonoid",
 "Water-soluble carbohydrates": r"water-soluble carbohydrate|\bWSC\b|fructan",
 "Stem reserve mobilization": r"reserve mobili[sz]ation|stem reserve",
 "Root system architecture": r"root (system|development|growth|architecture|hair)|lateral root",
 "Photosynthetic rate": r"photosynthetic rate|net photosynthe",
 "Chlorophyll fluorescence": r"chlorophyll fluorescence|Fv/Fm",
 "Chlorophyll content (SPAD)": r"chlorophyll|photosynth|chloroplast|\bSPAD\b",
 "Stomatal traits": r"stomat",
 "Hessian fly": r"hessian fly|mayetiola",
 "English grain aphid": r"sitobion|english grain aphid",
 "Wheat stem sawfly": r"sawfly|cephus",
 "Wheat blossom midge": r"midge|sitodiplosis",
 "Wheat insect pests": r"insect|herbivor|weevil|curl mite|\bmite|greenbug|schizaphis|aphid|diuraphis",
 "Transformation response": r"transformation efficiency|genetic transformation",
 "Tissue culture response and totipotency": r"callus|regeneration|somatic embryo|tissue culture",
 "Herbicide resistance": r"herbicide|glyphosate|safener",
 "Radiation use efficiency": r"UV-?B|ultraviolet|high light|light stress|\bshade|low light",
 "Biological nitrification inhibition": r"nitrification inhibition|\bBNI\b",
 "Plant-microbe interaction (PGPR)": r"\bPGPR\b|plant growth-promoting|rhizobacteri|mycorrhiz|arbuscular|endophyt",
}
KW = {**DKW, **KW}
SKIP_LAB = re.compile(r"CUT&Tag|ChIP|H3K\d|methyl|ATAC|\bpeaks?\b|lncRNA|circRNA|miRNA|\bGO\b|KEGG|enrich|pathway|primer|qRT|qPCR|SNP|InDel|variant|marker|haplotype|BSA|QTL|homolog|ortholog|miRNA target|effector|secret|fungal gene|pathogen gene|\bmeta\b", re.I)
SKIP_TITLE = re.compile(r"heterosis|meta-?analys|meta-?transcriptom|integrat\w* analysis of (public|multiple)|biocontrol|bio-control|nanoparticle|biochar|biostimulant|chitosan|priming|elicitor|fungicide|mycotoxin|deoxynivalenol|zearalenone|pan-?genom|zygot|sub-?genome (activation|asymmetr|dominan)|genome-wide (identification|analysis) of", re.I)
STAT = re.compile(r"padj|p\.?adj|fdr|q[\s_.-]*val|adj|corrected", re.I)

def cite(r):
    a = (r["first_author"] or "").split(" ")[0] or "Anon"
    return f"{a} et al. ({r['year']})"

ORDER = {t: i for i, t in enumerate(KW)}
def score(txt_title, txt_abs):
    sc = Counter()
    for t, rx in KW.items():
        nt = len(re.findall(rx, txt_title, re.I)); na = len(re.findall(rx, txt_abs, re.I))
        if nt or na >= 3: sc[t] = nt * 100 + na
    return sc

def best(sc):
    return sorted(sc.items(), key=lambda x: (-x[1], ORDER[x[0]]))

def main():
    old = json.load(open(WEB + "expr_degs.json"))
    S, C, GENES = old["S"], old["C"], defaultdict(dict)
    for k, a in old["G"].items():
        for i in range(0, len(a), 2): GENES[k][a[i]] = a[i + 1]
    have = {s["pmcid"] for s in S}
    G = json.load(open(WEB + "genes_all.json"))
    hc = set(); v21 = {}
    for c, rows in G["g"].items():
        for g in rows:
            hc.add(f"{c}:{g[1]}")
            v = g[5] if len(g) > 5 else None
            if isinstance(v, int) and v >= 0: v21[f"TraesCS{c}03G{str(v).zfill(7)}"] = f"{c}:{g[1]}"
            elif isinstance(v, str): cc, n = v.split(":"); v21[f"TraesCS{cc}03G{n.zfill(7)}"] = f"{c}:{g[1]}"
    def key(gid):
        m = re.match(r"TraesCS([1-7][ABD]|U)0([12])G(\d{6})$", gid)
        if m:
            k = f"{m.group(1)}:{int(m.group(3))}"; return k if k in hc else None
        m = re.match(r"TraesCS([1-7][ABD]|U)03G(\d{7})$", gid)
        if m: return v21.get(gid)
        return None
    M = {r["pmcid"]: r for r in csv.DictReader(open("screen.tsv"), delimiter="\t")}
    report = []; nS0 = len(S)
    for f in sorted(glob.glob("out/*.json")):
        d = json.load(open(f)); p = d["pmcid"]; r = M.get(p)
        if not r or not d["contrasts"] or p in have: continue
        if SKIP_TITLE.search(r["title"]): report.append((p, "skipped: " + SKIP_TITLE.search(r["title"]).group(0))); continue
        txt = open(f"txt/{p}.txt", errors="ignore").read()
        sc = score(r["title"], txt[:6000])
        dsc = {t: n for t, n in sc.items() if t in DKW and n >= 100}
        if dsc: sc = Counter(dsc)   # a title that names a disease: file it under the disease
        if not sc: report.append((p, "skipped: trait keywords not in title or abstract")); continue
        rank = best(sc); trait = rank[0][0]; others = [t for t, n in rank[1:] if n >= 3 and t not in DKW]
        kept = []
        for c in d["contrasts"]:
            lab = c["label"]
            if SKIP_LAB.search(lab): continue
            has_p = bool(c.get("p_col"))
            if not has_p and not c.get("direction_only") and c["n"] > 30000: continue
            genes = {}
            for gid, (fc, pv) in c["genes"].items():
                k = key(gid)
                if not k or fc is None or fc != fc: continue
                if c.get("direction_only"): genes[k] = fc; continue
                if abs(fc) < 1: continue
                if has_p and (pv is None or pv >= 0.05): continue
                genes[k] = fc
            if len(genes) >= 10: kept.append((lab, genes, int(bool(c.get("direction_only"))), c.get("p_col", ""), c.get("file", "")))
        def _clean(lab):
            parts = [re.sub(r"\.(xlsx?|xlsm|csv|tsv|txt|zip|gz|docx)(\.txt)?$", "", x.strip().split(":")[-1].strip(), flags=re.I) for x in lab.split("|")]
            parts = [x for x in parts if x and not re.fullmatch(r"(log2?[\s_.()-]*(fold[\s_.-]*change|fc|ratio)[\s_.()a-z/-]*|logfc|fold[\s_.-]*change|fc|unshrunk\.logfc)", x, re.I)]
            return " · ".join(dict.fromkeys(parts))
        merged = []
        for t in kept:
            k = (_clean(t[0]), t[4]); hit = None
            for i, u in enumerate(merged):
                if u[0] != k: continue
                a_, b_ = set(t[1]), set(u[1][1]); j = len(a_ & b_) / max(1, len(a_ | b_))
                if j >= 0.6 or (bool(t[3]) != bool(u[1][3]) and len(a_ & b_) >= 0.8 * min(len(a_), len(b_))): hit = i; break
            if hit is None: merged.append((k, t)); continue
            cur = merged[hit][1]
            if (bool(t[3]) and not bool(cur[3])) or (bool(t[3]) == bool(cur[3]) and len(t[1]) > len(cur[1])): merged[hit] = (k, t)
        kept = [t for _, t in merged]
        kept.sort(key=lambda x: -len(x[1])); final = []
        for lab, g, dr, pc, fcc in kept:
            if any(len(set(g) & set(h[1])) >= 0.9 * len(g) and len(h[1]) > len(g) for h in final): continue
            if any(set(g) == set(h[1]) for h in final): continue
            final.append((lab, g, dr, pc, fcc))
        if not final: report.append((p, "skipped: no usable contrast after filters")); continue
        si = len(S)
        S.append({"id": f"E{si+1:03d}", "pmcid": p, "doi": r["doi"], "cite": cite(r), "title": r["title"].rstrip("."), "journal": r["journal"], "year": int(r["year"] or 0), "disease": trait})
        for lab, g, dr, pc, fcc in final:
            ci = len(C); clean = _clean(lab)
            if not clean or re.fullmatch(r"sheet\s*\d*( \(direction only\))?", clean, re.I):
                fn = re.sub(r"\.(xlsx?|xlsm|csv|tsv|txt|zip|gz|docx)$", "", fcc or "", flags=re.I); clean = fn or "DEGs"
            clean = re.sub(r"\s+", " ", clean).strip()
            row = [si, clean[:120], len(g), dr, pc[:40]]
            hit = [t for t in [trait] + others if re.search(KW[t], clean, re.I)]
            if len(hit) == 1 and hit[0] != trait: row.append(hit[0])
            C.append(row)
            for k, fc in g.items(): GENES[k][ci] = max(-99, min(99, round(fc * 10))) if not dr else (10 if fc > 0 else -10)
        report.append((p, f"{trait}: {len(final)} contrasts, {sum(len(x[1]) for x in final)} DEGs"))
    out = {"built": datetime.date.today().isoformat(), "S": S, "C": C,
           "G": {k: [x for ci, v in sorted(v.items()) for x in (ci, v)] for k, v in sorted(GENES.items())}, "note": old["note"]}
    json.dump(out, open(WEB + "expr_degs.json", "w"), separators=(",", ":"))
    with open("build_traits_report.tsv", "w") as fh:
        for p, m in report: fh.write(f"{p}\t{m}\n")
    print(len(S) - nS0, "new studies;", len(S), "studies", len(C), "contrasts", len(GENES), "genes", Counter(s["disease"] for s in S[nS0:]).most_common())

if __name__ == "__main__": main()
