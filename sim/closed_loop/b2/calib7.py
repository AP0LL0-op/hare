"""B2.1 calibration round 7 (narrow around round-6 best)."""
import sys, os, json, itertools, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from multiprocessing import Pool
from b2.calib6 import job
if __name__ == "__main__":
    base = dict(mode=1, ne=50, Tw=200., ni=20, I0_i=0., sd_ge=.3, t_ref=2.)
    C = [dict(base, G=g, I0=i0, J_IE=a, J_EI=b) for g, i0, a, b in itertools.product([.5, .7, 1.], [0., .5, 1.], [8., 20.], [32., 128.])]
    with Pool(os.cpu_count()) as p: R = dict(p.map(job, list(enumerate(C))))
    json.dump(R, open("b2/calib7.json", "w"))
    for i, v in sorted(R.items(), key=lambda kv: kv[1]['tv'] + kv[1]['logerr'] / 4)[:10]:
        print(i, "TV %.3f bias %.2f logerr %.3f sp %.0f" % (v['tv'], v['fresh_logbias'], v['logerr'], v['spikes']), {k: v['cfg'][k] for k in ('G', 'I0', 'J_IE', 'J_EI')})
