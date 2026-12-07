import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r106"); import swap106 as M6
M = M6.M; Cm, W, TP, F0, CG, A = M.Cm, M.W, M.TP, M.F0, M.CG, M.A; lik = M6.lik
PG = (0., .25, .5, 1., 2.); TG = (.5, 1., 2., 4.)
def rate(a, D, g):   # g: scalar or per-trial array
    n = len(D); g = np.broadcast_to(np.asarray(g, float), (n,)); at = np.empty(n); E = 1e6
    for t in range(n):
        at[t] = a + (1 - a)*g[t]/(E + 1); E = D[t] + (1 - D[t])*(E + 1)
    return np.minimum(at, .999)
def gtask(p, g): return g*np.maximum(0., 1 - np.asarray(p["H"], float)/.1)
def fit_g(p, gfun, k):
    best = (-np.inf,); n = len(p["y"])
    for a in A:
        sh, qt, r = M.learn(p, a); at = rate(a, qt*r, gfun(p))
        for c in CG:
            for lp, L in lik(p, a, sh, qt, r, c, at).items():
                ll = L.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
                if ll[j] > best[0]: best = (float(ll[j]), float(a), c, lp, j)
    ll, a, c, lp, j = best
    return dict(ll=ll, bic=-2*ll + k*np.log(n), a=a, c=c, th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp))
def fit_all(p):
    n = len(p["y"]); out = {}
    PBs = {g: fit_g(p, lambda q, g=g: g, 5) for g in PG}; gb = max(PBs, key=lambda g: PBs[g]["ll"])
    out["PB"] = dict(PBs[gb], g=gb, bic=-2*PBs[gb]["ll"] + 6*np.log(n))
    for g in TG: out[f"TB_{g}"] = dict(fit_g(p, lambda q, g=g: gtask(q, g), 5), g=g)
    return out
def sim(p, k, gfun, rng, reps=20):
    a = k["a"]; sh, qt, r = M.learn(p, a); d = p["d"]; n = len(d); w = Cm.wr_(p); D = qt*r; at = rate(a, D, gfun(p)); out = []
    for _ in range(reps):
        dt = d + rng.normal(0, 1, n)*k["floor"]*sh; u = at*dt; ut = u + rng.normal(0, 1, n)*np.sqrt((k["c"]*u)**2 + p["z0"]**2)
        ym = np.where(np.abs(u)/sh < k["th"], 0., ut); y = np.where(rng.random(n) < D, d + rng.normal(0, 1, n)*k["floor"]*sh, ym)
        y = np.where(rng.random(n) < k["pi0"], 0., y); y = w(y); out.append(W.profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(out, 0)
