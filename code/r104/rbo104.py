import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r99"); import swap99 as M
Cm, W, npdf, LP = M.Cm, M.W, M.npdf, M.LP
HG = (.02, .05, .1, .2, .35, .5, .7, .9); KG = (.5, .75, 1., 1.5, 2., 3., 5.); CR = (.15, .3, .45, .7, 1., 1.5)
def alpha(p, H, k):
    d = p["d"]; s2 = (k*np.asarray(p["sig"], float))**2; U = p["U"]; n = len(d); al = np.empty(n); tau = .5
    for t in range(n):
        v = s2[t]/(1 - tau); g = np.exp(-.5*d[t]**2/v)/np.sqrt(2*np.pi*v); Om = H*U/(H*U + (1 - H)*g)
        al[t] = Om + (1 - Om)*tau
        num = Om*s2[t] + (1 - Om)*tau*s2[t] + Om*(1 - Om)*(d[t]*(1 - tau))**2; tau = min(max(num/(num + s2[t]), 1e-4), .9999)
    return al
def fit(p):
    d, y, z0 = p["d"], p["y"], p["z0"]; w = Cm.wr_(p); zero = npdf(y, 0, z0); n = len(y); best = (-np.inf,)
    for H in HG:
        for k in KG:
            u = alpha(p, H, k)*d
            for c in CR:
                body = npdf(w(y - u), 0., np.sqrt((c*u)**2 + z0**2))
                for lp in LP:
                    ll = float(np.log(lp*zero + (1 - lp)*body + 1e-300).sum())
                    if ll > best[0]: best = (ll, H, k, c, lp)
    ll, H, k, c, lp = best; return dict(bic=-2*ll + 4*np.log(n), H=H, k=k, c=c, pi0=float(lp))
def simY(p, kn, rng):
    u = alpha(p, kn["H"], kn["k"])*p["d"]; n = len(u); w = Cm.wr_(p)
    y = u + rng.normal(0, 1, n)*np.sqrt((kn["c"]*u)**2 + p["z0"]**2); return np.asarray(w(np.where(rng.random(n) < kn["pi0"], 0., y)), float)
def sim(p, kn, rng, reps=20):
    out = []
    for _ in range(reps): out.append(W.profile4(p["d"], simY(p, kn, rng), p["sig"], p["ctx"]))
    return np.nanmean(out, 0)
