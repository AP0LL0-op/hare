"""M5f FINAL-7: run ONCE. Frozen: docs/closed_loop/m5f-b2-plan-freeze.md (Q1-Q8, seeds 998000+, 60 x 400). Rung B2 (LIF + interneurons)."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim1 import R, run_rbo, run_delta, score
from agent3 import run_bocpd
from agent18 import run_bank1
from agent19 import run_bank2
from dev_bench import calm, leak
B2LIF = dict(G=.45, sigma=.6, I0=5., J_IE=150., J_EI=128., Tw=200., ne=50, ni=20, I0_i=0.)
B2 = lambda x: run_bank2(x, hs=1.0, lif=B2LIF); assert leak(B2)
B13 = lambda x: run_bank1(x, inp="spikes", lik="bump", post="spikes")
def qw(kind, n, rng):
    mu = np.empty(n); x = np.empty(n); cp = np.zeros(n, bool); s = np.empty(n); m = rng.uniform(0, R); cp[0] = True
    for t in range(n):
        sig, h, out, tn, drift = 8., .08, False, False, 0.
        if kind == "Q2": sig, h = 30., .10
        if kind == "Q3": sig, h = 10. + 35. * t / (n - 1), .05
        if kind == "Q4": sig, h, out = 20., .05, rng.random() < .05
        if kind == "Q5": sig, h, drift = 15., .01, 3.
        if kind == "Q6": sig, h = 15., .20
        if kind == "Q7": sig, h, tn = 15., .05, True
        if kind == "Q8": sig, h = 22., (.02 if (t // 100) % 2 == 0 else .15)
        if t > 0:
            if rng.random() < h: m = rng.uniform(0, R); cp[t] = True
            elif drift: m = float(np.clip(m + rng.normal(0, drift), 0, R))
        mu[t] = m; s[t] = sig * (np.sqrt(3.) if tn else 1.)          # t(3) SD = scale * sqrt(3)
        x[t] = rng.uniform(0, R) if out else float(np.clip(m + (sig * rng.standard_t(3) if tn else rng.normal(0, sig)), 0, R))
    return x, mu, cp, s
K = [f"Q{i}" for i in range(1, 9)]; HT = dict(Q1=.08, Q2=.10, Q3=.05, Q4=.05, Q5=.01, Q6=.20, Q7=.05, Q8=.085)
FIN = {k: [qw(k, 400, np.random.default_rng(998000 + 1000 * j + i)) for i in range(60)] for j, k in enumerate(K)}
L = {"HARE B2 (LIF + interneurons)": lambda s: B2(s[0]), "HARE spiking B1.3": lambda s: B13(s[0]),
     "HARE rate bank (agent18 off)": lambda s: run_bank1(s[0]),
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
    print(f"{nm:30s} mean {res[nm]['mean']:.3f} calm {res[nm]['calm']:.3f} | " + " ".join(f"{k}:{per[k]['mae']:.2f}" for k in K), flush=True)
N2, NB = "HARE B2 (LIF + interneurons)", "BOCPD (strong dev tuning)"
h, b = res[N2], res[NB]; wins = [k for k in K if h["per"][k]["mae"] < b["per"][k]["mae"]]
nonor = {n: res[n]["mean"] for n in (N2, NB, "RBO blind", "delta .3")}; top = min(nonor, key=nonor.get)
on = top == N2 and len(wins) >= 5
rng = np.random.default_rng(1); summ = dict(wins=wins, top=top, on_top=on)
for tag, other in (("vs_bocpd", NB), ("vs_b13", "HARE spiking B1.3"), ("vs_rate", "HARE rate bank (agent18 off)")):
    d = np.array(SESS[N2]) - np.array(SESS[other]); ci = np.percentile([rng.choice(d, len(d)).mean() for _ in range(5000)], [2.5, 97.5])
    summ[tag] = dict(diff=float(d.mean()), ci=[float(c) for c in ci], better=int((d < 0).sum()))
    print(f"B2 - {other}: {d.mean():.3f}, 95% CI [{ci[0]:.3f}, {ci[1]:.3f}], better in {(d < 0).sum()}/480")
print("B2 beats BOCPD in", len(wins), "/8:", wins, "| lowest:", top, "| ON TOP:", on)
res["_summary"] = summ
os.makedirs("results", exist_ok=True); json.dump(res, open("results/final_m5f.json", "w"), indent=1)
