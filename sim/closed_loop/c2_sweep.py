"""C2 dev sweep (spiking neuromodulator organ, on frozen C1; C1 dev 17.833). Earlier: C1 dev sweep Earlier: B4 dev sweep (27 dev worlds), checkpointed per configuration. Reference (verified exact): B2.1 = run_bank4 defaults = 17.812.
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
from agent24 import run_bank6
B21 = dict(mode=1, G=.5, I0=.5, J_IE=12., J_EI=128., sd_ge=.3, t_ref=2., ne=50, ni=20, Tw=200., I0_i=0.)
C1 = dict(syn="set", nm="spike", n_nm=500, rmax=10., tau_r=3., rec="spikes", vig=0.)
ROUNDS = {
 "1": [("C2 n500 T1 tau3", dict(nm="int")), ("C2 n500 T3 tau3", dict(nm="int", T_int=3.)), ("C2 n2000 T1 tau3", dict(nm="int", n_int=2000)),
       ("C2 n2000 T3 tau3", dict(nm="int", n_int=2000, T_int=3.)), ("C2 n500 T1 tau1", dict(nm="int", tau_r=1.)), ("C2 n200 T1 tau3", dict(nm="int", n_int=200))],
 "2": []}
def _job(a):
    nm, cfg, j, i = a; s = DEV[j][i]; p = run_bank6(s[0], lif=B21, **dict(C1, **cfg)); return j, score(p, s[1], s[2])[0], calm(p, s[1], s[2])
if __name__ == "__main__":
    rd = sys.argv[1] if len(sys.argv) > 1 else "1"; grid = ROUNDS[rd]
    if rd == "2" and os.path.exists("c2_round2.json"): grid = [tuple(g) for g in json.load(open("c2_round2.json"))]
    B = json.load(open("results/bocpd_best.json")); ck = "c2_sweep.json"; done = json.load(open(ck)) if os.path.exists(ck) else {}
    print(f"cores {os.cpu_count()}, round {rd}, {len(grid)} configs", flush=True)
    with Pool(os.cpu_count()) as pool:
        for nm, cfg in grid:
            if nm in done: continue
            t0 = time.time(); out = pool.map(_job, [(nm, cfg, j, i) for j in range(len(DEV)) for i in range(len(DEV[j]))], chunksize=2)
            per = [float(np.mean([o[1] for o in out if o[0] == j])) for j in range(len(DEV))]
            cal = [float(np.nanmean([o[2] for o in out if o[0] == j])) for j in range(len(DEV))]
            done[nm] = dict(cfg=cfg, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=int(sum(p < q for p, q in zip(per, B["per"]))), per=per)
            json.dump(done, open(ck, "w")); print(f"  {nm:30s} {done[nm]['mean']:.3f} calm {done[nm]['calm']:.3f} wins {done[nm]['wins']}/27  ({(time.time()-t0)/60:.1f} min)", flush=True)
