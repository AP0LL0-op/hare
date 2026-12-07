"""R84 exploratory (post hoc, labeled): is L1's loss the robust (log-domain, clipped) estimator or the Gaussian surprise test?
L2 = variance-domain leaky mean s2 += k*w*(d^2 - s2), k = max(1/(n+1), eta), Gaussian test. NT = M1N's leaky accumulators A, B but Gaussian test (no Student-t)."""
import sys, os, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/home/claude/bc/r84"); import swap84 as M, data84 as D
PS, N, W = M.PS, M.N, M.W
def learn_X(p, a, v):
    d, U, n = p["d"], p["U"], len(p["d"]); sh = np.empty(n); qt = np.empty(n); r_ = np.empty(n); hh = np.empty(n)
    wr = W.F5.wrap if p["circ"] else (lambda z: z); s2 = None; ne = 0.; Az = Bz = 0.; rs = 0.; prev = None; cq = [0., 0.]
    for t in range(n):
        H = (rs + 1)/(t + 2); hh[t] = H
        if prev is not None: W.fade_add(cq, prev[0], prev[1])
        qt[t] = W.frac(cq)
        S2 = (Az/Bz if Bz > 1e-9 and Az > 1e-12 else None) if v == "NT" else s2
        if S2 is not None:
            g = np.exp(-.5*d[t]**2/S2)/np.sqrt(2*np.pi*S2); r = H*U/(H*U + (1 - H)*g); sh[t] = np.sqrt(S2*(2 - a)/2)
        else: r = 0.; sh[t] = np.nan
        r_[t] = r
        prev = (r, (float(abs(wr(p["rel"][t] - a*d[t]))) - p["n_new"][t])/sh[t]) if (p["hasnext"][t] and np.isfinite(sh[t])) else None
        w = 1 - r
        if v == "NT": Az *= (1 - M.ETA); Bz *= (1 - M.ETA); Az += w*d[t]**2; Bz += w
        elif s2 is None:
            if abs(d[t]) > 0: s2 = d[t]**2; ne = w
        else: k = max(1/(ne + 1), M.ETA); s2 += k*w*(d[t]**2 - s2); ne += w
        rs += r
    f = np.where(np.isfinite(sh))[0]
    if len(f): sh[:f[0]] = sh[f[0]]
    return sh, hh, qt, r_
def fit(p, v):
    best = (-np.inf,)
    for a in M.A:
        sh, hh, qt, r = learn_X(p, a, v)
        for lp, Mm in PS.lik(p, a, sh, qt, r, hard=True).items():
            ll = Mm.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
            if ll[j] > best[0]: best = (float(ll[j]),)
    return -2*best[0] + 4*np.log(len(p["y"]))
P = D.load_all()
def J(x): w, i = x; p = P[w][i]; return dict(w=w, id=p["id"], L2=fit(p, "L2"), NT=fit(p, "NT"))
if __name__ == "__main__":
    with Pool(2) as pool: R = pool.map(J, [(w, i) for w in D.SETS for i in range(len(P[w]))], chunksize=8)
    json.dump(R, open("/home/claude/bc/r84/expl84.json", "w")); print("done")
