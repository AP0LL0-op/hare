"""M4 FINAL-3: run ONCE. Frozen: claude/m4-freeze.md. Worlds: claude/m4-plan.md (X1-X8, seeds 980000+, 60 x 400)."""
import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sim1 import R, run_rbo, run_delta, score
from agent3 import run_bocpd
from agent13 import run_bank
from agent14 import run_bank_local
from dev_bench import calm, leak
KW = dict(K=5, nu0=10., outlier=False, hs=.7)
LB = lambda x: run_bank_local(x, beta=1., T=.3, **KW); assert leak(LB)
def xw(kind, n, rng):
    mu = np.empty(n); x = np.empty(n); cp = np.zeros(n, bool); s = np.empty(n); m = rng.uniform(0, R); cp[0] = True
    for t in range(n):
        sig, h, out, tn, drift = 18., .06, False, False, 0.
        if kind == "X2": sig, h = 45., .08
        if kind == "X3": sig, h = (12. if (t // 60) % 2 == 0 else 45.), .05
        if kind == "X4": sig, h = 20., .05; out = ((t // 100) % 2 == 1) and rng.random() < .15
        if kind == "X5": sig, h, drift = 15., .04, 2.
        if kind == "X6": sig, h = 35., .03
        if kind == "X7": sig, h, tn = 18., .06, True
        if kind == "X8": sig, h = 40. + (12. - 40.) * t / (n - 1), .06
        if t > 0:
            if rng.random() < h: m = rng.uniform(0, R); cp[t] = True
            elif drift: m = float(np.clip(m + rng.normal(0, drift), 0, R))
        mu[t] = m; s[t] = sig * (np.sqrt(2.) if tn else 1.)          # t(df4) SD = scale*sqrt(2) (told observer)
        x[t] = rng.uniform(0, R) if out else float(np.clip(m + sig * (rng.standard_t(4) if tn else rng.normal()), 0, R))
    return x, mu, cp, s
K = [f"X{i}" for i in range(1, 9)]; HT = dict(X1=.06, X2=.08, X3=.05, X4=.05, X5=.04, X6=.03, X7=.06, X8=.06)
FIN = {k: [xw(k, 400, np.random.default_rng(980000 + 1000 * j + i)) for i in range(60)] for j, k in enumerate(K)}
L = {"HARE bank, local recruitment": lambda s: LB(s[0]), "HARE bank, argmin (M3)": lambda s: run_bank(s[0], **KW),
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
h, b = res["HARE bank, local recruitment"], res["BOCPD (strong dev tuning)"]
wins = [k for k in K if h["per"][k]["mae"] < b["per"][k]["mae"]]
nonor = {n: r["mean"] for n, r in res.items() if "told" not in n and "argmin" not in n}; top = min(nonor, key=nonor.get)
on = top.startswith("HARE") and len(wins) >= 5
d = np.array(SESS["HARE bank, local recruitment"]) - np.array(SESS["BOCPD (strong dev tuning)"]); rng = np.random.default_rng(1)
ci = np.percentile([rng.choice(d, len(d)).mean() for _ in range(5000)], [2.5, 97.5])
dl = np.array(SESS["HARE bank, local recruitment"]) - np.array(SESS["HARE bank, argmin (M3)"])
print("local beats BOCPD in", len(wins), "/8:", wins, "| lowest non-oracle:", top, "| ON TOP:", on)
print("local - BOCPD per session: %.3f, 95%% CI [%.3f, %.3f], local better in %d/480" % (d.mean(), *ci, (d < 0).sum()))
print("local - argmin per session: %.3f (cost of locality)" % dl.mean())
res["_summary"] = dict(wins=wins, top=top, on_top=on, diff=float(d.mean()), ci=list(ci), better=int((d < 0).sum()), local_minus_argmin=float(dl.mean()))
json.dump(res, open("final_m4.json", "w"), indent=1)
