import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r99"); import swap99 as M
Cm, W, npdf, LP, TP, F0, CG, GX, GW, A = M.Cm, M.W, M.npdf, M.LP, M.TP, M.F0, M.CG, M.GX, M.GW, M.A
V = {"MD0": ("c0", None), "MD1_05": ("c1", .5), "MD1_1": ("c1", 1.), "MD1_2": ("c1", 2.), "MDL_50": ("l", .5), "MDL_70": ("l", .7), "MDL_85": ("l", .85)}
def rate(a, D, v):
    f, k = V[v]; n = len(D); at = np.empty(n); E = 1e6; b = 0.
    for t in range(n):
        if f == "c0": at[t] = max(a, 1/(E + 1))
        elif f == "c1": at[t] = a + (1 - a)*k/(E + 1)
        else: at[t] = a + (1 - a)*b
        E = D[t] + (1 - D[t])*(E + 1); b = D[t] + (1 - D[t])*(k if f == "l" else 0)*b
    return np.minimum(at, .999)
def lik(p, a, sh, qt, r, c, at):
    d, y = p["d"], p["y"]; w = Cm.wr_(p); zero = npdf(y, 0, p["z0"]); D = qt*r; z0 = p["z0"]; T = TP[:, None, None]; Ph = 0.; Pm = 0.
    fu = npdf(w(y - d)[None, :], 0., F0[:, None]*sh[None, :])
    for x, g in zip(GX, GW):
        dk = d[None, :] + x*F0[:, None]*sh[None, :]; uk = at[None, :]*dk; hk = (np.abs(uk)[None]/sh < T).astype(float)
        Ph = Ph + g*hk; Pm = Pm + g*(1 - hk)*npdf(w(y[None, :] - uk), 0., np.sqrt((c*uk)**2 + z0**2))[None]
    body = D*fu[None] + (1 - D)*(Ph*zero + Pm)
    return {lp: np.log(lp*zero + (1 - lp)*body + 1e-300) for lp in LP}
def fit(p, v):
    best = (-np.inf,); n = len(p["y"])
    for a in A:
        sh, qt, r = M.learn(p, a); at = rate(a, qt*r, v)
        for c in CG:
            for lp, L in lik(p, a, sh, qt, r, c, at).items():
                ll = L.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
                if ll[j] > best[0]: best = (float(ll[j]), float(a), c, lp, j)
    ll, a, c, lp, j = best
    return dict(bic=-2*ll + 5*np.log(n), a=a, c=c, th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp))
def sim(p, k, v, rng, reps=20):
    a = k["a"]; sh, qt, r = M.learn(p, a); d = p["d"]; n = len(d); w = Cm.wr_(p); D = qt*r; at = rate(a, D, v); out = []
    for _ in range(reps):
        dt = d + rng.normal(0, 1, n)*k["floor"]*sh; u = at*dt; ut = u + rng.normal(0, 1, n)*np.sqrt((k["c"]*u)**2 + p["z0"]**2)
        ym = np.where(np.abs(u)/sh < k["th"], 0., ut); y = np.where(rng.random(n) < D, d + rng.normal(0, 1, n)*k["floor"]*sh, ym)
        y = np.where(rng.random(n) < k["pi0"], 0., y); y = w(y); out.append(W.profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(out, 0)
