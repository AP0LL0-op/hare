"""M2 FINAL: run ONCE. Frozen version from claude/m2-dev-choice.md. Worlds from claude/m2-plan.md."""
import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sim1 import R, run_rbo, run_delta, score
from agent3 import run_bocpd
from agent10 import run_hare_u
from agent11 import run_hare2
from dev_bench import bocpd_dev, calm, leak
def mix(x, rate=.2):
    p1 = run_hare_u(x, .1, 1., unc="bg", meta=True, mc=1., eta_max=.1, adapt=True, eta_a=.02); p2 = run_hare2(x, .1, 1.3)
    P = np.empty(len(x)); e1 = e2 = 1.
    for t in range(len(x)):
        w = e2 / (e1 + e2); P[t] = w * p1[t] + (1 - w) * p2[t]
        e1 += rate * (abs(x[t] - p1[t]) - e1); e2 += rate * (abs(x[t] - p2[t]) - e2)
    return P
assert leak(mix)
def z(kind, n, rng):
    mu = np.empty(n); x = np.empty(n); cp = np.zeros(n, bool); s = np.empty(n); m = rng.uniform(0, R); cp[0] = True
    for t in range(n):
        sig, h, out, tn, drift = 15., .05, False, False, 0.
        if kind == "Z2": sig, h = 35., .1
        if kind == "Z3": sig, h = (7. if (t // 100) % 2 == 0 else 28.), .06
        if kind == "Z4":
            clean = (t // 90) % 2 == 0; sig = 25.; h = .1 if clean else .02; out = (not clean) and rng.random() < .2
        if kind == "Z5": sig, h, drift = 12., .03, 2.
        if kind == "Z6": sig, h = 45., .03
        if kind == "Z7": sig, h, tn = 15., .08, True
        if kind == "Z8": sig, h = 30. + (8. - 30.) * t / (n - 1), .05
        if t > 0:
            if rng.random() < h: m = rng.uniform(0, R); cp[t] = True
            elif drift: m = float(np.clip(m + rng.normal(0, drift), 0, R))
        mu[t] = m; s[t] = sig
        x[t] = rng.uniform(0, R) if out else float(np.clip(m + sig * (rng.standard_t(3) if tn else rng.normal()), 0, R))
    return x, mu, cp, s
K = [f"Z{i}" for i in range(1, 9)]
FIN = {k: [z(k, 400, np.random.default_rng(900000 + 1000 * j + i)) for i in range(60)] for j, k in enumerate(K)}
bo = bocpd_dev()["knobs"]
L = {"HARE (agent, 2-module)": mix, "BOCPD (dev-tuned)": lambda x: run_bocpd(x, h=bo[0], b0=bo[1]),
     "RBO blind": lambda x: run_rbo(x, np.full(len(x), 15.), .1), "delta .3": lambda x: run_delta(x, .3),
     "RBO told (ceiling)": None}
res = {}
for nm, f in L.items():
    per = {}
    for k in K:
        S = FIN[k]
        if f is None: P = [run_rbo(s[0], s[3], {"Z1": .05, "Z2": .1, "Z3": .06, "Z4": .06, "Z5": .03, "Z6": .03, "Z7": .08, "Z8": .05}[k]) for s in S]
        else: P = [f(s[0]) for s in S]
        per[k] = dict(mae=float(np.mean([score(p, s[1], s[2])[0] for p, s in zip(P, S)])), calm=float(np.nanmean([calm(p, s[1], s[2]) for p, s in zip(P, S)])))
    res[nm] = dict(per=per, mean=float(np.mean([per[k]["mae"] for k in K])), calm=float(np.nanmean([per[k]["calm"] for k in K])))
    print(f"{nm:24s} mean {res[nm]['mean']:.3f} calm {res[nm]['calm']:.3f} | " + " ".join(f"{k}:{per[k]['mae']:.2f}" for k in K), flush=True)
h, b = res["HARE (agent, 2-module)"], res["BOCPD (dev-tuned)"]
wins = [k for k in K if h["per"][k]["mae"] < b["per"][k]["mae"]]
nonor = {n: r["mean"] for n, r in res.items() if "told" not in n}
top = min(nonor, key=nonor.get)
print("HARE beats BOCPD in", len(wins), "/8:", wins); print("lowest non-oracle mean:", top)
print("ON TOP (pre-set criterion):", top.startswith("HARE") and len(wins) >= 5)
res["_summary"] = dict(wins=wins, top=top, on_top=top.startswith("HARE") and len(wins) >= 5, bocpd_knobs=bo)
json.dump(res, open("final_m2.json", "w"), indent=1)
