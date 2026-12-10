"""D134c (exploratory, small): the gate variants WITH HARE's commit share, so the only remaining difference from HARE v2 is
graded change probability vs a hard 0/1 gate. Same as sg134 SGA / SGN, except D = q*g instead of g, where q is HARE's commit share,
learned exactly as in HARE (learn_k, D130) but credited by the gate g instead of the graded change belief:
  commit-share update after trial t uses weight g_t and the next-trial gain; q_t = (c1 + 1)/(c2 + 2).
Reset probability D = q*g; rate a + (1 - a)*D; noise-learner weight 1 - g. 6 knobs (ln n charged), as in sg134."""
import sys, math, numpy as np
B = "/home/apollo/biological computing/r110run/bc"
sys.path.insert(0, f"{B}/d134"); import sg134 as S
H = S.H; N_ = S.N_; W = S.M6.W
GRID = dict(SGAq=S.AG, SGNq=S.KG)
def learn_sgq(p, a, mode, thr):
    d, n = p["d"], len(p["d"]); sh = np.empty(n); g = np.zeros(n); qt = np.empty(n); Nz = N_.Noise(); sbar = None
    wr = W.F5.wrap if p["circ"] else (lambda z: z); prev = None; cq = [0., 0.]
    for t in range(n):
        if prev is not None: W.fade_add(cq, prev[0], prev[1])
        qt[t] = W.frac(cq); e = abs(float(d[t]))
        if mode == "SGAq": gt = (sbar is not None) and (e > thr*sbar)
        else: gt = Nz.ready() and (e/math.sqrt(Nz.A/Nz.B) > thr)
        g[t] = float(gt); sh[t] = Nz.sh(a) if Nz.ready() else np.nan
        prev = (g[t], (float(abs(wr(p["rel"][t] - a*d[t]))) - p["n_new"][t])/sh[t]) if (p["hasnext"][t] and np.isfinite(sh[t])) else None
        if mode == "SGAq": sbar = None if gt else (e if sbar is None else sbar + (e - sbar)/S.TAU)
        Nz.update(d[t], 1. - g[t])
    f = np.where(np.isfinite(sh))[0]
    if len(f): sh[:f[0]] = sh[f[0]]
    else: sh[:] = max(float(np.std(d)), 1e-3)
    return sh, qt, g
def fit_sgq(p, mode):
    fits = []
    for thr in GRID[mode]:
        def gen():
            for a in H.A:
                sh, qt, g = learn_sgq(p, a, mode, thr); at = np.minimum(a + (1 - a)*qt*g, .999)
                for c in H.CG: yield dict(a=float(a), c=c), H.lik_hare(p, sh, qt, g, at, c)
        f = H._best(p, gen(), 5); f["thr"] = thr; fits.append(f)
    j = int(np.argmin([f["bic"] for f in fits])); best = dict(fits[j]); n = len(p["y"])
    return dict(bic=float(best["bic"] + math.log(n)), thr=float(best["thr"]))
