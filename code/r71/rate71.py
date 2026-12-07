"""R71: principled base learning rate variants on top of M1N. See PREREG.md."""
import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r62"); import noiseN as N; W = N.W
from noiseN import npdf, F0, TP, LP, BE, C
KG = {"A1": [.75, 1., 1.5, 2., 2.5, 3., 4., 5.], "A2": [.75, 1., 1.5, 2., 2.5, 3., 4., 5.], "A3": [.1, .2, .3, .4, .5, .6, .8, 1.], "A4": [.1, .2, .3, .4, .5, .6, .8, 1.]}
def Ebar(H): return -H*np.log(H)/(1 - H)
def learn(p, k, v):
    d, U, n = p["d"], p["U"], len(p["d"]); sh = np.empty(n); qt = np.empty(n); r_ = np.empty(n); at = np.empty(n)
    wr = W.F5.wrap if p["circ"] else (lambda z: z); Nz = N.Noise(); rs = 0.; prev = None; cq = [0., 0.]; tau = .5; blk = p["blk"]
    zeta = k if v in ("A3", "A4") else 0.
    for t in range(n):
        if t > 0 and blk[t] != blk[t - 1]: tau = .5
        H = (rs + 1)/(t + 2)
        a = min(1., k*tau) if v == "A1" else (min(1., k*Ebar(H)) if v == "A2" else min(1., tau))
        a = max(a, 1e-3); at[t] = a
        if prev is not None: W.fade_add(cq, prev[0], prev[1])
        qt[t] = W.frac(cq)
        if Nz.ready():
            s2, nu = Nz.pred(a); g = N.tpdf(d[t], s2, nu); r = H*U/(H*U + (1 - H)*g); sh[t] = Nz.sh(a)
            S2 = sh[t]**2; Om = r; dl = d[t]
            Vn = Om*S2 + (1 - Om)*(tau*S2 + zeta**2*dl**2) + Om*(1 - Om)*(dl*(1 - tau))**2; tau = Vn/(Vn + S2)
        else: r = 0.; sh[t] = np.nan
        r_[t] = r
        prev = (r, (float(abs(wr(p["rel"][t] - a*d[t]))) - p["n_new"][t])/sh[t]) if (p["hasnext"][t] and np.isfinite(sh[t])) else None
        Nz.update(d[t], 1 - r); rs += r
    f = np.where(np.isfinite(sh))[0]
    if len(f): sh[:f[0]] = sh[f[0]]
    return sh, qt, r_, at
def spread(v, k, sh, u, d, floor):
    return np.sqrt((floor*sh)**2 + ((k*d)**2 if v == "A3" else (C*u)**2))
def lik(p, k, v, sh, qt, r, at):
    d, y = p["d"], p["y"]; zero = npdf(y, 0, p["z0"]); u = at*d; D = qt*r
    hold = 1/(1 + np.exp(-(TP[:, None] - np.abs(u)[None, :]/sh[None, :])/BE))
    sd = np.sqrt((F0[:, None]*sh[None, :])**2 + (((k*d)**2) if v == "A3" else (C*u)**2)[None, :])
    P = npdf(y[None, :], u[None, :], sd); fu = npdf(y[None, :], d[None, :], F0[:, None]*sh[None, :])
    body = D*fu[None] + (1 - D)*(hold[:, None, :]*zero + (1 - hold)[:, None, :]*P[None])
    return {lp: np.log(lp*zero + (1 - lp)*body + 1e-300) for lp in LP}
def fit(p, v):
    best = (-np.inf,)
    for k in KG[v]:
        sh, qt, r, at = learn(p, k, v)
        for lp, M in lik(p, k, v, sh, qt, r, at).items():
            ll = M.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
            if ll[j] > best[0]: best = (float(ll[j]), k, lp, j, float(np.mean(at)))
    ll, k, lp, j, am = best; n = len(p["y"])
    return dict(bic=-2*ll + 4*np.log(n), k=float(k), th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp), mean_a=am, n=n)
def sim(p, kn, v, rng, reps=20):
    k = kn["k"]; sh, qt, r, at = learn(p, k, v); d = p["d"]; n = len(d); D = qt*r; u = at*d
    hold = 1/(1 + np.exp(-(kn["th"] - np.abs(u)/sh)/BE)); sd = spread(v, k, sh, u, d, kn["floor"]); out = []
    for _ in range(reps):
        a1, a2, a3 = rng.random(n), rng.random(n), rng.random(n)
        y = np.where(a2 < D, d + rng.normal(0, 1, n)*kn["floor"]*sh, np.where(a3 < hold, 0., rng.normal(u, sd))); y = np.where(a1 < kn["pi0"], 0., y)
        out.append(W.profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(out, 0), at
