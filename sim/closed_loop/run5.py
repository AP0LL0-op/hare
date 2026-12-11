"""M1e: frozen M1d knobs, far-from-guess noise worlds (plan: claude/m1e-plan.md)."""
import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sim1 import run_rbo, run_delta, score, R
from agent3 import run_bocpd
from agent4 import run_hare_v
def wf(n, rng, sig, h, switch=False):
    mu = np.empty(n); x = np.empty(n); cp = np.zeros(n, bool); s = np.empty(n); m = rng.uniform(0, R); cp[0] = True
    for t in range(n):
        s[t] = (5. if (t // 200) % 2 == 0 else 40.) if switch else sig
        if t > 0 and rng.random() < h: m = rng.uniform(0, R); cp[t] = True
        mu[t] = m; x[t] = float(np.clip(rng.normal(m, s[t]), 0, R))
    return x, mu, cp, s
W = {"F1_s5_h.05": (5., .05, False), "F2_s5_h.15": (5., .15, False), "F3_s40_h.05": (40., .05, False), "F4_s40_h.15": (40., .15, False), "F5_switch5-40_h.08": (None, .08, True)}
TE = {w: [wf(400, np.random.default_rng(120000 + 1000 * j + i), *p) for i in range(40)] for j, (w, p) in enumerate(W.items())}
ms = lambda f, S: np.mean([score(f(s), s[1], s[2]) for s in S], 0)
x = TE["F3_s40_h.05"][0][0]; y = x.copy(); y[200] += 99
for nm, f in [("HARE", lambda z: run_hare_v(z, 0., 1., "V0")), ("BOCPD", lambda z: run_bocpd(z, h=.02, b0=25.))]:
    assert f(x)[200] == f(y)[200], nm + " leaks"
L = {"HARE_V0": lambda s: run_hare_v(s[0], 0., 1., "V0"), "BOCPD": lambda s: run_bocpd(s[0], h=.02, b0=25.),
     "RBO_blind": lambda s: run_rbo(s[0], np.full(400, 15.), .1), "delta": lambda s: run_delta(s[0], .7)}
out = {}
for w, S in TE.items():
    out[w] = {nm: [round(float(v), 2) for v in ms(f, S)] for nm, f in L.items()}
    out[w]["RBO_told_ceiling"] = [round(float(v), 2) for v in ms(lambda s, h=W[w][1]: run_rbo(s[0], s[3], h), S)]
    print(w); [print(f"   {nm:18s} {r}") for nm, r in out[w].items()]
mean = {nm: round(float(np.mean([out[w][nm][0] for w in TE])), 3) for nm in list(L) + ["RBO_told_ceiling"]}
print("\nmean overall MAE:", mean)
json.dump(dict(test=out, mean=mean), open("results5.json", "w"), indent=1)
