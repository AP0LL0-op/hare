import sys, json, numpy as np
from multiprocessing import Pool
from math import lgamma
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D, swap84 as M
PS, N, W = M.PS, M.N, M.W
def learn_V(p, a, v):
    d, U, n = p["d"], p["U"], len(p["d"]); sh = np.empty(n); hh = np.empty(n); qt = np.empty(n); r_ = np.empty(n)
    wr = W.F5.wrap if p["circ"] else (lambda z: z); Nz = N.Noise(); rs = 0.; prev = None; cq = [0., 0.]
    for t in range(n):
        H = (rs + 1)/(t + 2); hh[t] = H
        if prev is not None: W.fade_add(cq, prev[0], prev[1])
        qt[t] = W.frac(cq)
        if Nz.ready():
            s2, nu = Nz.pred(a); S = Nz.A/Nz.B
            gt = N.tpdf(d[t], s2, nu); gg = np.exp(-.5*d[t]**2/S)/np.sqrt(2*np.pi*S)
            rt = H*U/(H*U + (1 - H)*gt); rg = H*U/(H*U + (1 - H)*gg); sh[t] = Nz.sh(a)
        else: rt = rg = 0.; sh[t] = np.nan
        rdet, rw = (rg, rt) if v == "DW" else (rt, rg)
        r_[t] = rdet
        prev = (rdet, (float(abs(wr(p["rel"][t] - a*d[t]))) - p["n_new"][t])/sh[t]) if (p["hasnext"][t] and np.isfinite(sh[t])) else None
        Nz.update(d[t], 1 - rw); rs += rdet
    f = np.where(np.isfinite(sh))[0]
    if len(f): sh[:f[0]] = sh[f[0]]
    return sh, hh, qt, r_
def fit(p, v):
    best = -np.inf
    for a in M.A:
        sh, hh, qt, r = learn_V(p, a, v)
        for lp, Mm in PS.lik(p, a, sh, qt, r, hard=True).items(): best = max(best, float(Mm.sum(-1).max()))
    return -2*best + 4*np.log(len(p["y"]))
P = D.load_all()
def J(x): w, i = x; p = P[w][i]; return dict(w=w, id=p["id"], DW=fit(p, "DW"), WD=fit(p, "WD"))
if __name__ == "__main__":
    with Pool(2) as pool: R = pool.map(J, [(w, i) for w in D.SETS for i in range(len(P[w]))], chunksize=8)
    json.dump(R, open("raw87.json", "w"))
    F = {(r["w"], r["id"]): r["N"]["bic"] for r in json.load(open("/home/claude/bc/r84/fits84b.json"))}
    X = {(r["w"], r["id"]): r["NT"] for r in json.load(open("/home/claude/bc/r84/expl84.json"))}
    G = sum(X[k] - F[k] for k in F); out = dict(gain_NT=G)
    for v in ("DW", "WD"):
        d = sum(r[v] - F[(r["w"], r["id"])] for r in R); out[v] = dict(dBIC_vs_M1Sh=d, recovered=1 - d/G,
            by_set={w: round(sum(r[v] - F[(r["w"], r["id"])] for r in R if r["w"] == w)) for w in D.SETS})
    dw, wd = out["DW"]["recovered"], out["WD"]["recovered"]
    out["reading"] = ("scale feeding" if dw >= .75 and wd < .5 else "detection" if wd >= .75 and dw < .5 else
                      "both" if dw >= .5 and wd >= .5 else "interaction" if dw < .5 and wd < .5 else "mixed")
    json.dump(out, open("d87.json", "w"), indent=1); print(json.dumps(out, indent=1))
