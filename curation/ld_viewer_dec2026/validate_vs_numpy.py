"""Independent check of core.js: recompute the two-locus statistics of fixture.json with numpy/scipy
and compare with js_pairs.json (written by test_core.js). Run:  python3 -I validate_vs_numpy.py"""
import json, os, numpy as np, scipy, scipy.stats as ss, sys
here = os.path.dirname(os.path.abspath(__file__))
G = np.array(json.load(open(os.path.join(here, "fixture.json"))), dtype=int)   # markers x lines, -1 missing
js = json.load(open(os.path.join(here, "js_pairs.json")))                      # i,j,N,Dprime,r2,LOD,p,lo,hi
def pair(a, b):
    ok = (a >= 0) & (b >= 0); a, b = a[ok], b[ok]; N = len(a)
    n = np.array([((a == x) & (b == y)).sum() for x in (0, 1) for y in (0, 1)], float)   # 00 01 10 11
    pA = (n[0] + n[1]) / N; pB = (n[0] + n[2]) / N; qA, qB = 1 - pA, 1 - pB
    D = n[0] / N - pA * pB; r2 = min(1.0, D * D / (pA * qA * pB * qB))
    sg = 1 if D >= 0 else -1
    dmax = min(pA * qB, qA * pB) if sg > 0 else min(pA * pB, qA * qB)
    dp = min(1.0, abs(D) / dmax)
    e = np.array([pA * pB, pA * qB, qA * pB, qA * qB])
    lod = max(0.0, sum(n[t] * np.log10(n[t] / N / e[t]) for t in range(4) if n[t] > 0))
    p = ss.chi2.sf(N * r2, 1)
    L = np.full(101, -np.inf)
    for k in range(101):
        d = sg * dmax * k / 100; pp = np.array([e[0] + d, e[1] - d, e[2] - d, e[3] + d])
        if np.all(pp[n > 0] > 1e-12): L[k] = (n[n > 0] * np.log(pp[n > 0])).sum()
    w = np.exp(L - L.max()); c = np.cumsum(w) / w.sum()
    lo = np.argmax(c >= 0.05) / 100; hi = np.argmax(c >= 0.95) / 100
    return N, dp, r2, lod, p, lo, hi
worst = np.zeros(7)
for i, j, N, dp, r2, lod, p, lo, hi in js:
    m = pair(G[i], G[j]); assert m[0] == N
    got = np.array([dp, r2, lod, np.log10(p), lo, hi]); ref = np.array([m[1], m[2], m[3], np.log10(m[4]), m[5], m[6]])
    worst[1:] = np.maximum(worst[1:], np.abs(got - ref))
print(f"pairs compared: {len(js)}")
print("max abs difference  D'=%.1e r2=%.1e LOD=%.1e log10(p)=%.1e CI_low=%.1e CI_high=%.1e" % tuple(worst[1:]))
print("python", sys.version.split()[0], "numpy", np.__version__, "scipy", scipy.__version__)
