"""M5k FINAL-11: run ONCE. Defined: docs/closed_loop/m5k-final11-definition.md; frozen C1: m5k-c1-freeze.md (T1-T8, seeds 1200000+, 60 x 400)."""
B4CFG = dict(syn="set", nm="spike", n_nm=500, rmax=10., tau_r=3.)   # m5j-b4-freeze.md
C1CFG = dict(B4CFG, rec="spikes", vig=0.)                           # m5k-c1-freeze.md
import sys, os, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim1 import R, run_rbo, run_delta, score
from agent3 import run_bocpd
from agent18 import run_bank1
from agent19 import run_bank2
from agent20 import run_bank3
from agent22 import run_bank4
from agent23 import run_bank5
from dev_bench import calm, leak
B21LIF = dict(mode=1, G=.5, I0=.5, J_IE=12., J_EI=128., sd_ge=.3, t_ref=2., ne=50, ni=20, Tw=200., I0_i=0.)
B2LIF = dict(G=.45, sigma=.6, I0=5., J_IE=150., J_EI=128., Tw=200., ne=50, ni=20, I0_i=0.)
def pw(kind, n, rng):
    mu = np.empty(n); x = np.empty(n); cp = np.zeros(n, bool); s = np.empty(n); hh = np.empty(n); m = rng.uniform(0, R); cp[0] = True
    for t in range(n):
        sig, h, out, tn, drift = 7., .07, False, False, 0.
        if kind == "T2": sig, h = 40., .05
        if kind == "T3": sig, h = 30. - 22. * t / (n - 1), .07
        if kind == "T4": sig, h, out = 12., .08, rng.random() < .06
        if kind == "T5": sig, h, drift = 12., .02, 2.5
        if kind == "T6": sig, h = 18., .20
        if kind == "T7": sig, h, tn = 10., .06, True
        if kind == "T8": sig, h = 15., (.02 if (t // 50) % 2 == 0 else .14)
        if t > 0:
            if rng.random() < h: m = rng.uniform(0, R); cp[t] = True
            elif drift: m = float(np.clip(m + rng.normal(0, drift), 0, R))
        mu[t] = m; s[t] = sig * (np.sqrt(3.) if tn else 1.); hh[t] = h        # t(3) SD = scale * sqrt(3)
        x[t] = rng.uniform(0, R) if out else float(np.clip(m + (sig * rng.standard_t(3) if tn else rng.normal(0, sig)), 0, R))
    return x, mu, cp, s, hh
K = [f"T{i}" for i in range(1, 9)]
FIN = {k: [pw(k, 400, np.random.default_rng(1200000 + 1000 * j + i)) for i in range(60)] for j, k in enumerate(K)}
def rbo_told(x, s, hh):                    # RBO told the true sigma and the true per-trial hazard (copy of sim1.run_rbo with h[t])
    import math; from sim1 import U
    P = np.empty(len(x)); B = R / 2.; tau = .5
    for t in range(len(x)):
        h = hh[t]; P[t] = B; s2 = s[t] ** 2; d = x[t] - B; v = tau * s2 / (1 - tau)
        dens = math.exp(-.5 * d * d / (s2 + v)) / math.sqrt(2 * math.pi * (s2 + v))
        om = h * U / (h * U + (1 - h) * dens); al = om + (1 - om) * tau
        B = min(max(B + al * d, 0.), R)
        Uv = om * s2 + (1 - om) * tau * s2 + om * (1 - om) * (d * (1 - tau)) ** 2; tau = Uv / (Uv + s2)
    return P
L = {"HARE C1 (circuit recruitment)": lambda s: run_bank5(s[0], lif=B21LIF, **C1CFG),
     "HARE B4 (NM organ, spike messages)": lambda s: run_bank4(s[0], lif=B21LIF, **B4CFG),
     "HARE B2.1 (high-conductance LIF)": lambda s: run_bank2(s[0], hs=.7, lif=B21LIF),
     "HARE spiking B1.3": lambda s: run_bank1(s[0], inp="spikes", lik="bump", post="spikes"),
     "HARE rate bank (agent18 off)": lambda s: run_bank1(s[0]),
     "BOCPD (strong dev tuning)": lambda s: run_bocpd(s[0], h=.02, a0=20., b0=8000.), "RBO blind": lambda s: run_rbo(s[0], np.full(400, 15.), .1),
     "delta .3": lambda s: run_delta(s[0], .3), "RBO told (approx ceiling)": lambda s: rbo_told(s[0], s[3], s[4])}
NAMES = list(L)
def job(a):
    nm, k, i = a; s = FIN[k][i]; p = L[nm](s); return nm, k, i, score(p, s[1], s[2])[0], calm(p, s[1], s[2])
if __name__ == "__main__":
    assert leak(lambda z: run_bank5(z, lif=B21LIF, **C1CFG))
    with Pool(os.cpu_count()) as pool: out = pool.map(job, [(nm, k, i) for nm in NAMES for k in K for i in range(60)], chunksize=4)
    res = {}; SESS = {}
    for nm in NAMES:
        per = {}; SESS[nm] = []
        for k in K:
            rows = sorted([o for o in out if o[0] == nm and o[1] == k], key=lambda o: o[2]); e = [o[3] for o in rows]; SESS[nm] += e
            per[k] = dict(mae=float(np.mean(e)), calm=float(np.nanmean([o[4] for o in rows])))
        res[nm] = dict(per=per, mean=float(np.mean([per[k]["mae"] for k in K])), calm=float(np.nanmean([per[k]["calm"] for k in K])))
        print(f"{nm:34s} mean {res[nm]['mean']:.3f} calm {res[nm]['calm']:.3f} | " + " ".join(f"{k}:{per[k]['mae']:.2f}" for k in K), flush=True)
    N, NB = NAMES[0], "BOCPD (strong dev tuning)"
    wins = [k for k in K if res[N]["per"][k]["mae"] < res[NB]["per"][k]["mae"]]
    nonor = {n: res[n]["mean"] for n in (N, NB, "RBO blind", "delta .3")}; top = min(nonor, key=nonor.get)
    on = top == N and len(wins) >= 5; rng = np.random.default_rng(1); summ = dict(wins=wins, top=top, on_top=on)
    for tag, other in (("vs_bocpd", NB), ("vs_b4", "HARE B4 (NM organ, spike messages)"), ("vs_b21", "HARE B2.1 (high-conductance LIF)"), ("vs_b13", "HARE spiking B1.3")):
        d = np.array(SESS[N]) - np.array(SESS[other]); ci = np.percentile([rng.choice(d, len(d)).mean() for _ in range(5000)], [2.5, 97.5])
        summ[tag] = dict(diff=float(d.mean()), ci=[float(c) for c in ci], better=int((d < 0).sum()))
        print(f"C1 - {other}: {d.mean():.3f}, 95% CI [{ci[0]:.3f}, {ci[1]:.3f}], better in {(d < 0).sum()}/480")
    for nm in NAMES[1:5]: summ["wins_" + nm] = [k for k in K if res[nm]["per"][k]["mae"] < res[NB]["per"][k]["mae"]]
    print("C1 beats BOCPD in", len(wins), "/8:", wins, "| lowest:", top, "| ON TOP:", on)
    res["_summary"] = summ; json.dump(res, open("results/final_m5k.json", "w"), indent=1)
