"""Research diagnostics: (i) is HARE's floor the calm bottleneck? (ii) how close does a Wilson-2013-style bank of K
fixed-rate delta nodes get to BOCPD, and how many nodes does it need? No fixes; dev worlds only."""
import sys, math, json, numpy as np; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sim1 import R, U
from dev_bench import bocpd_dev
from diag3 import bench2, NAMES
from agent10 import run_hare_u
H, B0 = bocpd_dev()["knobs"]
def bank(x, s=None, K=5, Lmax=200., h=H, noise="oracle", fresh_reset=True):
    l = np.unique(np.round(np.geomspace(1, Lmax, K), 3)); K = len(l); a = 1. / (l + 1)
    nu = np.append(1. / np.maximum(np.diff(l), 1.), 0.)          # no-change flow i -> i+1 (expected run length +1/step)
    mu = np.full(K, R / 2.); w = np.zeros(K); w[0] = 1.; P = np.empty(len(x)); gA, gB = B0, 1.
    for t in range(len(x)):
        P[t] = float(w @ mu); v = s[t] ** 2 if noise == "oracle" else gA / gB
        Lk = np.exp(-.5 * (x[t] - mu) ** 2 / (v * (1 + a))) / np.sqrt(2 * math.pi * v * (1 + a))
        stay = (1 - h) * w * Lk; cpm = h * U * w.sum()
        Z = stay.sum() + cpm; pc = cpm / Z
        nw = stay * (1 - nu); nw[1:] += (stay * nu)[:-1]; nw[0] += cpm; w = nw / Z
        if noise != "oracle":
            e = x[t] - P[t]; gA = .985 * gA + (1 - pc) * e * e; gB = .985 * gB + (1 - pc)
        if fresh_reset: mu[0] = mu[0] + (pc * (x[t] - mu[0]))     # change mass lands on node 0 at the new outcome
        mu = mu + a * (x[t] - mu)
    return P
L = {"HARE floor fixed .03 (no adapt)": lambda s: run_hare_u(s[0], .03, 1., unc="bg", meta=True, mc=1., eta_max=.1),
     "HARE floor fixed .01 (no adapt)": lambda s: run_hare_u(s[0], .01, 1., unc="bg", meta=True, mc=1., eta_max=.1)}
for K in (3, 5, 8, 12, 18): L[f"bank K{K} oracle-noise"] = lambda s, K=K: bank(s[0], s[3], K=K)
for K in (5, 12): L[f"bank K{K} learned-noise"] = lambda s, K=K: bank(s[0], K=K, noise="global")
out = {}
for nm, f in L.items():
    per, cal = bench2(f); out[nm] = dict(per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)))
    print(f"{nm:32s} mean {out[nm]['mean']:.3f} calm {out[nm]['calm']:.3f}", flush=True)
json.dump(out, open("diag5.json", "w"))
