"""R110: Mish (R99 MiSh-L) with a graded ordinary learning rate. Same 5 per-person knobs (a, theta, f, lapse, c); no new parameters.
GD: a_t = a + (1 - a) * D_t,  D_t = q_t * r_t (Mish's own reset probability)
GR: a_t = a + (1 - a) * r_t = r_t + (1 - r_t) * a  (Nassar et al. 2010 form: change-point probability + (1 - CPP) * baseline rate)
In both: ordinary update u = a_t * d~, spread c * |u|, hold if |u|/s < theta; the all-or-none reset branch (probability D_t) is unchanged.
Likelihood code is R106's swap106.lik (frozen), which takes any per-trial rate vector."""
import sys, numpy as np
sys.path.insert(0, "/home/apollo/biological computing/r110run/bc/r106"); import swap106 as M6
M = M6.M; Cm, W, TP, F0, CG, A, LP = M.Cm, M.W, M.TP, M.F0, M.CG, M.A, M.LP
lik = M6.lik
VARIANTS = ("GD", "GR")
def rate(a, qt, r, v):
    g = qt*r if v == "GD" else r
    return np.minimum(a + (1 - a)*np.asarray(g, float), .999)
def fit(p, v):
    best = (-np.inf,); n = len(p["y"])
    for a in A:
        sh, qt, r = M.learn(p, a); at = rate(a, qt, r, v)
        for c in CG:
            for lp, L in lik(p, a, sh, qt, r, c, at).items():
                ll = L.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
                if ll[j] > best[0]: best = (float(ll[j]), float(a), c, lp, j)
    ll, a, c, lp, j = best
    return dict(bic=-2*ll + 5*np.log(n), a=a, c=c, th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp), n=n)
def trial_ll(p, k, v):
    """Per-trial log-likelihood at fitted settings k. v = 'MISH' or a variant."""
    a = k["a"]; sh, qt, r = M.learn(p, a)
    L = M.lik(p, a, sh, qt, r, k["c"]) if v == "MISH" else lik(p, a, sh, qt, r, k["c"], rate(a, qt, r, v))
    return L[k["pi0"]][list(TP).index(k["th"]), list(F0).index(k["floor"])], np.abs(p["d"])/sh
def sim(p, k, v, rng, reps=20):
    """Own-knob simulation, same random-number order as swap99.sim / swap106.sim (common seeds across models)."""
    a = k["a"]; sh, qt, r = M.learn(p, a); d = p["d"]; n = len(d); w = Cm.wr_(p); D = qt*r; at = rate(a, qt, r, v); out = []
    for _ in range(reps):
        dt = d + rng.normal(0, 1, n)*k["floor"]*sh; u = at*dt; ut = u + rng.normal(0, 1, n)*np.sqrt((k["c"]*u)**2 + p["z0"]**2)
        ym = np.where(np.abs(u)/sh < k["th"], 0., ut); y = np.where(rng.random(n) < D, d + rng.normal(0, 1, n)*k["floor"]*sh, ym)
        y = np.where(rng.random(n) < k["pi0"], 0., y); y = w(y); out.append(W.profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(out, 0)
