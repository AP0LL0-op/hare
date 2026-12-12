"""M5n FINAL-14: run ONCE (resumable per learner). Defined: docs/closed_loop/m5n-final14-definition.md; frozen E1: m5n-e1-freeze.md (Y1-Y8, seeds 1500000+, 60 x 400)."""
B4CFG = dict(syn="set", nm="spike", n_nm=500, rmax=10., tau_r=3.)   # m5j-b4-freeze.md
C1CFG = dict(B4CFG, rec="spikes", vig=0.)                           # m5k-c1-freeze.md
C2CFG = dict(C1CFG, nm="int", n_int=5000, r_int=8., T_int=3., eps=0.)  # m5l-c2-freeze.md
D1CFG = dict(C2CFG, nm="pools", P_pool=50, n_pool=40, T_pool=400, cJ=0., mis=0.)  # m5m-d1-freeze.md
E1CFG = dict(D1CFG, mem="syn", noise_p=.1, bits=8, u_min=.005)   # m5n-e1-freeze.md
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
from agent24 import run_bank6
from agent25 import run_bank7
from agent26 import run_bank8
from dev_bench import calm, leak
B21LIF = dict(mode=1, G=.5, I0=.5, J_IE=12., J_EI=128., sd_ge=.3, t_ref=2., ne=50, ni=20, Tw=200., I0_i=0.)
B2LIF = dict(G=.45, sigma=.6, I0=5., J_IE=150., J_EI=128., Tw=200., ne=50, ni=20, I0_i=0.)
def pw(kind, n, rng):
    mu = np.empty(n); x = np.empty(n); cp = np.zeros(n, bool); s = np.empty(n); hh = np.empty(n); m = rng.uniform(0, R); cp[0] = True
    for t in range(n):
        sig, h, out, lap, drift = 10., .06, False, False, 0.
        if kind == "Y2": sig, h = 30., .06
        if kind == "Y3": sig, h = 8. + 24. * t / (n - 1), .06
        if kind == "Y4": sig, h, out = 13., .06, rng.random() < .04
        if kind == "Y5": sig, h, drift = 15., .05, 1.2
        if kind == "Y6": sig, h = 12., .14
        if kind == "Y7": sig, h, lap = 11., .07, True
        if kind == "Y8": sig, h = 18., (.03 if (t // 80) % 2 == 0 else .12)
        if t > 0:
            if rng.random() < h: m = rng.uniform(0, R); cp[t] = True
            elif drift: m = float(np.clip(m + rng.normal(0, drift), 0, R))
        mu[t] = m; s[t] = sig * (np.sqrt(2.) if lap else 1.); hh[t] = h
        x[t] = rng.uniform(0, R) if out else float(np.clip(m + (rng.laplace(0, sig) if lap else rng.normal(0, sig)), 0, R))
    return x, mu, cp, s, hh
K = [f"Y{i}" for i in range(1, 9)]
FIN = {k: [pw(k, 400, np.random.default_rng(1500000 + 1000 * j + i)) for i in range(60)] for j, k in enumerate(K)}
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
L = {"HARE E1 (memory in synapses)": lambda s: run_bank8(s[0], lif=B21LIF, **E1CFG),
     "HARE D1 (continuous pool memory)": lambda s: run_bank7(s[0], lif=B21LIF, **D1CFG),
     "HARE C2 (spiking NM organ)": lambda s: run_bank6(s[0], lif=B21LIF, **C2CFG),
     "HARE spiking B1.3": lambda s: run_bank1(s[0], inp="spikes", lik="bump", post="spikes"),
     "HARE rate bank (agent18 off)": lambda s: run_bank1(s[0]),
     "BOCPD (strong dev tuning)": lambda s: run_bocpd(s[0], h=.02, a0=20., b0=8000.), "RBO blind": lambda s: run_rbo(s[0], np.full(400, 15.), .1),
     "delta .3": lambda s: run_delta(s[0], .3), "RBO told (approx ceiling)": lambda s: rbo_told(s[0], s[3], s[4])}
NAMES = [n for n in L if not n.startswith("rob")]; ROB = [n for n in L if n.startswith("rob")]; RW = ["W2", "W6"]
def job(a):
    nm, k, i = a; s = FIN[k][i]; p = L[nm](s); return nm, k, i, score(p, s[1], s[2])[0], calm(p, s[1], s[2])
CK = "results/final_m5n_partial.json"
if __name__ == "__main__":
    assert E1CFG is not None; assert leak(lambda z: run_bank8(z, lif=B21LIF, **E1CFG))
    done = json.load(open(CK)) if os.path.exists(CK) else {}
    with Pool(os.cpu_count()) as pool:                                   # one learner at a time, checkpointed (resumable after a restart)
        for nm in NAMES + ROB:
            if nm in done: continue
            ks = RW if nm in ROB else K
            done[nm] = [list(o) for o in pool.map(job, [(nm, k, i) for k in ks for i in range(60)], chunksize=2)]
            json.dump(done, open(CK, "w"))
    out = [tuple(o) for v in done.values() for o in v]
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
    for tag, other in (("vs_bocpd", NB), ("vs_d1", "HARE D1 (continuous pool memory)"), ("vs_c2", "HARE C2 (spiking NM organ)"), ("vs_b13", "HARE spiking B1.3")):
        d = np.array(SESS[N]) - np.array(SESS[other]); ci = np.percentile([rng.choice(d, len(d)).mean() for _ in range(5000)], [2.5, 97.5])
        summ[tag] = dict(diff=float(d.mean()), ci=[float(c) for c in ci], better=int((d < 0).sum()))
        print(f"E1 - {other}: {d.mean():.3f}, 95% CI [{ci[0]:.3f}, {ci[1]:.3f}], better in {(d < 0).sum()}/480")
    print("E1 beats BOCPD in", len(wins), "/8:", wins, "| lowest:", top, "| ON TOP:", on)
    res["_summary"] = summ; json.dump(res, open("results/final_m5n.json", "w"), indent=1)
