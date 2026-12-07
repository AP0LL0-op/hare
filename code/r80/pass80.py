"""R80 pass80 — B0 (M1S-h: hard hold) path verbatim from claude/code/m1sh-core.md (paths changed to /home/claude/bc; C0/E0/WRM branches omitted)."""
import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r77"); import white77 as WH; S = WH.S; Cm = S.Cm; N = S.N; W = S.W
from noiseN import A, F0, TP, LP, BE, C, npdf, tpdf, Noise
G16 = (S.GX, S.GW); gx, gw = np.polynomial.hermite.hermgauss(64); G64 = (gx*np.sqrt(2), gw/np.sqrt(np.pi))
def lik(p, a, sh, qt, r, c=C, hard=False):
    d, y = p["d"], p["y"]; w = Cm.wr_(p); zero = npdf(y, 0, p["z0"]); D = qt*r; z0 = p["z0"]
    fu = npdf(w(y - d)[None, :], 0., F0[:, None]*sh[None, :]); T = TP[:, None, None]; GX, GW = G64 if hard else G16
    Ph = 0.; Pm = 0.
    for x, g in zip(GX, GW):
        uk = a*(d[None, :] + x*F0[:, None]*sh[None, :])
        hk = (np.abs(uk)[None]/sh < T).astype(float) if hard else S.hold(uk[None], sh, T)
        sdk = np.sqrt((c*uk)**2 + z0**2); Ph = Ph + g*hk; Pm = Pm + g*(1 - hk)*npdf(w(y[None, :] - uk), 0., sdk)[None]
    body = D*fu[None] + (1 - D)*(Ph*zero + Pm)
    return {lp: np.log(lp*zero + (1 - lp)*body + 1e-300) for lp in LP}
def fit(p, v="B0"):
    best = (-np.inf,)
    for a in A:
        sh, hh, qt, r = N.learn(p, a)
        for lp, M in lik(p, a, sh, qt, r, hard=True).items():
            ll = M.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
            if ll[j] > best[0]: best = (float(ll[j]), float(a), lp, j)
    ll, a, lp, j = best; n = len(p["y"])
    return dict(bic=-2*ll + 4*np.log(n), a=a, th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp), n=n)
def sim(p, k, rng, v="B0", reps=20, learned=None):
    a = k["a"]; sh, hh, qt, r = learned if learned is not None else N.learn(p, a)
    d = p["d"]; n = len(d); w = Cm.wr_(p); D = qt*r; out = []
    for _ in range(reps):
        u = a*(d + rng.normal(0, 1, n)*k["floor"]*sh); ut = u + rng.normal(0, 1, n)*np.sqrt((C*u)**2 + p["z0"]**2)
        hold = (np.abs(u)/sh < k["th"])
        ym = np.where(hold, 0., ut); y = np.where(rng.random(n) < D, d + rng.normal(0, 1, n)*k["floor"]*sh, ym)
        y = np.where(rng.random(n) < k["pi0"], 0., y); y = w(y); out.append(W.profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(out, 0)
