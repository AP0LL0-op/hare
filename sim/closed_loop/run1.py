"""M1 run: tune free knobs on training sessions, evaluate on separate test sessions."""
import json, sys, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sim1 import *

N_T = 400; N_TRAIN = 15; N_TEST = 40
CONDS = [("cp", 10., .05), ("cp", 10., .15), ("cp", 25., .05), ("cp", 25., .15), ("noise_switch", 15., .1), ("mixed", 15., .05)]
ALPHAS = (.05, .1, .2, .3, .4, .5, .6, .7, .8, .9)
AS = (.1, .2, .3, .45, .6); KS = (.6, .8, 1., 1.3, 1.7)

def sessions(kind, sig, h, seed0, m):
    return [world(kind, N_T, np.random.default_rng(seed0 + i), sig, h) for i in range(m)]

def mean_score(fn, S):
    return np.mean([score(fn(s), s[1], s[2]) for s in S], 0)

out = {}
for ci, (kind, sig, h) in enumerate(CONDS):
    name = f"{kind}_s{int(sig)}_h{h}"
    tr = sessions(kind, sig, h, 1000 + 100 * ci, N_TRAIN); te = sessions(kind, sig, h, 50000 + 1000 * ci, N_TEST)
    # tuning on training sessions (overall MAE)
    best_al = min(ALPHAS, key=lambda al: mean_score(lambda s: run_delta(s[0], al), tr)[0])
    best_ak = min(((a, k) for a in AS for k in KS),
                  key=lambda ak: mean_score(lambda s: run_hare(s[0], ak[0], ak[1], np.random.default_rng(7)), tr)[0])
    best_su = min(((a, k) for a in (.02, .05, .1, .2, .3) for k in KS),
                  key=lambda ak: mean_score(lambda s: run_hare(s[0], ak[0], ak[1], np.random.default_rng(7), su=.5), tr)[0])
    told_h = h
    res = {
        "delta_tuned": mean_score(lambda s: run_delta(s[0], best_al), te),
        "RBO_told": mean_score(lambda s: run_rbo(s[0], s[3], told_h), te),
        "RBO_blind": mean_score(lambda s: run_rbo(s[0], np.full(N_T, R / 20.), .1), te),
        "HARE_default": mean_score(lambda s: run_hare(s[0], .3, 1., np.random.default_rng(11)), te),
        "HARE_tuned": mean_score(lambda s: run_hare(s[0], best_ak[0], best_ak[1], np.random.default_rng(11)), te),
        "HARE_SU_tuned": mean_score(lambda s: run_hare(s[0], best_su[0], best_su[1], np.random.default_rng(11), su=.5), te),
    }
    out[name] = dict(best_alpha=best_al, best_hare=best_ak, best_su=best_su, res={k: [round(float(v), 2) for v in r] for k, r in res.items()})
    print(name, "alpha", best_al, "hare a,k", best_ak, "SU a,k", best_su, flush=True)
    for k_, r in out[name]["res"].items(): print(f"   {k_:13s} all {r[0]:6.2f}  after-change(1-5) {r[1]:6.2f}  stable(>20) {r[2]:6.2f}")
json.dump(out, open("results1.json", "w"), indent=1)
