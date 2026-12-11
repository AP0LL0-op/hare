"""B2 dev round 22: calibration-round-4 configs with unbiased small fresh shares (tail accuracy vs TV trade-off)."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from diag3 import bench2
from agent19 import run_bank2
from dev_bench import leak
B = json.load(open("results/bocpd_best.json")); part = int(sys.argv[1]); out = {}
b = dict(J_EI=128., Tw=200., ne=50, I0_i=0.)
grid = [("#54 G.5 s.6 I5 JIE30", dict(b, G=.5, sigma=.6, I0=5., J_IE=30.)), ("#19 G.25 s.35 I5 JIE150", dict(b, G=.25, sigma=.35, I0=5., J_IE=150.)),
        ("#16 G.25 s.35 I3.5 JIE30", dict(b, G=.25, sigma=.35, I0=3.5, J_IE=30.)), ("#39 G.35 s.6 I5 JIE150", dict(b, G=.35, sigma=.6, I0=5., J_IE=150.))]
for nm, kw in grid[part::2]:
    f = lambda z: run_bank2(z, lif=kw); assert leak(f)
    per, cal = bench2(lambda s: f(s[0])); w = sum(p < q for p, q in zip(per, B["per"]))
    out[nm] = dict(kw=kw, per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=w)
    print(f"{nm:34s} {np.mean(per):.3f} calm {np.nanmean(cal):.3f} wins {w}/27", flush=True)
json.dump(out, open(f"b2/round22_{part}.json", "w"))
