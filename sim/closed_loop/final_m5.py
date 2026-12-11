"""M5 FINAL-4: run ONCE. Frozen: claude/m5b-plan-freeze.md (W1-W8, seeds 990000+, 60 x 400)."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim1 import R, run_rbo, run_delta, score
from agent3 import run_bocpd
from agent14 import run_bank_local
from agent15 import run_bank_neural
from agent16 import run_bank_spiking
from dev_bench import calm, leak
SP = lambda x: run_bank_spiking(x, Ns=300., nu0=5., hs=.5, alpha=.5); assert leak(SP)
KW = dict(K=5, nu0=10., outlier=False, hs=.7, beta=1., T=.3)
def ww(kind, n, rng):
    mu = np.empty(n); x = np.empty(n); cp = np.zeros(n, bool); s = np.empty(n); m = rng.uniform(0, R); cp[0] = True
    for t in range(n):
        sig, h, out, lap, drift = 22., .05, False, False, 0.
        if kind == "W2": sig, h = 50., .06
        if kind == "W3": sig, h = (8. if (t // 90) % 2 == 0 else 32.), .07
        if kind == "W4": sig, h, out = 18., .04, rng.random() < .12
        if kind == "W5": sig, h, drift = 12., .03, 2.5
        if kind == "W6": sig, h = 30., .1
        if kind == "W7": sig, h, lap = 15., .05, True
        if kind == "W8": sig, h = 20., (.02 if (t // 100) % 2 == 0 else .15)
        if t > 0:
            if rng.random() < h: m = rng.uniform(0, R); cp[t] = True
            elif drift: m = float(np.clip(m + rng.normal(0, drift), 0, R))
        mu[t] = m; s[t] = sig * (np.sqrt(2.) if lap else 1.)
        x[t] = rng.uniform(0, R) if out else float(np.clip(m + (rng.laplace(0, sig) if lap else rng.normal(0, sig)), 0, R))
    return x, mu, cp, s
K = [f"W{i}" for i in range(1, 9)]; HT = dict(W1=.05, W2=.06, W3=.07, W4=.04, W5=.03, W6=.1, W7=.05, W8=.085)
FIN = {k: [ww(k, 400, np.random.default_rng(990000 + 1000 * j + i)) for i in range(60)] for j, k in enumerate(K)}
L = {"HARE spiking bank (B1)": lambda s: SP(s[0]),
     "HARE neural-arith bank (A)": lambda s: run_bank_neural(s[0], lik="gauss", hazard="leaky", htau=300., **KW),
     "HARE local bank (M4)": lambda s: run_bank_local(s[0], **KW),
     "BOCPD (strong dev tuning)": lambda s: run_bocpd(s[0], h=.02, a0=20., b0=8000.), "RBO blind": lambda s: run_rbo(s[0], np.full(400, 15.), .1),
     "delta .3": lambda s: run_delta(s[0], .3), "RBO told (approx ceiling)": None}
res = {}; SESS = {}
for nm, f in L.items():
    per = {}; SESS[nm] = []
    for k in K:
        P = [run_rbo(s[0], s[3], HT[k]) if f is None else f(s) for s in FIN[k]]
        e = [score(p, s[1], s[2])[0] for p, s in zip(P, FIN[k])]; SESS[nm] += e
        per[k] = dict(mae=float(np.mean(e)), calm=float(np.nanmean([calm(p, s[1], s[2]) for p, s in zip(P, FIN[k])])))
    res[nm] = dict(per=per, mean=float(np.mean([per[k]["mae"] for k in K])), calm=float(np.nanmean([per[k]["calm"] for k in K])))
    print(f"{nm:28s} mean {res[nm]['mean']:.3f} calm {res[nm]['calm']:.3f} | " + " ".join(f"{k}:{per[k]['mae']:.2f}" for k in K), flush=True)
h, b = res["HARE spiking bank (B1)"], res["BOCPD (strong dev tuning)"]
wins = [k for k in K if h["per"][k]["mae"] < b["per"][k]["mae"]]
nonor = {n: r["mean"] for n, r in res.items() if n in ("HARE spiking bank (B1)", "BOCPD (strong dev tuning)", "RBO blind", "delta .3")}; top = min(nonor, key=nonor.get)
on = top.startswith("HARE") and len(wins) >= 5
d = np.array(SESS["HARE spiking bank (B1)"]) - np.array(SESS["BOCPD (strong dev tuning)"]); rng = np.random.default_rng(1)
ci = np.percentile([rng.choice(d, len(d)).mean() for _ in range(5000)], [2.5, 97.5])
dm = np.array(SESS["HARE spiking bank (B1)"]) - np.array(SESS["HARE local bank (M4)"])
print("spiking beats BOCPD in", len(wins), "/8:", wins, "| lowest non-oracle (excl. other HARE versions):", top, "| ON TOP:", on)
print("spiking - BOCPD per session: %.3f, 95%% CI [%.3f, %.3f], better in %d/480" % (d.mean(), *ci, (d < 0).sum()))
print("spiking - M4 per session (cost of spikes): %.3f" % dm.mean())
res["_summary"] = dict(wins=wins, top=top, on_top=on, diff=float(d.mean()), ci=list(ci), better=int((d < 0).sum()), spiking_minus_m4=float(dm.mean()))
json.dump(res, open("results/final_m5.json", "w"), indent=1)
