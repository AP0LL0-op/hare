"""M5 FINAL-5: run ONCE. Frozen: claude/m5c-plan-freeze.md (V1-V8, seeds 995000+, 60 x 400)."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim1 import R, run_rbo, run_delta, score
from agent3 import run_bocpd
from agent14 import run_bank_local
from agent16 import run_bank_spiking
from dev_bench import calm, leak
B12 = lambda x: run_bank_spiking(x, Ns=300., alpha=.5, nu0=5., hs=.5, htau=300., recruit="weight"); assert leak(B12)
B1 = lambda x: run_bank_spiking(x, Ns=300., nu0=5., hs=.5, alpha=.5)
KW = dict(K=5, nu0=10., outlier=False, hs=.7, beta=1., T=.3)
def vw(kind, n, rng):
    mu = np.empty(n); x = np.empty(n); cp = np.zeros(n, bool); s = np.empty(n); m = rng.uniform(0, R); cp[0] = True
    for t in range(n):
        sig, h, out, tn, drift = 16., .05, False, False, 0.
        if kind == "V2": sig, h = 42., .05
        if kind == "V3": sig, h = (10. if (t // 70) % 2 == 0 else 38.), .06
        if kind == "V4": sig, h = 22., .07; out = ((t // 80) % 2 == 1) and rng.random() < .1
        if kind == "V5": sig, h, drift = 14., .05, 1.5
        if kind == "V6": sig, h = 28., .12
        if kind == "V7": sig, h, tn = 20., .05, True
        if kind == "V8": sig, h = 12. + 33. * t / (n - 1), .05
        if t > 0:
            if rng.random() < h: m = rng.uniform(0, R); cp[t] = True
            elif drift: m = float(np.clip(m + rng.normal(0, drift), 0, R))
        mu[t] = m; s[t] = sig * (np.sqrt(5. / 3.) if tn else 1.)     # t(df5) SD = scale*sqrt(5/3)
        x[t] = rng.uniform(0, R) if out else float(np.clip(m + sig * (rng.standard_t(5) if tn else rng.normal()), 0, R))
    return x, mu, cp, s
K = [f"V{i}" for i in range(1, 9)]; HT = dict(V1=.05, V2=.05, V3=.06, V4=.07, V5=.05, V6=.12, V7=.05, V8=.05)
FIN = {k: [vw(k, 400, np.random.default_rng(995000 + 1000 * j + i)) for i in range(60)] for j, k in enumerate(K)}
L = {"HARE spiking B1.2": lambda s: B12(s[0]), "HARE spiking B1": lambda s: B1(s[0]), "HARE local bank (M4)": lambda s: run_bank_local(s[0], **KW),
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
    print(f"{nm:26s} mean {res[nm]['mean']:.3f} calm {res[nm]['calm']:.3f} | " + " ".join(f"{k}:{per[k]['mae']:.2f}" for k in K), flush=True)
h, b = res["HARE spiking B1.2"], res["BOCPD (strong dev tuning)"]
wins = [k for k in K if h["per"][k]["mae"] < b["per"][k]["mae"]]
nonor = {n: res[n]["mean"] for n in ("HARE spiking B1.2", "BOCPD (strong dev tuning)", "RBO blind", "delta .3")}; top = min(nonor, key=nonor.get)
on = top.startswith("HARE") and len(wins) >= 5
d = np.array(SESS["HARE spiking B1.2"]) - np.array(SESS["BOCPD (strong dev tuning)"]); rng = np.random.default_rng(1)
ci = np.percentile([rng.choice(d, len(d)).mean() for _ in range(5000)], [2.5, 97.5])
dm = np.array(SESS["HARE spiking B1.2"]) - np.array(SESS["HARE local bank (M4)"]); db = np.array(SESS["HARE spiking B1.2"]) - np.array(SESS["HARE spiking B1"])
print("B1.2 beats BOCPD in", len(wins), "/8:", wins, "| lowest:", top, "| ON TOP:", on)
print("B1.2 - BOCPD per session: %.3f, 95%% CI [%.3f, %.3f], better in %d/480" % (d.mean(), *ci, (d < 0).sum()))
print("B1.2 - M4 (cost of spikes): %.3f | B1.2 - B1: %.3f" % (dm.mean(), db.mean()))
res["_summary"] = dict(wins=wins, top=top, on_top=on, diff=float(d.mean()), ci=list(ci), better=int((d < 0).sum()), minus_m4=float(dm.mean()), minus_b1=float(db.mean()))
json.dump(res, open("results/final_m5c.json", "w"), indent=1)
