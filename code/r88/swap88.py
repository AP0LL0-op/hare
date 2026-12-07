import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r80"); import pass80 as PS; N = PS.N; W = PS.W
from noiseN import A, TP, F0
ETA = N.ETA
def learn(p, a, v):
    sh, hh, qt, r = N.learn(p, a)
    if v == "N": g = sh
    elif v == "AU": g = sh/np.sqrt((2 - a)/2)
    else:
        d = p["d"]; n = len(d); g = np.empty(n); Au = Bu = 0.
        for t in range(n):
            g[t] = np.sqrt(Au/Bu) if Bu > 1e-9 and Au > 1e-12 else np.nan
            Au = (1 - ETA)*Au + d[t]**2; Bu = (1 - ETA)*Bu + 1.
        f = np.where(np.isfinite(g))[0]; g[:f[0]] = g[f[0]]
    return g, hh, qt, r
def fit(p, v):
    best = (-np.inf,)
    for a in A:
        g, hh, qt, r = learn(p, a, v)
        for lp, M in PS.lik(p, a, g, qt, r, hard=True).items():
            ll = M.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
            if ll[j] > best[0]: best = (float(ll[j]), float(a), lp, j)
    ll, a, lp, j = best; n = len(p["y"])
    return dict(bic=-2*ll + 4*np.log(n), a=a, th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp), n=n)
def sim(p, kn, v, rng): return PS.sim(p, kn, rng, "B0", learned=learn(p, kn["a"], v))
profile4 = W.profile4
def ratio(p, a, v): return (0., 0.)
