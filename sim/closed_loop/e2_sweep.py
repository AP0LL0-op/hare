"""E2 dev sweep (continuous inference circuit on frozen E1; E1 dev 18.186). Pre-declared: frozen E2 = best activity-prior variant if within 0.3 of E1 dev; else the best continuous variant, and the activity-prior gap is reported as the finding. Earlier: E1 dev sweep (unit memory in synapses + excitability, on frozen D1; D1 dev 18.149). Earlier: D1 dev sweep Earlier: C2 dev sweep Earlier: C1 dev sweep Earlier: B4 dev sweep (27 dev worlds), checkpointed per configuration. Reference (verified exact): B2.1 = run_bank4 defaults = 17.812.
Group M (organ + messages, B2.1 synapses): multiplicative noise estimator with exact messages; spike-coded messages (population size,
  max rate, receiver smoothing).
Group L (learned synapses + width floor from the noise broadcast, exact A/B organ).
Pre-declared reading: L passes if dev mean <= 18.003 (closes >= half of B3's 0.382 dev gap). M's goal: cost vs B2.1 as small as possible;
  the round-2 narrow step varies tau_r and n_nm around the best M variant (and b1 around the best L variant if L passes).
Usage: python3 b4_sweep.py [round]   (round 1 = broad, 2 = narrow; grid for 2 is filled in after round 1 by the stated rule)"""
import os, sys, json, time, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim1 import score
from dev_bench import DEV, calm
from agent27 import run_bank9 as run_bank8
B21 = dict(mode=1, G=.5, I0=.5, J_IE=12., J_EI=128., sd_ge=.3, t_ref=2., ne=50, ni=20, Tw=200., I0_i=0.)
D1 = dict(syn="set", nm="pools", P_pool=50, n_pool=40, T_pool=400, cJ=0., mis=0., n_int=5000, r_int=8., T_int=3., eps=0., n_nm=500, rmax=10., tau_r=3., rec="spikes", vig=0.)
# Pre-declared (before running): the frozen E1 is "mild realistic" unless its dev mean is > 0.3 worse than "exact"; "harsh" is reported as robustness only.
E1 = dict(mem="syn", noise_p=.1, bits=8, u_min=.005)
ROUNDS = {
 "1": [("cont bias gap0", dict(E1, cont=True, T_gap=0., prior="bias")),
       ("cont bias gap200", dict(E1, cont=True, T_gap=200., prior="bias")),
       ("act gap200 JEE0", dict(E1, cont=True, T_gap=200., prior="activity")),
       ("act gap200 JEE3", dict(E1, cont=True, T_gap=200., prior="activity", JEE=3.)),
       ("act gap50 JEE3", dict(E1, cont=True, T_gap=50., prior="activity", JEE=3.)),
       ("act gap0 JEE0", dict(E1, cont=True, T_gap=0., prior="activity"))],
 "2": []}
def _job(a):
    nm, cfg, j, i = a; s = DEV[j][i]; cfg = dict(cfg); lif = dict(B21, J_EE=cfg.pop("JEE", 0.)); p = run_bank8(s[0], lif=lif, **dict(D1, **cfg)); return j, score(p, s[1], s[2])[0], calm(p, s[1], s[2])
if __name__ == "__main__":
    rd = sys.argv[1] if len(sys.argv) > 1 else "1"; grid = ROUNDS[rd]
    if rd == "2" and os.path.exists("e2_round2.json"): grid = [tuple(g) for g in json.load(open("e2_round2.json"))]
    B = json.load(open("results/bocpd_best.json")); ck = "e2_sweep.json"; done = json.load(open(ck)) if os.path.exists(ck) else {}
    print(f"cores {os.cpu_count()}, round {rd}, {len(grid)} configs", flush=True)
    with Pool(os.cpu_count()) as pool:
        for nm, cfg in grid:
            if nm in done: continue
            t0 = time.time(); out = pool.map(_job, [(nm, cfg, j, i) for j in range(len(DEV)) for i in range(len(DEV[j]))], chunksize=2)
            per = [float(np.mean([o[1] for o in out if o[0] == j])) for j in range(len(DEV))]
            cal = [float(np.nanmean([o[2] for o in out if o[0] == j])) for j in range(len(DEV))]
            done[nm] = dict(cfg=cfg, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=int(sum(p < q for p, q in zip(per, B["per"]))), per=per)
            json.dump(done, open(ck, "w")); print(f"  {nm:30s} {done[nm]['mean']:.3f} calm {done[nm]['calm']:.3f} wins {done[nm]['wins']}/27  ({(time.time()-t0)/60:.1f} min)", flush=True)
