import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r80"); import pass80 as PS; N = PS.N; W = PS.W; Cm = PS.Cm
from noiseN import A, TP, F0, LP, npdf
gx, gw = np.polynomial.hermite.hermgauss(64); GX, GW = gx*np.sqrt(2), gw/np.sqrt(np.pi)
def sig(a, v): return .45*a if v == "DWU" else .55*np.sqrt(a*(1 - a))
def learn(p, a):   # D87 "DW": Gaussian change detector; Student-t admission gate on the scale trace
    d, U, n = p["d"], p["U"], len(p["d"]); sh = np.empty(n); qt = np.empty(n); r_ = np.empty(n)
    wr = W.F5.wrap if p["circ"] else (lambda z: z); Nz = N.Noise(); rs = 0.; prev = None; cq = [0., 0.]
    for t in range(n):
        H = (rs + 1)/(t + 2)
        if prev is not None: W.fade_add(cq, prev[0], prev[1])
        qt[t] = W.frac(cq)
        if Nz.ready():
            s2, nu = Nz.pred(a); S = Nz.A/Nz.B
            gt = N.tpdf(d[t], s2, nu); gg = np.exp(-.5*d[t]**2/S)/np.sqrt(2*np.pi*S)
            rt = H*U/(H*U + (1 - H)*gt); rg = H*U/(H*U + (1 - H)*gg); sh[t] = Nz.sh(a)
        else: rt = rg = 0.; sh[t] = np.nan
        r_[t] = rg
        prev = (rg, (float(abs(wr(p["rel"][t] - a*d[t]))) - p["n_new"][t])/sh[t]) if (p["hasnext"][t] and np.isfinite(sh[t])) else None
        Nz.update(d[t], 1 - rt); rs += rg
    f = np.where(np.isfinite(sh))[0]
    if len(f): sh[:f[0]] = sh[f[0]]
    return sh, qt, r_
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
        sh, qt, r = learn(p, a)
        for lp, M in lik(p, a, sh, qt, r, v).items():
            ll = M.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
            if ll[j] > best[0]: best = (float(ll[j]), float(a), lp, j)
    ll, a, lp, j = best; n = len(p["y"])
    return dict(bic=-2*ll + 4*np.log(n), a=a, th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp), n=n)
def sim(p, k, v, rng, reps=20):
    a = k["a"]; sh, qt, r = learn(p, a); d = p["d"]; n = len(d); w = Cm.wr_(p); D = qt*r; out = []; s_ = sig(a, v)
    for _ in range(reps):
        dt = d + rng.normal(0, 1, n)*k["floor"]*sh; u = a*dt; ut = u + rng.normal(0, 1, n)*np.sqrt((s_*dt)**2 + p["z0"]**2)
        ym = np.where(np.abs(u)/sh < k["th"], 0., ut); y = np.where(rng.random(n) < D, d + rng.normal(0, 1, n)*k["floor"]*sh, ym)
        y = np.where(rng.random(n) < k["pi0"], 0., y); y = w(y); out.append(W.profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(out, 0)
profile4 = W.profile4
