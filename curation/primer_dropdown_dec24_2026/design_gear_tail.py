# Design of the default 40-nt non-plant GEAR tail (WheatBase, 24 Dec 2026).
# This is the source of the cell that was run (Python 3.13.18, primer3-py 2.4.0, cloud copy of Claude Science, about 5 min).
# Step 1: 6,000 random 40-mers that pass simple filters (GC 45-55 %, no run of 4 identical bases, no dinucleotide repeated 3 times,
#         longest self-complementary stretch <= 7 nt), ranked by the worse of hairpin and homodimer free energy at 55 C.
# Step 2: the best 60 are re-scored on a panel of 400 random primers (18-26 nt, GC 40-60 %), each with a random common reverse primer,
#         counting problems when the tail is added to the 5' end of the primer (hairpin, self dimer, 3' end on itself, 3' end on the
#         reverse primer, dimer with the reverse primer). Rank 1 here was CTTGTACCATATAGTGGGCACATGCACGACGATTGGATAG (15 problems; 18 untailed).
# The tail that was finally chosen came from check_tail_dual_and_blast.py (Dual-GEAR check, then BLAST).
import random, re, json, os, platform
import primer3
print("python", platform.python_version(), "| primer3-py", primer3.__version__)

SEED = 20261224
rng = random.Random(SEED)
COMP = str.maketrans("ACGT", "TGCA")
rc = lambda s: s.translate(COMP)[::-1]
gc = lambda s: 100.0 * sum(c in "GC" for c in s) / len(s)

# conditions for every thermodynamic call (my assumption: standard 1x Taq buffer, 250 nM primer, 55 C final annealing)
COND = dict(mv_conc=50.0, dv_conc=1.5, dntp_conc=0.2, dna_conc=250.0, temp_c=55.0)

def simple_ok(s):
    if re.search(r"(A{4,}|C{4,}|G{4,}|T{4,})", s): return False     # no run of 4 or more identical bases
    if re.search(r"([ACGT]{2})\1{2,}", s): return False             # no dinucleotide repeated 3 times
    return 45.0 <= gc(s) <= 55.0

def longest_shared(a, b):
    best = 0
    for i in range(len(a)):
        for j in range(i + best + 1, len(a) + 1):
            if a[i:j] in b: best = j - i
            else: break
    return best
longest_self_comp = lambda s: longest_shared(s, rc(s))

# 1. random 40-mers that pass the simple filters
pool = []
while len(pool) < 6000:
    s = "".join(rng.choice("ACGT") for _ in range(40))
    if simple_ok(s) and longest_self_comp(s) <= 7: pool.append(s)

rows = []
for s in pool:
    h = primer3.calc_hairpin(s, **COND); d = primer3.calc_homodimer(s, **COND)
    rows.append((max(h.dg, d.dg), s, h.dg, d.dg))
rows.sort(key=lambda r: -r[0])
print("pool", len(pool), "| tails with no hairpin or homodimer structure at 55 C:", sum(1 for r in rows if r[0] == 0))
top = rows[:60]

# 2. panel of 400 random primers (18-26 nt, GC 40-60 %, any 3' base), each with a random common reverse primer
def rand_primer():
    while True:
        p = "".join(rng.choice("ACGT") for _ in range(rng.randint(18, 26)))
        if 40 <= gc(p) <= 60 and not re.search(r"(A{4,}|C{4,}|G{4,}|T{4,})", p): return p
panel = [rand_primer() for _ in range(400)]
rev = [rand_primer() for _ in range(400)]

def problems(full, other):
    # Primer3 allows at most 60 nt in a window, so a tailed primer is judged on its last 60 nt (all of the 3' end, 34+ nt of the tail)
    core = full[-60:]; n = 0
    if primer3.calc_hairpin(core, **COND).dg < -2000: n += 1                 # hairpin
    if primer3.calc_homodimer(core, **COND).dg < -6000: n += 1               # self dimer
    if primer3.calc_end_stability(full, core, **COND).dg < -6000: n += 1     # 3' end on a copy of itself
    if primer3.calc_end_stability(full, other, **COND).dg < -6000: n += 1    # 3' end on the reverse primer
    if primer3.calc_heterodimer(core, other, **COND).dg < -6000: n += 1      # dimer with the reverse primer
    return n

base = sum(problems(p, r) for p, r in zip(panel, rev))
print("baseline: untailed primers, problems summed over 400 primers =", base)
res = []
for worst, s, hdg, ddg in top:
    res.append((sum(problems(s + p, r) for p, r in zip(panel, rev)), -worst, s))
res.sort()
print("best 8 tails (problems summed over 400 tailed primers; baseline %d):" % base)
for n, w, s in res[:8]: print(n, s, "GC%.1f" % gc(s))
best = res[0][2]

# 3. report for the best tail of this step
KASP = ["GAAGGTGACCAAGTTCATGCT", "GAAGGTCGGAGTCAACGGATT"]
h = primer3.calc_hairpin(best, **COND); d = primer3.calc_homodimer(best, **COND)
out = {
 "tail": best, "length": len(best), "gc_percent": round(gc(best), 1),
 "composition": {b: best.count(b) for b in "ACGT"},
 "tm_c_primer3": round(primer3.calc_tm(best, mv_conc=50.0, dv_conc=1.5, dntp_conc=0.2, dna_conc=250.0), 1),
 "longest_run": max(len(m.group(0)) for m in re.finditer(r"(.)\1*", best)),
 "longest_self_complementary_stretch_nt": longest_self_comp(best),
 "hairpin_dg_cal_per_mol_55C": h.dg, "hairpin_structure_found": bool(h.structure_found),
 "homodimer_dg_cal_per_mol_55C": d.dg, "homodimer_structure_found": bool(d.structure_found),
 "longest_shared_stretch_with_KASP_tails_nt": max(longest_shared(best, k) for k in KASP + [rc(k) for k in KASP]),
 "panel_problems_tailed": res[0][0], "panel_problems_untailed_baseline": base, "panel_size": len(panel),
 "seed": SEED, "conditions": COND, "primer3_py": primer3.__version__,
}
print(json.dumps(out, indent=1))
json.dump(out, open("gear_tail_design.json", "w"), indent=1)
