"""D90 T4: Gaussian vs Gamma (count-based) update gain, predictive check on update-ratio distribution (mid surprises, CP)."""
import sys, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D, swap84 as M
PS, N, W = M.PS, M.N, M.W
P = D.load_all(); SETS = D.SETS; F = {(r["w"], r["id"]): r["N"] for r in json.load(open("/home/claude/bc/r84/fits84b.json"))}
C = .45; K = 1/C**2
EDG = [-.5, 0, .25, .5, .75, 1., 1.25, 1.5]
def hist(d, y, sig, ctx):
    z = np.abs(d)/sig; k = (ctx == "CP") & (z >= 1.5) & (z < 4) & (d != 0)
    if k.sum() < 5: return None
    yy, dd = y[k], d[k]; zero = np.abs(yy) < .5; r = yy/dd; out = [zero.mean(), (~zero & (r < -.5)).mean()]
    for lo, hi in zip(EDG[:-1], EDG[1:]): out.append((~zero & (r >= lo) & (r < hi)).mean())
    out.append((~zero & (r >= 1.5)).mean()); return out
def simY(p, k, kind, rng):
    a = k["a"]; sh, hh, qt, r = N.learn(p, a); d = p["d"]; n = len(d); w = PS.Cm.wr_(p); D_ = qt*r
    u = a*(d + rng.normal(0, 1, n)*k["floor"]*sh)
    g = (1 + C*rng.normal(0, 1, n)) if kind == "G" else rng.gamma(K, 1/K, n)
    ut = u*g + rng.normal(0, 1, n)*p["z0"]
    ym = np.where(np.abs(u)/sh < k["th"], 0., ut); y = np.where(rng.random(n) < D_, d + rng.normal(0, 1, n)*k["floor"]*sh, ym)
    return np.asarray(w(np.where(rng.random(n) < k["pi0"], 0., y)), float)
def J(x):
    w, i = x; p = P[w][i]; k = F[(w, p["id"])]; h = hist(p["d"], p["y"], p["sig"], p["ctx"])
    if h is None: return None
    out = dict(w=w, id=p["id"], h=h)
    for kind in ("G", "Gam"):
        rng = np.random.default_rng(9400 + 1000*SETS.index(w) + i); hs = [hist(p["d"], simY(p, k, kind, rng), p["sig"], p["ctx"]) for _ in range(20)]
        out[kind] = np.mean(hs, 0).tolist()
    return out
if __name__ == "__main__":
    with Pool(2) as pool: R = [r for r in pool.map(J, [(w, i) for w in SETS for i in range(len(P[w]))], chunksize=8) if r]
    by = {w: [r for r in R if r["w"] == w] for w in SETS}
    def err(rs, kind): return float(np.mean(np.abs(np.mean([r[kind] for r in rs], 0) - np.mean([r["h"] for r in rs], 0)))*100)
    base = {w: dict(G=err(by[w], "G"), Gam=err(by[w], "Gam")) for w in SETS}
    rng = np.random.default_rng(94); bs = []
    for _ in range(1000):
        B = {w: [by[w][j] for j in rng.integers(0, len(by[w]), len(by[w]))] for w in SETS}; bs.append(np.mean([err(B[w], "Gam") - err(B[w], "G") for w in SETS]))
    out = dict(by_set=base, mean_G=float(np.mean([base[w]["G"] for w in SETS])), mean_Gam=float(np.mean([base[w]["Gam"] for w in SETS])),
               ci_diff=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
               profile={w: dict(people=np.round(np.mean([r["h"] for r in by[w]], 0)*100, 1).tolist(), G=np.round(np.mean([r["G"] for r in by[w]], 0)*100, 1).tolist(),
                                Gam=np.round(np.mean([r["Gam"] for r in by[w]], 0)*100, 1).tolist()) for w in SETS})
    ci = out["ci_diff"]; out["reading"] = "count-based gain closer" if ci[1] < 0 else ("Gaussian gain closer" if ci[0] > 0 else "inconclusive")
    json.dump(out, open("t4.json", "w"), indent=1); print(json.dumps({k: v for k, v in out.items() if k != "profile"}, indent=1))
