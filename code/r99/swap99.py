import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r95"); import swap95 as M95
PS, N, W, Cm = M95.PS, M95.N, M95.W, M95.Cm; A, TP, F0, LP, npdf = M95.A, M95.TP, M95.F0, M95.LP, M95.npdf; GX, GW = M95.GX, M95.GW
CG = (.15, .25, .35, .45, .6, .8, 1.0); learn = M95.learn
def lik(p, a, sh, qt, r, c):
    d, y = p["d"], p["y"]; w = Cm.wr_(p); zero = npdf(y, 0, p["z0"]); D = qt*r; z0 = p["z0"]; s_ = c*a; T = TP[:, None, None]; Ph = 0.; Pm = 0.
    fu = npdf(w(y - d)[None, :], 0., F0[:, None]*sh[None, :])
    for x, g in zip(GX, GW):
        dk = d[None, :] + x*F0[:, None]*sh[None, :]; uk = a*dk; hk = (np.abs(uk)[None]/sh < T).astype(float)
        Ph = Ph + g*hk; Pm = Pm + g*(1 - hk)*npdf(w(y[None, :] - uk), 0., np.sqrt((s_*dk)**2 + z0**2))[None]
    body = D*fu[None] + (1 - D)*(Ph*zero + Pm)
    return {lp: np.log(lp*zero + (1 - lp)*body + 1e-300) for lp in LP}
def fit(p):
    best = (-np.inf,)
    for a in A:
        sh, qt, r = learn(p, a)
        for c in CG:
            for lp, M in lik(p, a, sh, qt, r, c).items():
                ll = M.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
                if ll[j] > best[0]: best = (float(ll[j]), float(a), c, lp, j)
    ll, a, c, lp, j = best; n = len(p["y"])
    return dict(bic=-2*ll + 5*np.log(n), a=a, c=c, th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp), n=n)
def sim(p, k, rng, reps=20):   # same random-number order as D96 sims (common seeds)
    a = k["a"]; sh, qt, r = learn(p, a); d = p["d"]; n = len(d); w = Cm.wr_(p); D = qt*r; out = []; s_ = k["c"]*a
    for _ in range(reps):
        dt = d + rng.normal(0, 1, n)*k["floor"]*sh; u = a*dt; ut = u + rng.normal(0, 1, n)*np.sqrt((s_*dt)**2 + p["z0"]**2)
        ym = np.where(np.abs(u)/sh < k["th"], 0., ut); y = np.where(rng.random(n) < D, d + rng.normal(0, 1, n)*k["floor"]*sh, ym)
        y = np.where(rng.random(n) < k["pi0"], 0., y); y = w(y); out.append(W.profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(out, 0)
