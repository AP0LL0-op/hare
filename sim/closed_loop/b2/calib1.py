"""B2 calibration round 1 (broad): LIF shares vs exact posterior on logged dev trials. Score = mean total variation (TV)."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent19 import run_bank2, LIF0
from dev_bench import DEV
SES = [DEV[j][1][0] for j in (0, 3, 4, 9, 14, 17, 22, 26)]
def evalc(lif):
    tv = []; fc = []; tot = []
    for x in SES:
        lg = []; run_bank2(x, lif=lif, log=lg)
        E = np.array([d['exact'] for d in lg]); L = np.array([d['lif'] for d in lg])
        tv.append(np.abs(E - L).sum(1).mean() / 2); fc.append(np.corrcoef(E[:, -1], L[:, -1])[0, 1]); tot.append(np.mean([d['cnt'].sum() for d in lg]))
    return float(np.mean(tv)), float(np.mean(fc)), float(np.mean(tot))
def ref_poisson(Ns=300., alpha=.5):
    rng = np.random.default_rng(5); tv = []
    for x in SES:
        lg = []; run_bank2(x, log=lg)
        for d in lg:
            e = d['exact']; lv = np.append(d['live'], True); s = rng.poisson(Ns * e); sh = (s + alpha * lv) / (s.sum() + alpha * lv.sum()); tv.append(np.abs(sh - e).sum() / 2)
    return float(np.mean(tv))
if __name__ == "__main__":
    part, nparts = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(100)
    C = [dict(G=rng.choice([.1, .2, .3, .5, .8, 1.2]), sigma=rng.choice([.1, .2, .35, .5]), I0=rng.choice([1., 1.3, 1.6, 2.]),
              J_IE=rng.choice([10., 30., 60., 120.]), J_EI=rng.choice([4., 8., 16.]), ne=int(rng.choice([20, 50])), Tw=rng.choice([60., 100., 200.])) for _ in range(48)]
    C = [{k: (float(v) if k != "ne" else int(v)) for k, v in c.items()} for c in C]
    out = {}
    if part == 0: out["ref_poisson_Ns300"] = ref_poisson(); print("Poisson Ns300 reference TV", out["ref_poisson_Ns300"], flush=True)
    for i in range(part, len(C), nparts):
        r = evalc(C[i]); out[i] = dict(cfg=C[i], tv=r[0], fresh_corr=r[1], spikes=r[2]); print(i, C[i], "TV %.3f fresh r %.2f spikes %.0f" % r, flush=True)
    json.dump(out, open(f"b2/calib1_{part}.json", "w"))
