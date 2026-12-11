"""B2 dev round 21 (broad): agent19 LIF posterior candidates from calibration rounds 1-3, on the 27 dev worlds."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from diag3 import bench2
from agent19 import run_bank2
from dev_bench import leak
B = json.load(open("results/bocpd_best.json")); part = int(sys.argv[1]); out = {}
base = dict(ne=50, sigma=.35, I0_i=0.)
grid = [("A G.5 I3.5 JIE60 JEI128 Tw100", dict(base, G=.5, I0=3.5, J_IE=60., J_EI=128., Tw=100.)),
        ("B G.5 I3.5 JIE60 JEI128 Tw200", dict(base, G=.5, I0=3.5, J_IE=60., J_EI=128., Tw=200.)),
        ("C G.5 I5 JIE300 JEI128 Tw200", dict(base, G=.5, I0=5., J_IE=300., J_EI=128., Tw=200.)),
        ("D G.8 I5 JIE60 JEI128 Tw200", dict(base, G=.8, I0=5., J_IE=60., J_EI=128., Tw=200.)),
        ("E G.8 I3.5 JIE60 JEI64 Tw100", dict(base, G=.8, I0=3.5, J_IE=60., J_EI=64., Tw=100.)),
        ("F = A without width correction", dict(base, G=.5, I0=3.5, J_IE=60., J_EI=128., Tw=100., _corr=False))]
for nm, kw in grid[part::2]:
    kw = dict(kw); corr = kw.pop("_corr", True)
    f = lambda z: run_bank2(z, lif=kw, corr=corr); assert leak(f)
    per, cal = bench2(lambda s: f(s[0])); w = sum(p < q for p, q in zip(per, B["per"]))
    out[nm] = dict(kw=kw, corr=corr, per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=w)
    print(f"{nm:34s} {np.mean(per):.3f} calm {np.nanmean(cal):.3f} wins {w}/27", flush=True)
json.dump(out, open(f"b2/round21_{part}.json", "w"))
