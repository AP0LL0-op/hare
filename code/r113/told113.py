"""R113 (exploratory): 'told' graded HARE — given the same task facts the Nassar 2021 model gets. Same 5 knobs as GD; no new parameters.
T1 (told noise): the noise scale is the true outcome SD instead of the learned trace: s_t = sig_t, detector variance S_t = sig_t^2 * 2/(2 - a)
   (the stationary prediction-error variance of a delta rule with rate a; the same mapping Mish's learned trace converges to).
T2 (told noise + condition): T1, plus the commit share is told by the condition: q = 1 in change-point blocks, 0 in oddball blocks.
Hazard, change belief and (T1) the commit share are still learned exactly as in Mish (swap95.learn), so no hazard is handed over —
the Nassar 2021 model fits its hazard too. Everything downstream (graded rate, hold, perception and update noise, lapse) is GD (R110)."""
import sys, numpy as np
sys.path.insert(0, "/home/apollo/biological computing/r110run/bc/r110"); import graded110 as G
W = G.W; M = G.M
def learn_told(p, a, cond):
    d, U, n = p["d"], p["U"], len(p["d"]); sig = np.asarray(p["sig"], float); ob = np.array([c == "OB" for c in p["ctx"]])
    sh = sig.copy(); qt = np.empty(n); r_ = np.empty(n); wr = W.F5.wrap if p["circ"] else (lambda z: z); rs = 0.; prev = None; cq = [0., 0.]
    for t in range(n):
        H = (rs + 1)/(t + 2)
        if prev is not None: W.fade_add(cq, prev[0], prev[1])
        qt[t] = (0. if ob[t] else 1.) if cond else W.frac(cq)
        S = sig[t]**2*2/(2 - a); g = np.exp(-.5*d[t]**2/S)/np.sqrt(2*np.pi*S); r = H*U/(H*U + (1 - H)*g); r_[t] = r
        prev = (r, (float(abs(wr(p["rel"][t] - a*d[t]))) - p["n_new"][t])/sh[t]) if p["hasnext"][t] else None
        rs += r
    return sh, qt, r_
def fit(p, v):
    cond = v == "T2"; best = (-np.inf,); n = len(p["y"])
    for a in G.A:
        sh, qt, r = learn_told(p, a, cond); at = G.rate(a, qt, r, "GD")
        for c in G.CG:
            for lp, L in G.lik(p, a, sh, qt, r, c, at).items():
                ll = L.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
                if ll[j] > best[0]: best = (float(ll[j]), float(a), c, lp, j)
    ll, a, c, lp, j = best
    return dict(bic=-2*ll + 5*np.log(n), a=a, c=c, th=float(G.TP[j[0]]), floor=float(G.F0[j[1]]), pi0=float(lp), n=n)
