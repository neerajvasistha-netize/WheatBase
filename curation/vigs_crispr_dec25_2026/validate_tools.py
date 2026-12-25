"""Check the page's VIGS/HIGS and CRISPR code against an independent Python implementation
(brute-force k-mer comparison and regular-expression PAM scan), on random sequences.
Usage: python3 -I validate_tools.py http://127.0.0.1:8777/index.html
Tools: Python 3.13, Playwright for Python 1.63.0, Chromium 158."""
import json, random, re, sys
from playwright.sync_api import sync_playwright

URL = sys.argv[1]
COMP = str.maketrans("ACGTN", "TGCAN")
rc = lambda s: s.translate(COMP)[::-1]
IU = {"A": "A", "C": "C", "G": "G", "T": "T", "R": "AG", "Y": "CT", "S": "CG", "W": "AT", "K": "GT", "M": "AC",
      "B": "CGT", "D": "AGT", "H": "ACT", "V": "ACG", "N": "ACGT"}
rng = random.Random(20261225)

def rnd(n, gc=0.5):
    return "".join(rng.choices("ACGT", weights=[(1 - gc) / 2, gc / 2, gc / 2, (1 - gc) / 2], k=n))

def mutate(s, k):
    s = list(s)
    for i in rng.sample(range(len(s)), k):
        s[i] = rng.choice([c for c in "ACGT" if c != s[i]])
    return "".join(s)

# ---------------- VIGS / HIGS reference ----------------
def ham_le(a, b, mm):
    bad = 0
    for x, y in zip(a, b):
        if x != y:
            bad += 1
            if bad > mm:
                return False
    return True

def hits_ref(t, c, mm, K=21):
    pool = [c[i:i + K] for i in range(len(c) - K + 1)] + [rc(c)[i:i + K] for i in range(len(c) - K + 1)]
    out = []
    for i in range(len(t) - K + 1):
        w = t[i:i + K]
        out.append(0 if "N" in w else int(any(ham_le(w, p, mm) for p in pool)))
    return out

def ui(w):
    return bool(re.fullmatch("[ACGT]{19}", w)) and w[0] in "GC" and w[18] in "AT" and sum(ch in "AT" for ch in w[12:19]) >= 5 and not re.search("[GC]{10,}", w)

def design_ref(t, cmps, L, mm, goal, enz, K=21):
    T = len(t); nkw = L - K + 1
    H = [hits_ref(t, c, mm) for c in cmps]
    anyh = [int(any(h[i] for h in H)) for i in range(T - K + 1)]
    sites = []
    for name, site in enz:
        for sq in {site, rc(site)}:
            for m in re.finditer("(?=(" + sq.replace("N", "[ACGT]") + "))", t):
                sites.append((m.start(), m.start() + len(sq)))
    prof = {}
    for s in range(T - L + 1):
        w = t[s:s + L]
        if "N" in w:
            continue
        gc = 100 * sum(ch in "GC" for ch in w) / L
        pen = 0
        if gc < 35 or gc > 65: pen += 15
        elif gc < 40 or gc > 60: pen += 7
        if re.search(r"(.)\1{7}", w): pen += 10
        if any(a >= s and b <= s + L for a, b in sites): pen += 30
        if goal == "cons":
            covs = [100 * sum(h[s:s + nkw]) / nkw for h in H]
            sc = (min(covs) if covs else 100) - pen
        else:
            sc = 100 * (1 - sum(anyh[s:s + nkw]) / nkw) - pen
        fc = 100 * sum(ui(w[i:i + 19]) or ui(rc(w[i:i + 19])) for i in range(L - 18)) / (L - 18)
        prof[s] = (max(0, sc), gc, fc)
    return prof

# ---------------- CRISPR reference ----------------
NUC = {"spcas9": ("NGG", 3, 20, 17), "spng": ("NG", 3, 20, 17), "sacas9": ("NNGRRT", 3, 21, 18), "cas12a": ("TTTV", 5, 23, 18)}

