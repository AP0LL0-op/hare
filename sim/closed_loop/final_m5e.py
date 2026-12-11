"""M5 FINAL-6: run ONCE. Frozen: claude/m5e-plan-freeze.md (U1-U8, seeds 997000+, 60 x 400)."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim1 import R, run_rbo, run_delta, score
from agent3 import run_bocpd
from agent14 import run_bank_local
from agent16 import run_bank_spiking
from agent18 import run_bank1
from dev_bench import calm, leak
B13 = lambda x: run_bank1(x, inp="spikes", lik="bump", post="spikes"); assert leak(B13)
KW = dict(K=5, nu0=10., outlier=False, hs=.7, beta=1., T=.3)
def uw(kind, n, rng):
    mu = np.empty(n); x = np.empty(n); cp = np.zeros(n, bool); s = np.empty(n); m = rng.uniform(0, R); cp[0] = True
    for t in range(n):
        sig, h, out, lap, drift = 12., .06, False, False, 0.
        if kind == "U2": sig, h = 38., .04
        if kind == "U3": sig, h = (15. if (t // 100) % 2 == 0 else 50.), .05
        if kind == "U4": sig, h, out = 25., .06, rng.random() < .08
        if kind == "U5": sig, h, drift = 18., .02, 2.
        if kind == "U6": sig, h = 20., .14
        if kind == "U7": sig, h, lap = 18., .04, True
        if kind == "U8": sig, h = 30., (.03 if (t // 120) % 2 == 0 else .12)
        if t > 0:
            if rng.random() < h: m = rng.uniform(0, R); cp[t] = True
            elif drift: m = float(np.clip(m + rng.normal(0, drift), 0, R))
        mu[t] = m; s[t] = sig * (np.sqrt(2.) if lap else 1.)
        x[t] = rng.uniform(0, R) if out else float(np.clip(m + (rng.laplace(0, sig) if lap else rng.normal(0, sig)), 0, R))
    return x, mu, cp, s
K = [f"U{i}" for i in range(1, 9)]; HT = dict(U1=.06, U2=.04, U3=.05, U4=.06, U5=.02, U6=.14, U7=.04, U8=.075)
FIN = {k: [uw(k, 400, np.random.default_rng(997000 + 1000 * j + i)) for i in range(60)] for j, k in enumerate(K)}
L = {"HARE spiking B1.3": lambda s: B13(s[0]), "HARE rate bank (same code)": lambda s: run_bank1(s[0]),
     "HARE spiking B1.2": lambda s: run_bank_spiking(s[0], Ns=300., alpha=.5, nu0=5., hs=.5, htau=300., recruit="weight"),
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
h, b = res["HARE spiking B1.3"], res["BOCPD (strong dev tuning)"]
wins = [k for k in K if h["per"][k]["mae"] < b["per"][k]["mae"]]
nonor = {n: res[n]["mean"] for n in ("HARE spiking B1.3", "BOCPD (strong dev tuning)", "RBO blind", "delta .3")}; top = min(nonor, key=nonor.get)
on = top.startswith("HARE") and len(wins) >= 5
d = np.array(SESS["HARE spiking B1.3"]) - np.array(SESS["BOCPD (strong dev tuning)"]); rng = np.random.default_rng(1)
ci = np.percentile([rng.choice(d, len(d)).mean() for _ in range(5000)], [2.5, 97.5])
dr = np.array(SESS["HARE spiking B1.3"]) - np.array(SESS["HARE rate bank (same code)"])
cir = np.percentile([rng.choice(dr, len(dr)).mean() for _ in range(5000)], [2.5, 97.5])
print("B1.3 beats BOCPD in", len(wins), "/8:", wins, "| lowest:", top, "| ON TOP:", on)
print("B1.3 - BOCPD per session: %.3f, 95%% CI [%.3f, %.3f], better in %d/480" % (d.mean(), *ci, (d < 0).sum()))
print("B1.3 - rate bank (cost of spikes): %.3f, 95%% CI [%.3f, %.3f]" % (dr.mean(), *cir))
res["_summary"] = dict(wins=wins, top=top, on_top=on, diff=float(d.mean()), ci=list(ci), better=int((d < 0).sum()), minus_rate=float(dr.mean()), ci_rate=list(cir))
json.dump(res, open("results/final_m5e.json", "w"), indent=1)
