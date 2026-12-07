import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r80"); import pass80 as PS; N = PS.N; W = PS.W; Cm = PS.Cm
from noiseN import A, TP, F0, LP, C, npdf
gx, gw = np.polynomial.hermite.hermgauss(64); GX, GW = gx*np.sqrt(2), gw/np.sqrt(np.pi)
VS = ("Madd", "Msat", "Gadd", "Gsat")
def sig(a, v): return .25 + 0*a if v.endswith("add") else .55*np.sqrt(np.clip(a*(1 - a), 0, None))
def lik(p, a, sh, qt, r, v):
    d, y = p["d"], p["y"]; w = Cm.wr_(p); zero = npdf(y, 0, p["z0"]); D = qt*r; z0 = p["z0"]; T = TP[:, None, None]; Ph = 0.; Pm = 0.
    at = a + (1 - a)*D if v[0] == "G" else a + 0*D; s_ = sig(at, v)[None, :]
    for x, g in zip(GX, GW):
        dk = d[None, :] + x*F0[:, None]*sh[None, :]; uk = at[None, :]*dk; hk = (np.abs(uk)[None]/sh < T).astype(float)
        Ph = Ph + g*hk; Pm = Pm + g*(1 - hk)*npdf(w(y[None, :] - uk), 0., np.sqrt((s_*dk)**2 + z0**2))[None]
    if v[0] == "G": body = Ph*zero + Pm
    else:
        fu = npdf(w(y - d)[None, :], 0., F0[:, None]*sh[None, :]); body = D*fu[None] + (1 - D)*(Ph*zero + Pm)
    return {lp: np.log(lp*zero + (1 - lp)*body + 1e-300) for lp in LP}
def fit(p, v):
    best = (-np.inf,)
    for a in A:
        sh, hh, qt, r = N.learn(p, a)
        for lp, M in lik(p, a, sh, qt, r, v).items():
            ll = M.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
            if ll[j] > best[0]: best = (float(ll[j]), float(a), lp, j, M[j])
    ll, a, lp, j, tr = best; n = len(p["y"]); sh, hh, qt, r = N.learn(p, a); D = qt*r
    bins = [float(tr[m].sum()) for m in (D < .1, (D >= .1) & (D < .5), D >= .5)]
    return dict(bic=-2*ll + 4*np.log(n), a=a, th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp), n=n, bins=bins)
def sim(p, k, v, rng, reps=20):
    a = k["a"]; sh, hh, qt, r = N.learn(p, a); d = p["d"]; n = len(d); w = Cm.wr_(p); D = qt*r; out = []
    at = a + (1 - a)*D if v[0] == "G" else a + 0*D; s_ = sig(at, v)
    for _ in range(reps):
        dt = d + rng.normal(0, 1, n)*k["floor"]*sh; u = at*dt; ut = u + rng.normal(0, 1, n)*np.sqrt((s_*dt)**2 + p["z0"]**2)
        y = np.where(np.abs(u)/sh < k["th"], 0., ut)
        if v[0] == "M": y = np.where(rng.random(n) < D, d + rng.normal(0, 1, n)*k["floor"]*sh, y)
        y = np.where(rng.random(n) < k["pi0"], 0., y); y = w(y); out.append(W.profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(out, 0)
profile4 = W.profile4