def pam_ok(s, pam):
    return len(s) == len(pam) and all(ch in IU[p] for ch, p in zip(s, pam))

def scan_ref(seq, key):
    pam, side, L, cut = NUC[key]; P = len(pam); T = len(seq); out = set()
    for p in range(0, T - L - P + 1):
        # plus strand
        if side == 3: sp, pm = seq[p:p + L], seq[p + L:p + L + P]; a = p
        else: pm, sp = seq[p:p + P], seq[p + P:p + P + L]; a = p + P
        if pam_ok(pm, pam) and "N" not in sp:
            out.add(("+", a + 1, a + L, sp, pm, a + cut))
    s = rc(seq)
    for p in range(0, T - L - P + 1):
        if side == 3: sp, pm = s[p:p + L], s[p + L:p + L + P]; a = p
        else: pm, sp = s[p:p + P], s[p + P:p + P + L]; a = p + P
        if pam_ok(pm, pam) and "N" not in sp:
            out.add(("-", T - (a + L) + 1, T - a, sp, pm, T - (a + cut)))
    return out

def ot_ref(guides, refs, key, maxmm=3):
    L = NUC[key][2]
    sites = [sorted(scan_ref(r, key)) for r in refs]
    res = {}
    for g in guides:
        tgt = [0] * (maxmm + 1); cmp = []
        for r, ss in enumerate(sites):
            best = 99
            for x in ss:
                if r == 0 and x[:2] == g[:2] and x[0] == g[0]: continue
                mm = sum(1 for a, b in zip(x[3], g[3]) if a != b)
                if mm <= maxmm:
                    if r == 0: tgt[mm] += 1
                    best = min(best, mm)
            if r > 0: cmp.append(best)
        res[g[:3]] = (tgt, cmp)
    return res

