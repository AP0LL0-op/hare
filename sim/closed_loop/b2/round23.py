"""B2 dev round 23: neighbours of #39 from calibration round 5."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from diag3 import bench2
from agent19 import run_bank2
from dev_bench import leak
B = json.load(open("results/bocpd_best.json")); part = int(sys.argv[1]); out = {}
b = dict(J_EI=128., Tw=200., ne=50, I0_i=0., J_IE=150.)
grid = [("G.45 s.6 I5", dict(b, G=.45, sigma=.6, I0=5.), {}), ("G.5 s.6 I6.5", dict(b, G=.5, sigma=.6, I0=6.5), {}),
        ("G.6 s.8 I6.5", dict(b, G=.6, sigma=.8, I0=6.5), {}), ("#39 + hs .5", dict(b, G=.35, sigma=.6, I0=5.), dict(hs=.5))]
for nm, kw, ak in grid[part::2]:
    f = lambda z: run_bank2(z, lif=kw, **ak); assert leak(f)
    per, cal = bench2(lambda s: f(s[0])); w = sum(p < q for p, q in zip(per, B["per"]))
    out[nm] = dict(kw=kw, ak=ak, per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=w)
    print(f"{nm:34s} {np.mean(per):.3f} calm {np.nanmean(cal):.3f} wins {w}/27", flush=True)
json.dump(out, open(f"b2/round23_{part}.json", "w"))
