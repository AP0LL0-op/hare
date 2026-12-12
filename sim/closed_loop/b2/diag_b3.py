"""B3 diag: log-likelihood of the next outcome under the learned field vs B2.1's set bump, by unit age c (live units, true-segment unit only)."""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent20 import run_bank3
from dev_bench import DEV
from sim1 import R
B21 = dict(mode=1, G=.5, I0=.5, J_IE=12., J_EI=128., sd_ge=.3, t_ref=2., ne=50, ni=20, Tw=200., I0_i=0.)
cg = np.linspace(0, R, 100); D2 = (cg[:, None] - cg[None, :]) ** 2
def spread(p, k2):
    Km = np.exp(-.5 * D2 / k2); Km /= Km.sum(0, keepdims=True); d = Km @ p; return d / d.sum()
prof = lambda mu, sd: (lambda p: p / p.sum())(np.exp(-.5 * ((cg - mu) / sd) ** 2))
for nm, kw in [("B a2 .5", dict(a2=.5)), ("R b2 1", dict(a1=0., a2=0., read=(0., 1.)))]:
    rows = []
    for j in (0, 3, 9, 14, 22):
        for i in range(2):
            x = DEV[j][i][0]; lg = []; run_bank3(x, lif=B21, log=lg, **kw)
            for d in lg[1:]:
                t = d['t']; ib = int(np.argmin(np.abs(cg - x[t])))
                k = int(np.argmax(np.where(d['live'], d['sh'][:5], -1)));  # most believed unit
                c = None
                S = None
                b = prof(d['m'][k], np.sqrt(d['v'][k]))
                Qe = d['Q'][k] if 'read' not in kw else spread(d['Q'][k], kw['read'][1] * 2 * (d['v'][k] / 2))  # approx S/c via v/2
                rows.append((np.log(max(Qe[ib], 1e-12)) - np.log(b[ib]), d['v'][k]))
    r = np.array(rows); print(nm, "mean loglik(learned) - loglik(set bump) at the outcome: %.3f; median %.3f; 10th pct %.3f" % (r[:, 0].mean(), np.median(r[:, 0]), np.percentile(r[:, 0], 10)))
