"""R133 frozen models (Dec 9 2026). Candidate HARE-6 = GD + jumpiness k (D130, verbatim learner); reported: GD + k + settling counter SU
(D123, c = .5 shared), noise-blind N21 and RBO-S (R126, verbatim), frozen v1 Mish (harm115.fit_mish). GD = harm115.fit_gd.
HARE-6 per person: best of GD (k = 1) and the D130 k grid, + ln n for the 6th knob (charged even when k = 1 wins, as in D130).
SU variant: same, with the SU rate replacing GD's graded rate; c = .5 fixed (not refit), so it also has 6 per-person knobs."""
import sys, math, numpy as np
B = "/home/apollo/biological computing/r110run/bc"
for d in ("r115", "r84"): sys.path.insert(0, f"{B}/{d}")
import harm115 as H
from scipy.optimize import minimize
M95 = sys.modules[H.M.learn.__module__]; N_, W = M95.N, M95.W
N, RS = H.N, H.RS
KG = (.25, .33, .45, .6, .8, 1.3, 1.7)      # D130 grid; k = 1 is GD itself
C_SU = .5

def learn_k(p, a, k):                        # verbatim D130 (run130.py)
    d, U, n = p["d"], p["U"], len(p["d"]); sh = np.empty(n); qt = np.empty(n); r_ = np.empty(n); k2 = k*k
    wr = W.F5.wrap if p["circ"] else (lambda z: z); Nz = N_.Noise(); rs = 0.; prev = None; cq = [0., 0.]
    for t in range(n):
        Hh = (rs + 1)/(t + 2)
        if prev is not None: W.fade_add(cq, prev[0], prev[1])
        qt[t] = W.frac(cq)
        if Nz.ready():
            s2, nu = Nz.pred(a); S_ = Nz.A/Nz.B
            gt = N_.tpdf(d[t], s2*k2, nu); gg = np.exp(-.5*d[t]**2/(S_*k2))/np.sqrt(2*np.pi*S_*k2)
            rt = Hh*U/(Hh*U + (1 - Hh)*gt); rg = Hh*U/(Hh*U + (1 - Hh)*gg); sh[t] = Nz.sh(a)
        else: rt = rg = 0.; sh[t] = np.nan
        r_[t] = rg
        prev = (rg, (float(abs(wr(p["rel"][t] - a*d[t]))) - p["n_new"][t])/sh[t]) if (p["hasnext"][t] and np.isfinite(sh[t])) else None
        Nz.update(d[t], 1 - rt); rs += rg
    f = np.where(np.isfinite(sh))[0]
    if len(f): sh[:f[0]] = sh[f[0]]
    return sh, qt, r_

def su_rate(a, qt, r, c=C_SU):               # verbatim D123 rate(..., "SU", c)
    Dt = qt*r; n = np.zeros(len(r)); m = 0.
    for t in range(len(r)):
        n[t] = m; m = 1 + (1 - Dt[t])*m
    s = c/(n + c); g = 1 - (1 - s)*(1 - Dt)
    return np.minimum(a + (1 - a)*g, .999)

def _learn(p, a, k): return H.M.learn(p, a) if k == 1. else learn_k(p, a, k)
def _fit_at(p, k, su):
    def gen():
        for a in H.A:
            sh, qt, r = _learn(p, a, k); at = su_rate(a, qt, r) if su else H.G.rate(a, qt, r, "GD")
            for c in H.CG: yield dict(a=float(a), c=c), H.lik_hare(p, sh, qt, r, at, c)
    f = H._best(p, gen(), 5); f["k"] = k; return f
def fit_hare6(p, gd=None, su=False):
    """Returns the 6-knob fit: per-k BICs (k = 1 first), best k and its knobs, and bic = best + ln n."""
    fits = [dict(gd, k=1.) if (gd is not None and not su) else _fit_at(p, 1., su)] + [_fit_at(p, k, su) for k in KG]
    j = int(np.argmin([f["bic"] for f in fits])); best = dict(fits[j]); n = len(p["y"])
    return dict(bic=float(best["bic"] + math.log(n)), k=float(best["k"]), knobs=best, by_k=[float(f["bic"]) for f in fits])

# --- noise-blind comparison models: verbatim R126 ---
KG_B = (.1, .15, .2, .3, .45, .65, 1., 1.5, 2.2, 3.3)
def blind(p): s0 = float(p["rng"])/20.; q = dict(p); q["sig"] = np.full(len(p["d"]), s0); return q
def fit_rbos_blind(p):
    old = RS.KG; RS.KG = KG_B
    try: return H.fit_rbos(blind(p))
    finally: RS.KG = old
def fit_n21_blind(p, starts=4, seed=0):
    q = blind(p); Dd = N.prep(q); space = float(p["rng"]); base = N.FIT_ALL if Dd["isOdd"].any() else N.FIT_CP; fs = sorted(base + [6])
    lb, ub = N.LB[fs], np.minimum(N.UB[fs], 1e3); rng = np.random.default_rng(seed); best = None
    x0s = [np.array([N.PRIOR_MEAN.get(i, 0.) for i in fs])] + [lb + rng.random(len(fs))*(ub - lb) for _ in range(starts)]
    for x0 in x0s:
        x0 = np.clip(x0, lb + 1e-6, ub - 1e-6)
        r = minimize(lambda x: -H.n21_loglik_discrete(x, fs, Dd, space).sum(), x0, method="L-BFGS-B", bounds=list(zip(lb, ub)), options=dict(maxiter=2000))
        if best is None or r.fun < best.fun: best = r
    n = len(Dd["UP"]); return dict(bic=float(2*best.fun + len(fs)*math.log(n)), k=len(fs), noise_scale=float(math.exp(best.x[fs.index(6)])), s0=float(p["rng"])/20.)

# --- behavior (own-knob simulation, common random numbers; template = en122.sim with en=False) ---
def copier(p):                               # D128 fixed rule
    d, y = p["d"], p["y"]; m = np.abs(d) > 1e-9; r = y[m]/d[m]; return bool(np.mean((r >= .9) & (r <= 1.1)) > .4)
def behav(d, y):
    """(1) full-jump share: P(.9 <= y/d <= 1.1 | |d| > 1 noise unit is not required; all d != 0); (2) zero share."""
    m = np.abs(d) > 1e-9; r = y[m]/d[m]; return float(np.mean((r >= .9) & (r <= 1.1))), float(np.mean(y == 0))
def sim(p, kn, rng, reps=20):
    a = kn["a"]; k = kn.get("k", 1.); sh, qt, r = _learn(p, a, k); d = p["d"]; n = len(d); w = H.Cm.wr_(p); D_ = qt*r; at = H.G.rate(a, qt, r, "GD")
    S = []; Pr = []
    for _ in range(reps):
        e1 = rng.normal(0, 1, n); e2 = rng.normal(0, 1, n); u1 = rng.random(n); u2 = rng.random(n); e3 = rng.normal(0, 1, n); y = np.zeros(n)
        for t in range(n):
            dt = d[t] + e1[t]*kn["floor"]*sh[t]; u = at[t]*dt
            ym = 0. if abs(u)/sh[t] < kn["th"] else u + e2[t]*np.sqrt((kn["c"]*u)**2 + p["z0"]**2)
            yt = d[t] + e3[t]*kn["floor"]*sh[t] if u1[t] < D_[t] else ym
            y[t] = 0. if u2[t] < kn["pi0"] else float(w(yt))
        S.append(behav(d, y)); Pr.append(H.W.profile4(d, y, p["sig"], p["ctx"]))
    return np.nanmean(S, 0), np.nanmean(Pr, 0)