def main():
    fails = []
    def check(name, ok, info=""):
        print(("PASS " if ok else "FAIL ") + name + (" " + info if info else ""))
        if not ok: fails.append(name)
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page()
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        pg.goto(URL); pg.wait_for_function("typeof VC==='object' && typeof ENZ!=='undefined'", timeout=120000)
        print("browser:", b.version)
        # ---- k-mer hits ----
        t = rnd(520, 0.5)
        c1 = mutate(t[40:300], 0) + rnd(30) + rc(mutate(t[330:480], 3)) + rnd(60)
        c2 = rnd(120) + mutate(t[100:200], 1) + "NNN" + mutate(t[250:330], 2)
        for mm in (0, 1, 2):
            for nm, c in (("c1", c1), ("c2", c2)):
                js = pg.evaluate("([t,c,mm])=>Array.from(VC.hits(t,c,21,mm))", [t, c, mm])
                ref = hits_ref(t, c, mm)
                check(f"hits mm={mm} {nm}", js == ref, f"({sum(ref)} of {len(ref)} k-mers shared)")
        # ---- design: profile, ranking ----
        tg = rnd(500, 0.45) + "A" * 10 + rnd(200, 0.7) + "GCGGCCGC" + rnd(120, 0.35) + "NN" + rnd(100) + "GGTCTC" + rnd(250)
        comps = [c1[:260], c2]
        tg2 = t[:300] + rnd(60) + t[300:]
        enz = [["NotI", "GCGGCCGC"], ["BsaI", "GGTCTC"]]
        for L, mm, goal, T_, C_ in ((120, 2, "spec", tg2, [c1, c2]), (300, 1, "cons", tg2, [c1, c2]), (150, 0, "spec", tg, [])):
            R = pg.evaluate("""([t,cmps,L,mm,goal,enz])=>{const R=VC.design({t,cmps:cmps.map(s=>({seq:s})),L,mm,goal,enz:enz.map(e=>({name:e[0],site:e[1]})),n:10,sep:Math.max(30,Math.round(L/2))});
                return {prof:Array.from(R.prof),wins:R.wins.map(w=>[w.s,w.score,w.gc,w.fc]),top:R.top.map(w=>w.s),W:R.W}}""",
                [T_, C_, L, mm, goal, enz])
            ref = design_ref(T_, C_, L, mm, goal, enz)
            ok = len(R["wins"]) == len(ref)
            md = 0.0
            for s, sc, gc, fc in R["wins"]:
                r = ref.get(s)
                if r is None: ok = False; break
                md = max(md, abs(sc - r[0]), abs(gc - r[1]), abs(fc - r[2]))
            check(f"design L={L} mm={mm} {goal}: every window", ok and md < 1e-3, f"({len(ref)} windows, max difference {md:.2e})")
            order = sorted(ref.items(), key=lambda kv: (-kv[1][0], -kv[1][2], kv[0])) if goal == "spec" else None
            if goal == "spec":
                top = []
                for s, v in order:
                    if len(top) >= 10: break
                    if all(abs(x - s) >= max(30, round(L / 2)) for x in top): top.append(s)
                check(f"design L={L} mm={mm} {goal}: ranked candidates", top == R["top"], str(top[:5]))
        # ---- CRISPR ----
        ct = rnd(1800, 0.55) + "TTTTT" + rnd(300)
        homo = mutate(ct, 40)
        hb = mutate(ct, 60)
        for key in NUC:
            js = pg.evaluate("([s,k])=>VC.scan(s,VC.NUC[k]).map(g=>[g.strand==='+'?'+':'-',g.start,g.end,g.spacer,g.pam,g.cutB])", [ct, key])
            ref = scan_ref(ct, key)
            jset = {tuple(x) for x in js}
            check(f"CRISPR {key}: sites on both strands", jset == ref and len(js) == len(ref), f"({len(ref)} sites)")
            # geometry: spacer and PAM against the original coordinates
            pam, side, L, cut = NUC[key]; T = len(ct); good = True
            for strand, st, en, sp, pm, cb in jset:
                seg = ct[st - 1:en]
                if strand == "+":
                    good &= seg == sp
                    pmo = ct[en:en + len(pam)] if side == 3 else ct[st - 1 - len(pam):st - 1]
                    good &= pmo == pm
                    good &= cb == (st - 1 + cut)
                else:
                    good &= rc(seg) == sp
                    pmo = rc(ct[st - 1 - len(pam):st - 1]) if side == 3 else rc(ct[en:en + len(pam)])
                    good &= pmo == pm
                    good &= cb == (en - cut)
            check(f"CRISPR {key}: coordinates, PAM and cut position", good)
        sample = sorted(scan_ref(ct, "spcas9"))[::12]
        key = "spcas9"
        gl = [[g[0], g[1], g[2], g[3]] for g in sample]
        js = pg.evaluate("""([ct,homo,hb,gl])=>{const nuc=VC.NUC.spcas9;
            const G=VC.scan(ct,nuc).filter(g=>gl.some(x=>x[0]===(g.strand==='+'?'+':'-')&&x[1]===g.start));
            const O=VC.offtargets(G,[ct,homo,hb],nuc,3);return G.map((g,i)=>[g.strand==='+'?'+':'-',g.start,g.end,O[i].tgt,O[i].cmp])}""", [ct, homo, hb, gl])
        ref = ot_ref(sample, [ct, homo, hb], key)
        ok = all(ref[(a, s, e)] == (tg_, cm_) for a, s, e, tg_, cm_ in js) and len(js) == len(sample)
        check("CRISPR spcas9: other sites with up to 3 mismatches and best match in comparison sequences", ok, f"({len(sample)} guides)")
        b.close()
    check("no page errors", not errs, str(errs))
    print("ALL PASSED" if not fails else "FAILED: " + ", ".join(fails))
    sys.exit(1 if fails else 0)

main()
