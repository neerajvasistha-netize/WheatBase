# Second step for the default GEAR tail (WheatBase, 24 Dec 2026): Dual-GEAR check, then NCBI BLAST.
# Assembled from three cells that were run one after another in the same Python session (python 3.13.18, primer3-py 2.4.0);
# this single file has not been run as one script. It needs the variables of design_gear_tail.py, so run that first in the same session:
#     exec(open("design_gear_tail.py").read())
# Results: gear_tail_dual_check.json and gear_tail_final_check.json (copies in this folder).
import primer3, json, time, re, urllib.request, urllib.parse, itertools, collections

# ---------- A. Dual-GEAR layout: 12 best tails of the plain GEAR check, each placed in front of the FAM tail and of the HEX tail ----------
FAMT = "GAAGGTGACCAAGTTCATGCT"; HEXT = "GAAGGTCGGAGTCAACGGATT"     # standard KASP FAM and HEX tails used by the KASP tool
cands = [s for n, w, s in res[:12]]
P = panel[:200]; R = rev[:200]; P2 = panel[200:400]

def dual_problems(tail, p, other, p2):
    n = 0
    for dye in (FAMT, HEXT):                      # the 40-nt tail can sit on the first-allele (FAM) or second-allele (HEX) primer
        n += problems(tail + dye + p, other)
    core = (tail + FAMT + p)[-60:]                # tailed FAM primer against the untailed HEX primer of the same reaction
    if primer3.calc_heterodimer(core, HEXT + p2, **COND).dg < -6000: n += 1
    core = (tail + HEXT + p)[-60:]
    if primer3.calc_heterodimer(core, FAMT + p2, **COND).dg < -6000: n += 1
    return n

base_dual = sum(problems(FAMT + p, r) + problems(HEXT + p, r) for p, r in zip(P, R))
print("baseline, dye-tailed primers without the 40-nt tail (200 primers): problems =", base_dual)
out = []
for s in cands:
    n = sum(dual_problems(s, p, r, q) for p, r, q in zip(P, R, P2))
    out.append((n, cands.index(s), s))
out.sort()
for n, rank, s in out: print(n, "plain-GEAR rank", rank + 1, s)
# Result of the run: best = GCTACTCACCTGCAAACACGGTCATAGATTAGCCTCCTTC (plain-GEAR rank 5; 13 Dual-GEAR problems against 25 without the tail; 18 plain-GEAR problems = untailed baseline)
TAIL = out[0][2]

# ---------- B. statistics of the chosen tail ----------
def longest_run(s): return max(len(list(g)) for _, g in itertools.groupby(s))
def longest_selfcomp(s):
    best = 0
    for L in range(2, len(s)):
        if any(s[i:i+L] == rc(s[i:i+L]) for i in range(len(s) - L + 1)): best = L
    return best
def longest_shared_both(a, b):
    best = 0
    for L in range(1, 20):
        if any(a[i:i+L] in b or rc(a[i:i+L]) in b for i in range(len(a) - L + 1)): best = L
    return best
hp = primer3.calc_hairpin(TAIL, **COND); hd = primer3.calc_homodimer(TAIL, **COND)
stats = {"tail": TAIL, "length": len(TAIL), "gc_percent": round(gc(TAIL), 1), "composition": {b: TAIL.count(b) for b in "ACGT"},
 "tm_c_primer3": round(primer3.calc_tm(TAIL, mv_conc=50, dv_conc=1.5, dntp_conc=0.2, dna_conc=250), 1),
 "longest_run": longest_run(TAIL), "longest_self_complementary_stretch_nt": longest_selfcomp(TAIL),
 "hairpin_dg_cal_per_mol_55C": round(hp.dg, 1), "homodimer_dg_cal_per_mol_55C": round(hd.dg, 1),
 "longest_shared_stretch_with_FAM_tail_nt": longest_shared_both(TAIL, FAMT), "longest_shared_stretch_with_HEX_tail_nt": longest_shared_both(TAIL, HEXT),
 "seed": SEED, "primer3_py": primer3.__version__, "conditions": COND}

# ---------- C. NCBI BLAST through the URL API (blastn, short-query settings), wheat and green plants ----------
URL = "https://blast.ncbi.nlm.nih.gov/Blast.cgi"
def call(params, post=False, timeout=240):
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(URL, data=data) if post else urllib.request.Request(URL + "?" + data.decode())
    req.add_header("User-Agent", "WheatBase-tail-check/1.0 (python urllib)")
    with urllib.request.urlopen(req, timeout=timeout) as r: return r.read().decode("utf-8", "replace")
jobs = {}
for name, q in (("Triticum aestivum", "Triticum aestivum[Organism]"), ("Viridiplantae", "Viridiplantae[Organism]")):
    txt = call({"CMD": "Put", "PROGRAM": "blastn", "DATABASE": "core_nt", "QUERY": TAIL, "MEGABLAST": "off", "WORD_SIZE": "7",
                "EXPECT": "1000", "FILTER": "F", "NUCL_REWARD": "1", "NUCL_PENALTY": "-3", "GAPCOSTS": "5 2", "HITLIST_SIZE": "500", "ENTREZ_QUERY": q}, post=True)
    jobs[name] = re.search(r"RID = (\S+)", txt).group(1)
    time.sleep(12)
summary = {}
for name, rid in jobs.items():
    while "Status=READY" not in call({"CMD": "Get", "FORMAT_OBJECT": "SearchInfo", "RID": rid}): time.sleep(60)
    # note: FORMAT_TYPE=Tabular alone returned only the status block; the table comes with FORMAT_TYPE=Text and ALIGNMENT_VIEW=Tabular
    txt = call({"CMD": "Get", "RID": rid, "FORMAT_TYPE": "Text", "ALIGNMENT_VIEW": "Tabular", "DESCRIPTIONS": "500", "ALIGNMENTS": "500"})
    rows = []
    for ln in txt.splitlines():
        f = ln.split("\t")
        if len(f) == 12 and not ln.startswith("#"):
            rows.append({"subject": f[1], "pid": float(f[2]), "len": int(f[3]), "evalue": f[10]})
    best = max(rows, key=lambda r: (r["len"], r["pid"]))
    summary[name] = {"rid": rid, "alignments": len(rows), "longest_alignment_nt": best["len"], "identity_pct": best["pid"], "subject": best["subject"],
                     "n_ge_20nt": sum(r["len"] >= 20 for r in rows), "n_ge_25nt": sum(r["len"] >= 25 for r in rows),
                     "smallest_evalue": min(rows, key=lambda r: float(r["evalue"]))["evalue"], "length_histogram": dict(sorted(collections.Counter(r["len"] for r in rows).items()))}
    print(name, json.dumps(summary[name]))
hdr = call({"CMD": "Get", "RID": jobs["Triticum aestivum"], "FORMAT_TYPE": "Text", "DESCRIPTIONS": "0", "ALIGNMENTS": "0"})
summary["program"] = re.search(r"(BLASTN [\d.]+\+)", hdr).group(1)
stats["blast"] = summary
json.dump(stats, open("gear_tail_final_check.json", "w"), indent=1)
