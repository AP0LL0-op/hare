"""R114: graded HARE (GD, R110) with a probabilistic hold. Everything else is GD.
GD hold: hold (no move) if |u|/s < theta (hard step; perception noise already blurs it).
PA: P(hold) = h * exp(-0.5 * (|u|/s / theta)^2)   Gaussian falloff with a ceiling h   (6 knobs: a, theta, f, c, lapse, h)
PB: P(hold) = h * 1[|u|/s < theta]                  hard step with a ceiling h          (6 knobs)
PC: P(hold) = exp(-0.5 * (|u|/s / theta)^2)          Gaussian falloff, no ceiling        (5 knobs; parameter-free swap)
The Gaussian-with-ceiling shape follows the non-update function of Nassar et al. 2021 (scaled normal density over the planned update), here in HARE's own
noise-scaled units, so it stays local and self-taught. theta = 0 means no holding. h grid (.5 ... 1); h = 1 in PB is GD."""
import sys, numpy as np
sys.path.insert(0, "/home/apollo/biological computing/r110run/bc/r110"); import graded110 as G
M = G.M; Cm, W, TP, F0, CG, A, LP, npdf, GX, GW = M.Cm, M.W, M.TP, M.F0, M.CG, M.A, M.LP, M.npdf, M.GX, M.GW
HG = (.5, .6, .7, .8, .9, .95, 1.)
VARIANTS = {"PA": ("gauss", HG, 6), "PB": ("step", HG, 6), "PC": ("gauss", (1.,), 5)}
def holdp(z, T, shape):
    if shape == "step": return (z < T).astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(T > 0, np.exp(-.5*(z/np.where(T > 0, T, 1.))**2), 0.)
def lik(p, a, sh, qt, r, c, at, shape, h):
    d, y = p["d"], p["y"]; w = Cm.wr_(p); zero = npdf(y, 0, p["z0"]); D = qt*r; z0 = p["z0"]; T = TP[:, None, None]; Ph = 0.; Pm = 0.
    fu = npdf(w(y - d)[None, :], 0., F0[:, None]*sh[None, :])
    for x, g in zip(GX, GW):
        dk = d[None, :] + x*F0[:, None]*sh[None, :]; uk = at[None, :]*dk; hk = h*holdp((np.abs(uk)/sh)[None], T, shape)
        Ph = Ph + g*hk; Pm = Pm + g*(1 - hk)*npdf(w(y[None, :] - uk), 0., np.sqrt((c*uk)**2 + z0**2))[None]
    body = D*fu[None] + (1 - D)*(Ph*zero + Pm)
    return {lp: np.log(lp*zero + (1 - lp)*body + 1e-300) for lp in LP}
def fit(p, v):
    shape, hs, k = VARIANTS[v]; best = (-np.inf,); n = len(p["y"])
    for a in A:
        sh, qt, r = M.learn(p, a); at = G.rate(a, qt, r, "GD")
        for c in CG:
            for h in hs:
                for lp, L in lik(p, a, sh, qt, r, c, at, shape, h).items():
                    ll = L.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
                    if ll[j] > best[0]: best = (float(ll[j]), float(a), c, h, lp, j)
    ll, a, c, h, lp, j = best
    return dict(bic=-2*ll + k*np.log(n), a=a, c=c, h=h, th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp), n=n)
def trial_ll(p, kv, v):
    shape = VARIANTS[v][0]; a = kv["a"]; sh, qt, r = M.learn(p, a)
    L = lik(p, a, sh, qt, r, kv["c"], G.rate(a, qt, r, "GD"), shape, kv["h"])
    return L[kv["pi0"]][list(TP).index(kv["th"]), list(F0).index(kv["floor"])], np.abs(p["d"])/sh
def sim(p, kv, v, rng, reps=20):
    shape = VARIANTS[v][0]; a = kv["a"]; sh, qt, r = M.learn(p, a); d = p["d"]; n = len(d); w = Cm.wr_(p); D = qt*r; at = G.rate(a, qt, r, "GD"); out = []
    for _ in range(reps):
        dt = d + rng.normal(0, 1, n)*kv["floor"]*sh; u = at*dt; ut = u + rng.normal(0, 1, n)*np.sqrt((kv["c"]*u)**2 + p["z0"]**2)
        ph = kv["h"]*holdp(np.abs(u)/sh, np.float64(kv["th"]), shape)
        ym = np.where(rng.random(n) < ph, 0., ut); y = np.where(rng.random(n) < D, d + rng.normal(0, 1, n)*kv["floor"]*sh, ym)
        y = np.where(rng.random(n) < kv["pi0"], 0., y); y = w(y); out.append(W.profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(out, 0)
