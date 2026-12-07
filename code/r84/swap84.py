"""R84 Swap 1 on the original M1S-h code: local spread rule in place of the Bayesian Student-t noise layer."""
import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r80"); import pass80 as PS; N = PS.N; W = PS.W
from noiseN import A, TP, F0, LP
ETA = N.ETA
def learn_L(p, a, fixed):
    d, U, n = p["d"], p["U"], len(p["d"]); sh = np.empty(n); hh = np.empty(n); qt = np.empty(n); r_ = np.empty(n)
    wr = W.F5.wrap if p["circ"] else (lambda z: z); s = None; ne = 0.; rs = 0.; prev = None; cq = [0., 0.]
    for t in range(n):
        H = (rs + 1)/(t + 2); hh[t] = H
        if prev is not None: W.fade_add(cq, prev[0], prev[1])
        qt[t] = W.frac(cq)
        if s is not None:
            S2 = s*s; g = np.exp(-.5*d[t]**2/S2)/np.sqrt(2*np.pi*S2); r = H*U/(H*U + (1 - H)*g); sh[t] = s*np.sqrt((2 - a)/2)
        else: r = 0.; sh[t] = np.nan
        r_[t] = r
        prev = (r, (float(abs(wr(p["rel"][t] - a*d[t]))) - p["n_new"][t])/sh[t]) if (p["hasnext"][t] and np.isfinite(sh[t])) else None
        w = 1 - r
        if s is None:
            if abs(d[t]) > 0: s = abs(d[t]); ne = w
        else:
            k = ETA if fixed else max(1/(ne + 1), ETA); s *= np.exp(np.clip(w*k*((d[t]/s)**2 - 1)/2, -1, 1)); ne += w
        rs += r
    f = np.where(np.isfinite(sh))[0]
    if len(f): sh[:f[0]] = sh[f[0]]
    return sh, hh, qt, r_
def learn(p, a, v): return N.learn(p, a) if v == "N" else learn_L(p, a, v == "L0")
def fit(p, v):
    best = (-np.inf,)
    for a in A:
        sh, hh, qt, r = learn(p, a, v)
        for lp, M in PS.lik(p, a, sh, qt, r, hard=True).items():
            ll = M.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
            if ll[j] > best[0]: best = (float(ll[j]), float(a), lp, j)
    ll, a, lp, j = best; n = len(p["y"])
    return dict(bic=-2*ll + 4*np.log(n), a=a, th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp), n=n)
def sim(p, kn, v, rng): return PS.sim(p, kn, rng, "B0", learned=learn(p, kn["a"], v))
def ratio(p, a, v):
    sh = learn(p, a, v)[0]; return float(np.median(sh[:20]/p["sig"][:20])), float(np.median(sh/p["sig"]))
profile4 = W.profile4
