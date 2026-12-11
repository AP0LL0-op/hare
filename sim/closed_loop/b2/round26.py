"""B2.1 dev round 26: high-conductance LIF candidates from calibration 6-7 (parallel bench)."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from b2.benchmp import benchmp
from agent19 import run_bank2
from dev_bench import leak
if __name__ == "__main__":
    B = json.load(open("results/bocpd_best.json")); out = {}
    b = dict(mode=1, ne=50, Tw=200., ni=20, I0_i=0., sd_ge=.3, t_ref=2., G=.5, J_IE=8.)
    grid = [("a I0 1 JEI128 hs.7", dict(b, I0=1., J_EI=128.), .7), ("b I0 1 JEI128 hs1", dict(b, I0=1., J_EI=128.), 1.),
            ("c I0 0 JEI32 hs.7", dict(b, I0=0., J_EI=32.), .7), ("d I0 .5 JEI128 hs.7", dict(b, I0=.5, J_EI=128.), .7)]
    for nm, kw, hs in grid:
        assert leak(lambda z: run_bank2(z, hs=hs, lif=kw))
        per, cal = benchmp(run_bank2, dict(hs=hs, lif=kw)); w = sum(p < q for p, q in zip(per, B["per"]))
        out[nm] = dict(kw=kw, hs=hs, per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=w)
        print(f"{nm:26s} {np.mean(per):.3f} calm {np.nanmean(cal):.3f} wins {w}/27", flush=True)
        json.dump(out, open("b2/round26.json", "w"))
