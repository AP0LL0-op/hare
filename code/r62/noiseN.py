"""R62: M1 with a Bayesian (Student-t) noise layer with forgetting, no range-based starting guess. See PREREG.md."""
import sys, os, numpy as np
from math import lgamma
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(BASE, "r54")); import m1w as W
ETA = W.ETA
def tpdf(d, s2, nu):
    return np.exp(lgamma((nu + 1)/2) - lgamma(nu/2))/np.sqrt(nu*np.pi*s2)*(1 + d*d/(nu*s2))**(-(nu + 1)/2)
class Noise:
    def __init__(s): s.A = 0.; s.B = 0.
    def ready(s): return s.B > 1e-9 and s.A > 1e-12
    def pred(s, a):                                         # predictive error variance (scale) and dof
        S = s.A/s.B; return S*(s.B + 1)/s.B, max(s.B, 1e-3)
    def sh(s, a): return np.sqrt((s.A/s.B)*(2 - a)/2) if s.ready() else np.nan
    def update(s, d, w):
        s.A *= (1 - ETA); s.B *= (1 - ETA); s.A += w*d*d; s.B += w
def learn(p, a, model="N"):
    d, U, n = p["d"], p["U"], len(p["d"]); sh = np.empty(n); hh = np.empty(n); qt = np.empty(n); r_ = np.empty(n)
    wr = W.F5.wrap if p["circ"] else (lambda z: z); Nz = Noise(); rs = 0.; prev = None; cq = [0., 0.]
    for t in range(n):
        H = (rs + 1)/(t + 2); hh[t] = H
        if prev is not None: W.fade_add(cq, prev[0], prev[1])
        qt[t] = W.frac(cq)
        if Nz.ready():
            s2, nu = Nz.pred(a); g = tpdf(d[t], s2, nu); r = H*U/(H*U + (1 - H)*g); sh[t] = Nz.sh(a)
        else:
            r = 0.; sh[t] = np.nan
        r_[t] = r
        if p["hasnext"][t] and np.isfinite(sh[t]):
            prev = (r, (float(abs(wr(p["rel"][t] - a*d[t]))) - p["n_new"][t])/sh[t])
        else: prev = None
        Nz.update(d[t], 1 - r); rs += r
    first = np.where(np.isfinite(sh))[0]
    if len(first): sh[:first[0]] = sh[first[0]]                 # trial(s) before any error: use the first available estimate for scale only
    return sh, hh, qt, r_
from m1w import npdf, A, F0, profile4, BE, C, TP, LP
def lik(p, a, sh, qt, r):
    d, y = p["d"], p["y"]; zero = npdf(y, 0, p["z0"]); u = a*d; D = qt*r
    hold = 1/(1 + np.exp(-(TP[:, None] - np.abs(u)[None, :]/sh[None, :])/BE))
    P = npdf(y[None, :], u[None, :], np.sqrt((F0[:, None]*sh[None, :])**2 + (C*u)[None, :]**2)); fu = npdf(y[None, :], d[None, :], F0[:, None]*sh[None, :])
    body = D*fu[None] + (1 - D)*(hold[:, None, :]*zero + (1 - hold)[:, None, :]*P[None])
    return {lp: np.log(lp*zero + (1 - lp)*body + 1e-300) for lp in LP}
def fit(p, model="N"):
    best = (-np.inf,)
    for a in A:
        sh, hh, qt, r = learn(p, a)
        for lp, M in lik(p, a, sh, qt, r).items():
            ll = M.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
            if ll[j] > best[0]: best = (float(ll[j]), a, lp, j)
    ll, a, lp, j = best; n = len(p["y"])
    return dict(bic=-2*ll + 4*np.log(n), a=float(a), th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp), n=n)
def sim(p, kn, model, rng, reps=20):
    a = kn["a"]; sh, hh, qt, r = learn(p, a); d = p["d"]; N_ = len(d)
    D = qt*r; u = a*d; hold = 1/(1 + np.exp(-(kn["th"] - np.abs(u)/sh)/BE)); sd = np.sqrt((kn["floor"]*sh)**2 + (C*u)**2); out = []
    for _ in range(reps):
        a1, a2, a3 = rng.random(N_), rng.random(N_), rng.random(N_)
        y = np.where(a2 < D, d + rng.normal(0, 1, N_)*kn["floor"]*sh, np.where(a3 < hold, 0., rng.normal(u, sd))); y = np.where(a1 < kn["pi0"], 0., y)
        out.append(profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(out, 0), sh
def play(runs, k, model, Uu, rng_scale, circ, rng):
    wr = W.F5.wrap if circ else (lambda z: z); a = k["a"]; Nz = Noise(); rs = 0.; t_all = 0; cq = [0., 0.]; D_out, Y_out = [], []; sh_last = rng_scale/6.
    for r_ in runs:
        b = 0.; prev = None; dd, yy = [], []
        for t in range(len(r_["x"])):
            x = r_["x"][t]; d = float(wr(x - b)); H = (rs + 1)/(t_all + 2)
            if Nz.ready(): s2, nu = Nz.pred(a); g = tpdf(d, s2, nu); rr = H*Uu/(H*Uu + (1 - H)*g); sh = Nz.sh(a); sh_last = sh
            else: rr = 0.; sh = sh_last
            if prev is not None and Nz.ready():
                rp, xp, bp, dp = prev; W.fade_add(cq, rp, (abs(wr(x - (bp + a*dp))) - abs(wr(x - xp)))/sh)
            q = W.frac(cq)
            if rng.random() < k["pi0"]: y = 0.
            elif rng.random() < q*rr: y = rng.normal(d, k["floor"]*sh)
            else:
                u = a*d; hold = 1/(1 + np.exp(-(k["th"] - abs(u)/sh)/BE))
                y = 0. if rng.random() < hold else rng.normal(u, np.sqrt((k["floor"]*sh)**2 + (C*u)**2))
            dd.append(d); yy.append(y); prev = (rr, x, b, d); Nz.update(d, 1 - rr); rs += rr; t_all += 1; b = float(wr(b + y))
        D_out.append(np.array(dd)); Y_out.append(np.array(yy))
    return D_out, Y_out
