"""M3 FINAL-2: run ONCE. Frozen version: claude/m3-freeze.md. Worlds: claude/m3-research.md (Y1-Y8, seeds 950000+, 60 x 400)."""
import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sim1 import R, run_rbo, run_delta, score
from agent3 import run_bocpd
from agent13 import run_bank
from dev_bench import calm, leak
HB = lambda x: run_bank(x, K=5, nu0=10., outlier=False, hs=.7)
assert leak(HB)
def y(kind, n, rng):
    mu = np.empty(n); x = np.empty(n); cp = np.zeros(n, bool); s = np.empty(n); m = rng.uniform(0, R); cp[0] = True
    for t in range(n):
        sig, h, out, lap, drift = 20., .04, False, False, 0.
        if kind == "Y2": sig, h = 30., .12
        if kind == "Y3": sig, h = (10. if (t // 80) % 2 == 0 else 40.), .05
        if kind == "Y4": sig, h, out = 15., .06, rng.random() < .1
        if kind == "Y5": sig, h, drift = 10., .02, 3.
        if kind == "Y6": sig, h = 55., .05
        if kind == "Y7": sig, h, lap = 12., .07, True
        if kind == "Y8": sig, h = 10. + 25. * t / (n - 1), .04
        if t > 0:
            if rng.random() < h: m = rng.uniform(0, R); cp[t] = True
            elif drift: m = float(np.clip(m + rng.normal(0, drift), 0, R))
        mu[t] = m; s[t] = sig * (np.sqrt(2) if lap else 1.)         # Laplace(scale b) has SD b*sqrt2 (for the told observer)
        x[t] = rng.uniform(0, R) if out else float(np.clip(m + (rng.laplace(0, sig) if lap else rng.normal(0, sig)), 0, R))
    return x, mu, cp, s
K = [f"Y{i}" for i in range(1, 9)]; HT = dict(Y1=.04, Y2=.12, Y3=.05, Y4=.06, Y5=.02, Y6=.05, Y7=.07, Y8=.04)
FIN = {k: [y(k, 400, np.random.default_rng(950000 + 1000 * j + i)) for i in range(60)] for j, k in enumerate(K)}
L = {"HARE bank (K5)": lambda s: HB(s[0]), "BOCPD (dev-tuned, strong)": lambda s: run_bocpd(s[0], h=.02, a0=20., b0=20. * 400.),
     "BOCPD (M2 tuning)": lambda s: run_bocpd(s[0], h=.02, b0=15. ** 2), "RBO blind": lambda s: run_rbo(s[0], np.full(400, 15.), .1),
     "delta .3": lambda s: run_delta(s[0], .3), "RBO told (ceiling)": None}
res = {}
for nm, f in L.items():
    per = {}
    for k in K:
        P = [run_rbo(s[0], s[3], HT[k]) if f is None else f(s) for s in FIN[k]]
        per[k] = dict(mae=float(np.mean([score(p, s[1], s[2])[0] for p, s in zip(P, FIN[k])])), calm=float(np.nanmean([calm(p, s[1], s[2]) for p, s in zip(P, FIN[k])])))
    res[nm] = dict(per=per, mean=float(np.mean([per[k]["mae"] for k in K])), calm=float(np.nanmean([per[k]["calm"] for k in K])))
    print(f"{nm:26s} mean {res[nm]['mean']:.3f} calm {res[nm]['calm']:.3f} | " + " ".join(f"{k}:{per[k]['mae']:.2f}" for k in K), flush=True)
h, b = res["HARE bank (K5)"], res["BOCPD (dev-tuned, strong)"]
wins = [k for k in K if h["per"][k]["mae"] < b["per"][k]["mae"]]
nonor = {n: r["mean"] for n, r in res.items() if "told" not in n}; top = min(nonor, key=nonor.get)
on = top.startswith("HARE") and len(wins) >= 5
print("HARE beats strong BOCPD in", len(wins), "/8:", wins, "| lowest non-oracle:", top, "| ON TOP:", on)
res["_summary"] = dict(wins=wins, top=top, on_top=on); json.dump(res, open("final_m3.json", "w"), indent=1)
