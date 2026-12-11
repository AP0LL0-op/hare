"""M1f: dev ranking of candidates, then ONE chosen candidate scored on held-out G1-G5 (plan: claude/m1f-plan.md)."""
import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sim1 import world, run_rbo, score, R
from agent3 import run_bocpd, world_regime
from agent4 import run_hare_v, world_new
from agent6 import run_hare_x

def wf(n, rng, sig, h, switch=None, regime=None):
    mu = np.empty(n); x = np.empty(n); cp = np.zeros(n, bool); s = np.empty(n); m = rng.uniform(0, R); cp[0] = True
    for t in range(n):
        s[t] = (switch[0] if (t // switch[2]) % 2 == 0 else switch[1]) if switch else sig
        hh = h; out = False
        if regime:
            clean = (t // regime[0]) % 2 == 0; hh = regime[1] if clean else regime[2]; out = (not clean) and rng.random() < regime[3]
        if t > 0 and rng.random() < hh: m = rng.uniform(0, R); cp[t] = True
        mu[t] = m; x[t] = rng.uniform(0, R) if out else float(np.clip(rng.normal(m, s[t]), 0, R))
    return x, mu, cp, s
ms = lambda f, S: np.mean([score(f(s), s[1], s[2]) for s in S], 0)

# equivalence check: all switches off == V0
x0 = world("cp", 400, np.random.default_rng(5), 10., .1)[0]
assert np.allclose(run_hare_x(x0, .05, 1.), run_hare_v(x0, .05, 1., "V0")), "X-off != V0"

# development worlds (all seen kinds, new seeds 200000+)
gens = [lambda r, c=c: world(c[0], 400, r, c[1], c[2]) for c in [("cp", 10., .05), ("cp", 10., .15), ("cp", 25., .05), ("cp", 25., .15), ("noise_switch", 15., .1), ("mixed", 15., .05)]]
gens += [lambda r: world_regime(400, r)] + [lambda r, w=w: world_new(w, 400, r) for w in ("N1", "N2", "N3", "N4", "N5")]
gens += [lambda r, p=p: wf(400, r, *p) for p in [(5., .05), (5., .15), (40., .05), (40., .15)]] + [lambda r: wf(400, r, None, .08, switch=(5., 40., 200))]
DEV = [[g(np.random.default_rng(200000 + 1000 * j + i)) for i in range(12)] for j, g in enumerate(gens)]
dev_mean = lambda f: float(np.mean([ms(f, S)[0] for S in DEV]))

CANDS = {"V0": {}, "X1": dict(x1=True), "X2": dict(x2=True), "X3": dict(x3=True), "X4": dict(x4=True),
         "X1+X2": dict(x1=True, x2=True), "X1+X4": dict(x1=True, x4=True), "X1+X2+X4": dict(x1=True, x2=True, x4=True),
         "X1+X2+X3+X4": dict(x1=True, x2=True, x3=True, x4=True)}
AK = [(a, k) for a in (0., .02, .05, .1) for k in (.8, 1., 1.3)]
dev = {}
for nm, kw in CANDS.items():
    scores = {ak: dev_mean(lambda s: run_hare_x(s[0], ak[0], ak[1], **kw)) for ak in AK}
    ak = min(scores, key=scores.get); dev[nm] = dict(ak=ak, dev=round(scores[ak], 3)); print(f"{nm:14s} dev {scores[ak]:.3f}  a,k={ak}", flush=True)
chosen = min((c for c in dev if c != "V0"), key=lambda c: dev[c]["dev"]); print("CHOSEN (before test):", chosen, flush=True)

# held-out test
G = {"G1_s20_h.03": lambda r: wf(400, r, 20., .03), "G2_s60_h.1": lambda r: wf(400, r, 60., .1),
     "G3_switch8-30_h.06": lambda r: wf(400, r, None, .06, switch=(8., 30., 150)),
     "G4_regime80_s30": lambda r: wf(400, r, 30., None, regime=(80, .1, .02, .2)), "G5_s12_h.2": lambda r: wf(400, r, 12., .2)}
TE = {w: [g(np.random.default_rng(300000 + 1000 * j + i)) for i in range(40)] for j, (w, g) in enumerate(G.items())}
xx = TE["G2_s60_h.1"][0][0]; yy = xx.copy(); yy[200] += 99
assert run_hare_x(xx, *dev[chosen]["ak"], **CANDS[chosen])[200] == run_hare_x(yy, *dev[chosen]["ak"], **CANDS[chosen])[200], "leak"
L = {"V0": lambda s: run_hare_x(s[0], *dev["V0"]["ak"]), chosen: lambda s: run_hare_x(s[0], *dev[chosen]["ak"], **CANDS[chosen]),
     "BOCPD": lambda s: run_bocpd(s[0], h=.02, b0=25.), "RBO_blind": lambda s: run_rbo(s[0], np.full(400, 15.), .1)}
told = {"G1_s20_h.03": .03, "G2_s60_h.1": .1, "G3_switch8-30_h.06": .06, "G5_s12_h.2": .2}
out = {}
for w, S in TE.items():
    out[w] = {nm: [round(float(v), 2) for v in ms(f, S)] for nm, f in L.items()}
    if w in told: out[w]["RBO_told_ceiling"] = [round(float(v), 2) for v in ms(lambda s, h=told[w]: run_rbo(s[0], s[3], h), S)]
    print(w); [print(f"   {nm:16s} {r}") for nm, r in out[w].items()]
mean = {nm: round(float(np.mean([out[w][nm][0] for w in TE])), 3) for nm in L}
print("\nheld-out mean:", mean)
json.dump(dict(dev=dev, chosen=chosen, test=out, mean=mean), open("results6.json", "w"), indent=1)
