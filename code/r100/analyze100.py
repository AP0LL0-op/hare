import json, numpy as np
from scipy.stats import spearmanr
R = json.load(open("results100.json")); assert len(R) == 963
T = ("a", "th", "floor", "pi0", "c", "q")
def M(src): return {k: np.array([r[src][k] for r in R]) for k in T}
O, N1, N2 = M("obs"), M("null1"), M("null2")
rho = lambda X, x, y, idx: spearmanr(X[x][idx], X[y][idx])[0]
pairs = {"P1 c~lapse": ("c", "pi0", +1), "P2a c~q": ("c", "q", -1), "P2b lapse~q": ("pi0", "q", -1), "P3 a~c": ("a", "c", +1), "P4a th~c": ("th", "c", 0), "P4b th~lapse": ("th", "pi0", 0)}
allidx = np.arange(963); rng = np.random.default_rng(100); out = {}
for name, (x, y, sgn) in pairs.items():
    o = rho(O, x, y, allidx); n = (rho(N1, x, y, allidx) + rho(N2, x, y, allidx))/2; bs = []
    for _ in range(1000):
        i = rng.integers(0, 963, 963); bs.append(rho(O, x, y, i) - (rho(N1, x, y, i) + rho(N2, x, y, i))/2)
    lo, hi = np.percentile(bs, [2.5, 97.5]); e = o - n
    if sgn == 0: v = "supported" if lo <= 0 <= hi and abs(e) < .10 else "not supported"
    else: v = "supported" if (lo > 0 if sgn > 0 else hi < 0) else "opposite" if (hi < 0 if sgn > 0 else lo > 0) else "no evidence"
    out[name] = dict(obs=float(o), null=float(n), effect=float(e), ci=[float(lo), float(hi)], verdict=v)
    print(f"{name:14s} obs {o:+.2f} null {n:+.2f} effect {e:+.2f} [{lo:+.2f},{hi:+.2f}] -> {v}")
# full matrices
out["obs_matrix"] = {f"{x}~{y}": float(rho(O, x, y, allidx)) for i, x in enumerate(T) for y in T[i+1:]}
out["null_matrix"] = {f"{x}~{y}": float((rho(N1, x, y, allidx) + rho(N2, x, y, allidx))/2) for i, x in enumerate(T) for y in T[i+1:]}
print("effects (obs-null) all pairs:", {k: round(out["obs_matrix"][k] - out["null_matrix"][k], 2) for k in out["obs_matrix"]})
# recovery: true shuffled vs refit
out["recovery"] = {k: float(np.mean([spearmanr([r[f"null{j}"]["true"][k] for r in R], [r[f"null{j}"][k] for r in R])[0] for j in (1, 2)])) for k in ("a", "th", "floor", "pi0", "c")}
print("recovery rho (true vs refit):", {k: round(v, 2) for k, v in out["recovery"].items()})
# P5 test-retest Loosen
A = {r["id"]: r["obs"] for r in R if r["w"] == "pt1"}; B = {r["id"]: r["obs"] for r in R if r["w"] == "t2"}; ids = sorted(set(A) & set(B)); tr = {}
for k in T:
    x = np.array([A[i][k] for i in ids]); y = np.array([B[i][k] for i in ids]); bs = []
    for _ in range(1000):
        j = rng.integers(0, len(ids), len(ids)); bs.append(spearmanr(x[j], y[j])[0])
    tr[k] = dict(rho=float(spearmanr(x, y)[0]), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])
out["P5_retest"] = tr; print("P5 test-retest (n=%d):" % len(ids), {k: (round(v["rho"], 2), [round(a, 2) for a in v["ci"]]) for k, v in tr.items()})
json.dump(out, open("summary100.json", "w"), indent=1)
