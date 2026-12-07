import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r99"); import swap99 as M
N, W, Cm = M.N, M.W, M.Cm; CG, A, TP, F0 = M.CG, M.A, M.TP, M.F0; lik, sim0 = M.lik, M.sim
EG = (.005, .01, .015, .03, .06)
def eta_task(p):
    s = np.asarray(p["sig"], float); return float((np.sum(s[1:] != s[:-1]) + 1)/len(s))
def learn(p, a, eta):   # = swap95.learn (Gaussian detector, Student-t gate) with fade rate eta for traces and q's counter
    d, U, n = p["d"], p["U"], len(p["d"]); sh = np.empty(n); qt = np.empty(n); r_ = np.empty(n)
    wr = W.F5.wrap if p["circ"] else (lambda z: z); Nz = N.Noise(); rs = 0.; prev = None; cq = [0., 0.]
    for t in range(n):
        H = (rs + 1)/(t + 2)
        if prev is not None:
            cq[0] *= (1 - eta); cq[1] *= (1 - eta); cq[0] += prev[0]*max(prev[1], 0.); cq[1] += prev[0]*abs(prev[1])
        qt[t] = W.frac(cq)
        if Nz.ready():
            s2, nu = Nz.pred(a); S = Nz.A/Nz.B
            gt = N.tpdf(d[t], s2, nu); gg = np.exp(-.5*d[t]**2/S)/np.sqrt(2*np.pi*S)
            rt = H*U/(H*U + (1 - H)*gt); rg = H*U/(H*U + (1 - H)*gg); sh[t] = Nz.sh(a)
        else: rt = rg = 0.; sh[t] = np.nan
        r_[t] = rg
        prev = (rg, (float(abs(wr(p["rel"][t] - a*d[t]))) - p["n_new"][t])/sh[t]) if (p["hasnext"][t] and np.isfinite(sh[t])) else None
        w = 1 - rt; Nz.A *= (1 - eta); Nz.B *= (1 - eta); Nz.A += w*d[t]*d[t]; Nz.B += w; rs += rg
    f = np.where(np.isfinite(sh))[0]
    if len(f): sh[:f[0]] = sh[f[0]]
    return sh, qt, r_
def fit_eta(p, eta, k=5):
    best = (-np.inf,)
    for a in A:
        sh, qt, r = learn(p, a, eta)
        for c in CG:
            for lp, L in lik(p, a, sh, qt, r, c).items():
                ll = L.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
                if ll[j] > best[0]: best = (float(ll[j]), float(a), c, lp, j)
    ll, a, c, lp, j = best; n = len(p["y"])
    return dict(ll=ll, bic=-2*ll + k*np.log(n), a=a, c=c, th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp), eta=eta)
def sim(p, k, rng, reps=20):   # same random-number order as R99 sims
    a, eta = k["a"], k["eta"]; sh, qt, r = learn(p, a, eta); d = p["d"]; n = len(d); w = Cm.wr_(p); D = qt*r; out = []; s_ = k["c"]*a
    for _ in range(reps):
        dt = d + rng.normal(0, 1, n)*k["floor"]*sh; u = a*dt; ut = u + rng.normal(0, 1, n)*np.sqrt((s_*dt)**2 + p["z0"]**2)
        ym = np.where(np.abs(u)/sh < k["th"], 0., ut); y = np.where(rng.random(n) < D, d + rng.normal(0, 1, n)*k["floor"]*sh, ym)
        y = np.where(rng.random(n) < k["pi0"], 0., y); y = w(y); out.append(W.profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(out, 0)
