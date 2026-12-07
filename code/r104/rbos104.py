import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r104"); sys.path.insert(0, "/home/claude/bc/r99"); import swap99 as M, rbo104 as RB
Cm, W, npdf, LP, TP, F0, CG, GX, GW = M.Cm, M.W, M.npdf, M.LP, M.TP, M.F0, M.CG, M.GX, M.GW
HG = (.05, .1, .2, .35, .5, .7, .9); KG = (.5, .75, 1., 1.5, 2., 3.)
def lik(p, at, sh, c):
    d, y = p["d"], p["y"]; w = Cm.wr_(p); zero = npdf(y, 0, p["z0"]); z0 = p["z0"]; T = TP[:, None, None]; Ph = 0.; Pm = 0.
    for x, g in zip(GX, GW):
        dk = d[None, :] + x*F0[:, None]*sh[None, :]; uk = at[None, :]*dk; hk = (np.abs(uk)[None]/sh < T).astype(float)
        Ph = Ph + g*hk; Pm = Pm + g*(1 - hk)*npdf(w(y[None, :] - uk), 0., np.sqrt((c*uk)**2 + z0**2))[None]
    body = Ph*zero + Pm
    return {lp: np.log(lp*zero + (1 - lp)*body + 1e-300) for lp in LP}
def fit(p):
    n = len(p["y"]); best = (-np.inf,); sig = np.asarray(p["sig"], float)
    for H in HG:
        for k in KG:
            at = RB.alpha(p, H, k); sh = k*sig
            for c in CG:
                for lp, L in lik(p, at, sh, c).items():
                    ll = L.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
                    if ll[j] > best[0]: best = (float(ll[j]), H, k, c, lp, j)
    ll, H, k, c, lp, j = best
    return dict(bic=-2*ll + 6*np.log(n), H=H, k=k, c=c, pi0=float(lp), th=float(TP[j[0]]), floor=float(F0[j[1]]))
def simY(p, kn, rng):
    at = RB.alpha(p, kn["H"], kn["k"]); sh = kn["k"]*np.asarray(p["sig"], float); d = p["d"]; n = len(d); w = Cm.wr_(p)
    dt = d + rng.normal(0, 1, n)*kn["floor"]*sh; u = at*dt; ut = u + rng.normal(0, 1, n)*np.sqrt((kn["c"]*u)**2 + p["z0"]**2)
    y = np.where(np.abs(u)/sh < kn["th"], 0., ut); return np.asarray(w(np.where(rng.random(n) < kn["pi0"], 0., y)), float)
def sim(p, kn, rng, reps=20):
    return np.nanmean([W.profile4(p["d"], simY(p, kn, rng), p["sig"], p["ctx"]) for _ in range(reps)], 0)
