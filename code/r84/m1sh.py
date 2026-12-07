"""R84: rebuilt M1S-h (R72 circular geometry + R73 perception noise + R80 hard hold) and Swap 1 variants (local spread rule).
Rebuilt from the findings docs because the R72-R81 code was not available; validated against published numbers before any Swap 1 result.
Noise layer variants:
  "N"  : M1N Bayesian Student-t estimate with forgetting eta (baseline M1S-h).
  "L1" : local log-domain spread rule  log s += k_t*(delta^2 - 1)/2, delta = d/s, k_t = max(1/(n_eff+1), eta); Gaussian surprise test.
  "L0" : as L1 with a fixed step k = eta (strictly local, no count).
"""
import sys, os, numpy as np
from math import lgamma
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(BASE, "r62")); import noiseN as N
W = N.W
from m1w import npdf, A, F0, profile4, C, TP, LP
ETA = W.ETA
XG = np.linspace(-5, 5, 81); WG = np.exp(-.5*XG**2); WG /= WG.sum()          # perception-noise grid
from scipy.special import ndtr

class Local:
    def __init__(s, fixed): s.s = None; s.n = 0.; s.fixed = fixed
    def ready(s): return s.s is not None and s.s > 1e-9
    def update(s, d, w):
        if s.s is None:
            if w > .5 and abs(d) > 0: s.s = abs(d)
            return
        k = ETA if s.fixed else max(1/(s.n + 1), ETA)
        z2 = (d/s.s)**2; s.s *= np.exp(np.clip(w*k*(z2 - 1)/2, -1, 1)); s.n += w

def learn(p, a, nl="N"):
    """Returns sh (= world-SD scale s used for hold/noise), qt (jump gain), r (event responsibility)."""
    if nl == "N":
        sh, hh, qt, r = N.learn(p, a); return sh, qt, r
    d, U, n = p["d"], p["U"], len(p["d"]); sh = np.empty(n); qt = np.empty(n); r_ = np.empty(n)
    wr = W.F5.wrap if p["circ"] else (lambda z: z); L = Local(nl == "L0"); rs = 0.; prev = None; cq = [0., 0.]
    for t in range(n):
        H = (rs + 1)/(t + 2)
        if prev is not None: W.fade_add(cq, prev[0], prev[1])
        qt[t] = W.frac(cq)
        if L.ready():
            S2 = L.s**2; g = np.exp(-.5*d[t]**2/S2)/np.sqrt(2*np.pi*S2); r = H*U/(H*U + (1 - H)*g); sh[t] = L.s*np.sqrt((2 - a)/2)
        else: r = 0.; sh[t] = np.nan
        r_[t] = r
        prev = (r, (float(abs(wr(p["rel"][t] - a*d[t]))) - p["n_new"][t])/sh[t]) if (p["hasnext"][t] and np.isfinite(sh[t])) else None
        L.update(d[t], 1 - r); rs += r
    f = np.where(np.isfinite(sh))[0]
    if len(f): sh[:f[0]] = sh[f[0]]
    return sh, qt, r_

def _wr(p):
    return W.F5.wrap if p["circ"] else (lambda z: z)

def lik(p, a, sh, qt, r):
    """log-lik array per (theta, f) grid point and lapse: dict lp -> [len(TP), len(F0), n]."""
    d, y, z0 = p["d"], p["y"], p["z0"]; wr = _wr(p); n = len(d)
    zero = npdf(y, 0, z0); D = qt*r
    fsh = F0[:, None]*sh[None, :]                                   # [F, n]
    fu = npdf(wr(y - d)[None, :], 0, np.sqrt(fsh**2 + z0**2))      # jump: y = perceived error (+ floor z0)
    # ordinary branch with perception noise: dt = d + f*sh*x ; u = a*dt ; hold if |u|/sh < theta
    dt = d[None, :, None] + fsh[:, :, None]*XG[None, None, :]       # [F, n, K]
    u = a*dt; sdu = np.sqrt((C*u)**2 + z0**2)
    mv = npdf(wr(y[None, :, None] - u), 0, sdu)                     # [F, n, K]
    au = np.abs(u)/sh[None, :, None]
    out = {}
    body = np.empty((len(TP), len(F0), n))
    for i, th in enumerate(TP):
        keep = au >= th                                             # moves only where not held
        num = (WG*keep*mv).sum(-1); mass = (WG*keep).sum(-1)
        lo = (-th*sh/a - d)[None, :]/fsh; hi = (th*sh/a - d)[None, :]/fsh
        ph = np.clip(ndtr(hi) - ndtr(lo), 0, 1) if th > 0 else np.zeros_like(fsh)
        pm = np.where(mass > 1e-12, num/np.maximum(mass, 1e-12)*(1 - ph), 0.)
        body[i] = D*fu + (1 - D)*(ph*zero[None, :] + pm)
    for lp in LP: out[lp] = np.log(lp*zero + (1 - lp)*body + 1e-300)
    return out

def fit(p, nl="N"):
    best = (-np.inf,)
    for a in A:
        sh, qt, r = learn(p, a, nl)
        for lp, M in lik(p, a, sh, qt, r).items():
            ll = M.sum(-1); j = np.unravel_index(np.argmax(ll), ll.shape)
            if ll[j] > best[0]: best = (float(ll[j]), a, lp, j)
    ll, a, lp, j = best; n = len(p["y"])
    return dict(bic=-2*ll + 4*np.log(n), a=float(a), th=float(TP[j[0]]), floor=float(F0[j[1]]), pi0=float(lp), n=n, ll=ll)

def sim(p, kn, nl, rng, reps=20):
    a, f, th = kn["a"], kn["floor"], kn["th"]; sh, qt, r = learn(p, a, nl); d = p["d"]; n = len(d); D = qt*r; wr = _wr(p); z0 = p["z0"]; out = []
    for _ in range(reps):
        e = rng.normal(0, 1, n); dt = d + f*sh*e; u = a*dt
        hold = np.abs(u)/sh < th
        mv = rng.normal(u, np.sqrt((C*u)**2 + z0**2)); jp = dt + rng.normal(0, z0, n)
        y = np.where(rng.random(n) < D, jp, np.where(hold, 0., mv)); y = np.where(rng.random(n) < kn["pi0"], 0., y)
        y = wr(y)
        out.append(profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(out, 0)
