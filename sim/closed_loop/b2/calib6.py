"""B2.1 calibration round 6 (broad): conductance-based LIF in a high-conductance state (mode 1)."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from multiprocessing import Pool
from b2.calib4 import evalc2
def job(a):
    i, c = a; r = evalc2(c); return i, dict(cfg=c, tv=r[0], fresh_logbias=r[1], logerr=r[2], spikes=r[3])
if __name__ == "__main__":
    rng = np.random.default_rng(600); base = dict(mode=1, ne=50, Tw=200., ni=20, I0_i=0.)
    C = [dict(base, G=float(rng.choice([.1, .2, .35, .5])), I0=float(rng.choice([-1., -.5, 0., .5])), J_IE=float(rng.choice([.5, 2., 8.])),
              J_EI=float(rng.choice([32., 128.])), sd_ge=float(rng.choice([.15, .3])), t_ref=float(rng.choice([2., 10.]))) for _ in range(48)]
    with Pool(os.cpu_count()) as p: R = dict(p.map(job, list(enumerate(C))))
    json.dump(R, open("b2/calib6.json", "w"))
    for i, v in sorted(R.items(), key=lambda kv: kv[1]['tv'] + kv[1]['logerr'] / 4)[:10]:
        print("TV %.3f bias %.2f logerr %.3f sp %.0f" % (v['tv'], v['fresh_logbias'], v['logerr'], v['spikes']), {k: v['cfg'][k] for k in ('G', 'I0', 'J_IE', 'J_EI', 'sd_ge', 't_ref')})
