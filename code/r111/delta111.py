"""R111 reference: plain delta rule. Fixed learning rate a, update noise SD sqrt((c*a*d)^2 + z0^2), lapse. 3 knobs, grids as in our models."""
import sys, numpy as np
sys.path.insert(0, "/home/apollo/biological computing/r111run/bc/r99"); import swap99 as M
A, CG, LP, npdf, Cm = M.A, M.CG, M.LP, M.npdf, M.Cm
def fit(p):
    d, y, z0 = p["d"], p["y"], p["z0"]; w = Cm.wr_(p); zero = npdf(y, 0, z0); n = len(y); best = (-np.inf,)
    for a in A:
        u = a*d
        for c in CG:
            body = npdf(w(y - u), 0., np.sqrt((c*u)**2 + z0**2))
            for lp in LP:
                ll = float(np.log(lp*zero + (1 - lp)*body + 1e-300).sum())
                if ll > best[0]: best = (ll, float(a), c, lp)
    ll, a, c, lp = best; return dict(bic=-2*ll + 3*np.log(n), a=a, c=c, pi0=float(lp))
