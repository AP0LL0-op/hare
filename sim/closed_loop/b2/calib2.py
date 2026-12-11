"""B2 calibration round 2: strong-drive + strong recurrent inhibition regime (fresh pop must fire even when all drives are low)."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from b2.calib1 import evalc
part, nparts = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(200)
C = [dict(G=float(rng.choice([.2, .35, .5, .8])), sigma=float(rng.choice([.2, .35, .5])), I0=float(rng.choice([2.5, 3.5, 5., 7.])),
          J_IE=float(rng.choice([60., 150., 300., 600.])), J_EI=float(rng.choice([8., 16., 32., 64.])), I0_i=float(rng.choice([0., .6])),
          ne=int(rng.choice([20, 50])), Tw=float(rng.choice([100., 200.]))) for _ in range(48)]
out = {}
for i in range(part, len(C), nparts):
    r = evalc(C[i]); out[i] = dict(cfg=C[i], tv=r[0], fresh_corr=r[1], spikes=r[2]); print(i, C[i], "TV %.3f fresh r %.2f spikes %.0f" % r, flush=True)
json.dump(out, open(f"b2/calib2_{part}.json", "w"))
