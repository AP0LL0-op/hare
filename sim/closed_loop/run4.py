"""M1d: global tuning on the 7 training worlds, frozen knobs, scored on new worlds N1-N5 (plan: claude/m1d-plan.md)."""
import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sim1 import world, run_rbo, run_delta, score, R
from agent3 import run_bocpd, world_regime
from agent4 import run_hare_v, world_new

TRAIN = [("cp", 10., .05), ("cp", 10., .15), ("cp", 25., .05), ("cp", 25., .15), ("noise_switch", 15., .1), ("mixed", 15., .05), ("regime", 15., None)]
def tr_sessions(ci, kind, sig, h):
    return [world_regime(400, np.random.default_rng(1000 + 100 * ci + i)) if kind == "regime" else world(kind, 400, np.random.default_rng(1000 + 100 * ci + i), sig, h) for i in range(15)]
TR = [tr_sessions(ci, *c) for ci, c in enumerate(TRAIN)]
TE = {w: [world_new(w, 400, np.random.default_rng(90000 + 1000 * j + i)) for i in range(40)] for j, w in enumerate(("N1", "N2", "N3", "N4", "N5"))}
def ms(f, S): return np.mean([score(f(s), s[1], s[2]) for s in S], 0)
def train_mean(f): return float(np.mean([ms(f, S)[0] for S in TR]))

# leak tests
x = TE["N5"][0][0]; y = x.copy(); y[200] += 99
for nm, f in [("V0", lambda z: run_hare_v(z, .05, 1., "V0")), ("V2", lambda z: run_hare_v(z, .05, 1., "V2")), ("BOCPD", lambda z: run_bocpd(z, h=.02))]:
    assert f(x)[200] == f(y)[200], nm + " leaks"

AK = [(a, k) for a in (0., .02, .05, .1) for k in (.8, 1., 1.3)]
best = {}
for v in ("V0", "V1", "V2"):
    best[v] = min(AK, key=lambda ak: train_mean(lambda s: run_hare_v(s[0], ak[0], ak[1], v))); print(v, "global a,k =", best[v], flush=True)
G = [(h, b) for h in (.01, .02, .05, .1) for b in ((R / 60.) ** 2, (R / 20.) ** 2)]
bo = min(G, key=lambda g: train_mean(lambda s: run_bocpd(s[0], h=g[0], b0=g[1]))); print("BOCPD global h, b0sd =", bo[0], round(bo[1] ** .5, 1), flush=True)
al = min((.1, .2, .3, .4, .5, .6, .7, .8, .9), key=lambda a_: train_mean(lambda s: run_delta(s[0], a_))); print("delta global alpha =", al, flush=True)

learners = {
    "HARE_V0": lambda s: run_hare_v(s[0], *best["V0"], "V0"),
    "HARE_V1": lambda s: run_hare_v(s[0], *best["V1"], "V1"),
    "HARE_V2": lambda s: run_hare_v(s[0], *best["V2"], "V2"),
    "BOCPD": lambda s: run_bocpd(s[0], h=bo[0], b0=bo[1]),
    "RBO_blind": lambda s: run_rbo(s[0], np.full(400, R / 20.), .1),
    "delta": lambda s: run_delta(s[0], al),
}
out = {}
for w, S in TE.items():
    out[w] = {nm: [round(float(v), 2) for v in ms(f, S)] for nm, f in learners.items()}
out["N5"]["RBO_told_ceiling"] = [round(float(v), 2) for v in ms(lambda s: run_rbo(s[0], s[3], .08), TE["N5"])]
print("\nTEST (all / after-change 1-5 / stable >20)")
for w, res in out.items():
    print(w)
    for nm, r in res.items(): print(f"   {nm:18s} {r}")
mean = {nm: round(float(np.mean([out[w][nm][0] for w in TE])), 3) for nm in learners}
print("\nmean overall MAE across N1-N5:", mean)
json.dump(dict(knobs=dict(hare=best, bocpd=[bo[0], bo[1] ** .5], delta=al), test=out, mean=mean), open("results4.json", "w"), indent=1)
