"""D134 (exploratory, Dec 9 2026): HARE's graded change probability vs a SIAS-style hard surprise gate (He, Scott, Frank, Calderon & Nassar,
bioRxiv 10.1101/2025.03.13.643078, v3 Jul 2026, eqs. 2-3 and 5). Their circuit code is not public, so this tests their GATING RULE inside HARE,
not their model. Everything else in HARE is unchanged (noise learner, graded rate, hold, scatter, perception noise, lapse, harmonized scoring).
The change signal D (HARE: D = q*r, a graded probability) is replaced by a 0/1 gate g, used everywhere D or the change belief was used:
  rate a_t = a + (1 - a)*g (.999 when the gate fires), reset branch probability = g, noise-learner weight = 1 - g.
Gate variants (one threshold knob each, so every variant has 6 per-person knobs like HARE v2; + ln n charged as in D130/R133):
  SGF  fixed threshold on the raw error, no noise knowledge (their fitted, fixed-S0 model): g = |d| > T*range
  SGA  adaptive threshold (their eq. 5): g = |d| > alpha*Sbar, Sbar = EMA (time constant 5 trials, their adaptive setting) of |d| within the
       current inferred state; the EMA restarts after the gate fires (a new state); no gate on the first trial of a state
  SGN  bridge: hard gate on HARE's own learned noise, g = |d|/sqrt(S) > kappa (isolates hard gate vs graded probability)"""
import sys, math, numpy as np
B = "/home/apollo/biological computing/r110run/bc"
sys.path.insert(0, f"{B}/r133")
import hare6_133 as M6
H = M6.H; N_ = M6.N_
TG = (.03, .05, .07, .1, .13, .17, .22, .3)          # SGF: threshold as a fraction of the outcome range
AG = (1.25, 1.5, 1.75, 2., 2.5, 3., 4., 5.)          # SGA: alpha (their default 2.5)
KG = (1.5, 2., 2.5, 3., 3.5, 4., 5., 6.)             # SGN: kappa in learned-noise SDs
GRID = dict(SGF=TG, SGA=AG, SGN=KG)
TAU = 5.

def learn_sg(p, a, mode, thr):
    d, n = p["d"], len(p["d"]); sh = np.empty(n); g = np.zeros(n); Nz = N_.Noise(); sbar = None; rng = float(p["rng"])
    for t in range(n):
        e = abs(float(d[t]))
        if mode == "SGF": gt = e > thr*rng
        elif mode == "SGA":
            gt = (sbar is not None) and (e > thr*sbar)
        else:
            gt = Nz.ready() and (e/math.sqrt(Nz.A/Nz.B) > thr)
        g[t] = float(gt); sh[t] = Nz.sh(a) if Nz.ready() else np.nan
        if mode == "SGA":
            sbar = None if gt else (e if sbar is None else sbar + (e - sbar)/TAU)
        Nz.update(d[t], 1. - g[t])
    f = np.where(np.isfinite(sh))[0]
    if len(f): sh[:f[0]] = sh[f[0]]
    else: sh[:] = max(float(np.std(d)), 1e-3)
    return sh, g

def fit_sg(p, mode):
    one = np.ones(len(p["d"])); fits = []
    for thr in GRID[mode]:
        def gen():
            for a in H.A:
                sh, g = learn_sg(p, a, mode, thr); at = np.minimum(a + (1 - a)*g, .999)
                for c in H.CG: yield dict(a=float(a), c=c), H.lik_hare(p, sh, one, g, at, c)
        f = H._best(p, gen(), 5); f["thr"] = thr; fits.append(f)
    j = int(np.argmin([f["bic"] for f in fits])); best = dict(fits[j]); n = len(p["y"])
    return dict(bic=float(best["bic"] + math.log(n)), thr=float(best["thr"]), knobs=best, by_thr=[float(f["bic"]) for f in fits],
                gate_rate=float(np.mean(learn_sg(p, best["a"], mode, best["thr"])[1])))
