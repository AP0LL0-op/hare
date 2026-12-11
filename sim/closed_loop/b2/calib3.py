"""B2 calibration round 3 (narrow, around round-2 best: strong E->I)."""
import sys, os, json, itertools, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from b2.calib1 import evalc
part, nparts = int(sys.argv[1]), int(sys.argv[2])
C = [dict(G=g, I0=i0, J_IE=a, J_EI=b, Tw=tw, ne=50, sigma=.35, I0_i=0.) for g, i0, a, b, tw in itertools.product([.5, .8, 1.2], [3.5, 5.], [60., 300.], [64., 128.], [100., 200.])]
out = {}
for i in range(part, len(C), nparts):
    r = evalc(C[i]); out[i] = dict(cfg=C[i], tv=r[0], fresh_corr=r[1], spikes=r[2]); print(i, C[i], "TV %.3f fresh r %.2f spikes %.0f" % r, flush=True)
json.dump(out, open(f"b2/calib3_{part}.json", "w"))
