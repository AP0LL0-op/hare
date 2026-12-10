"""D134b (exploratory): a NOISY version of the SIAS-style adaptive gate (sg134.SGA). In SIAS the surprise signal comes from noisy circuit
activity and switching is noise-driven, so seen from behavior the switch probability rises smoothly with the error. Here:
  g_t = Phi((|d_t| - alpha*Sbar) / (w*Sbar))      (probability of a switch / reset)
used exactly where sg134 uses the 0/1 gate: reset-branch probability g, rate a + (1 - a)*g, noise-learner weight 1 - g.
Sbar: running mean of |d| since the last switch (time constant 5), weighted by the switch probability:
  count <- (1 - g)*count;  Sbar <- Sbar + (|d| - Sbar)/min(5, count + 1);  count <- count + 1      (no gate on the first trial)
Knobs: HARE's 5 + alpha + w = 7, so 2*ln n is charged (one more than HARE v2's 6 knobs)."""
import sys, math, numpy as np
from scipy.stats import norm
B = "/home/apollo/biological computing/r110run/bc"
sys.path.insert(0, f"{B}/d134"); import sg134 as S
H = S.H; N_ = S.N_
AG = S.AG; WG = (.25, .5, 1., 2., 4.)
def learn_sgs(p, a, alpha, w):
    d, n = p["d"], len(p["d"]); sh = np.empty(n); g = np.zeros(n); Nz = N_.Noise(); sbar = None; cnt = 0.
    for t in range(n):
        e = abs(float(d[t]))
        g[t] = 0. if sbar is None else float(norm.cdf((e - alpha*sbar)/max(w*sbar, 1e-9)))
        sh[t] = Nz.sh(a) if Nz.ready() else np.nan
        cnt = (1. - g[t])*cnt
        sbar = e if sbar is None else sbar + (e - sbar)/min(S.TAU, cnt + 1.)
        cnt += 1.; Nz.update(d[t], 1. - g[t])
    f = np.where(np.isfinite(sh))[0]
    if len(f): sh[:f[0]] = sh[f[0]]
    else: sh[:] = max(float(np.std(d)), 1e-3)
    return sh, g
def fit_sgs(p):
    one = np.ones(len(p["d"])); fits = []
    for alpha in AG:
        for w in WG:
            def gen():
                for a in H.A:
                    sh, g = learn_sgs(p, a, alpha, w); at = np.minimum(a + (1 - a)*g, .999)
                    for c in H.CG: yield dict(a=float(a), c=c), H.lik_hare(p, sh, one, g, at, c)
            f = H._best(p, gen(), 5); f["alpha"] = alpha; f["w"] = w; fits.append(f)
    j = int(np.argmin([f["bic"] for f in fits])); best = dict(fits[j]); n = len(p["y"])
    sh, g = learn_sgs(p, best["a"], best["alpha"], best["w"])
    return dict(bic=float(best["bic"] + 2*math.log(n)), alpha=float(best["alpha"]), w=float(best["w"]), mean_g=float(np.mean(g)))
