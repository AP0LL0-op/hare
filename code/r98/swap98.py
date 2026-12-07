import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r80"); import pass80 as PS; N = PS.N; W = PS.W; Cm = PS.Cm
from noiseN import A, TP, F0, LP, npdf
gx, gw = np.polynomial.hermite.hermgauss(64); GX, GW = gx*np.sqrt(2), gw/np.sqrt(np.pi)
V = {"Q1_60": ("Q1", .6), "Q1_70": ("Q1", .7), "Q1_80": ("Q1", .8), "Q2_22": ("Q2", .22), "Q2_25": ("Q2", .25), "Q2_28": ("Q2", .28)}
def sig(a, v, c=None):
    if v == "FC": return c*a
    if v == "U": return .45*a
    f, k = V[v]; return k*a*np.sqrt(1 - a) if f == "Q1" else min(.45*a, k)
def lik(p, a, sh, qt, r, v):
    d, y = p["d"], p["y"]; w = Cm.wr_(p); zero = npdf(y, 0, p["z0"]); D = qt*r; z0 = p["z0"]; s_ = sig(a, v); T = TP[:, None, None]; Ph = 0.; Pm = 0.
    fu = npdf(w(y - d)[None, :], 0., F0[:, None]*sh[None, :])
    for x, g in zip(GX, GW):
        dk = d[None, :] + x*F0[:, None]*sh[None, :]; uk = a*dk; hk = (np.abs(uk)[None]/sh < T).astype(float)
        Ph = Ph + g*hk; Pm = Pm + g*(1 - hk)*npdf(w(y[None, :] - uk), 0., np.sqrt((s_*dk)**2 + z0**2))[None]
    body = D*fu[None] + (1 - D)*(Ph*zero + Pm)
    return {lp: np.log(lp*zero + (1 - lp)*body + 1e-300) for lp in LP}
def fit(p, v):
    best = (-np.inf,)
    for a in A:
        sh, hh, qt, r = N.learn(p, a)
        for lp, M in lik(p, a, sh, qt, r, v).items():
            ll = M.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
            if ll[j] > best[0]: best = (float(ll[j]), float(a), lp, j)
    ll, a, lp, j = best; n = len(p["y"])
    return dict(bic=-2*ll + 4*np.log(n), a=a, th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp), n=n)
def sim(p, k, v, rng, reps=20, c=None):   # same random-number order as swap93.sim (D96 common seeds)
    a = k["a"]; sh, hh, qt, r = N.learn(p, a); d = p["d"]; n = len(d); w = Cm.wr_(p); D = qt*r; out = []; s_ = sig(a, v, c)
    for _ in range(reps):
        dt = d + rng.normal(0, 1, n)*k["floor"]*sh; u = a*dt; ut = u + rng.normal(0, 1, n)*np.sqrt((s_*dt)**2 + p["z0"]**2)
        ym = np.where(np.abs(u)/sh < k["th"], 0., ut); y = np.where(rng.random(n) < D, d + rng.normal(0, 1, n)*k["floor"]*sh, ym)
        y = np.where(rng.random(n) < k["pi0"], 0., y); y = w(y); out.append(W.profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(out, 0)
profile4 = W.profile4
