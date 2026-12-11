import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from dev_bench import bench, leak, bocpd_dev, DEV
from sim1 import run_rbo, R
from agent8 import run_hare_r
from agent9 import run_hare_af
x0 = DEV[0][0][0]; assert np.allclose(run_hare_af(x0, .1, 1., adapt=False), run_hare_r(x0, .1, 1., hazard="D")), "base mismatch"
rb = bench(lambda s: run_rbo(s[0], np.full(400, 15.), .1)); print("RBO blind  dev mean %.3f calm %.3f" % rb[:2], flush=True)
bo = bocpd_dev(); print("BOCPD      dev mean %.3f calm %.3f" % bo["res"][:2], flush=True)
res = {}
for nm, kw, grid in [("D-hazard (round1)", dict(adapt=False), [(a, k) for a in (.05, .1) for k in (.8, 1., 1.3)]),
                     ("adaptive floor eta.02", dict(eta_a=.02), [(.05, k) for k in (.8, 1., 1.3)]),
                     ("adaptive floor eta.05", dict(eta_a=.05), [(.05, k) for k in (.8, 1., 1.3)]),
                     ("adaptive floor eta.1", dict(eta_a=.1), [(.05, k) for k in (.8, 1., 1.3)])]:
    assert leak(lambda z: run_hare_af(z, .05, 1., **kw))
    sc = {ak: bench(lambda s: run_hare_af(s[0], *ak, **kw)) for ak in grid}; ak = min(sc, key=lambda q: sc[q][0])
    res[nm] = dict(ak=list(ak), mean=sc[ak][0], calm=sc[ak][1], per=sc[ak][2])
    w_bo = sum(p < b for p, b in zip(sc[ak][2], bo["res"][2])); w_rb = sum(p < b for p, b in zip(sc[ak][2], rb[2]))
    print(f"{nm:22s} dev mean {sc[ak][0]:.3f} calm {sc[ak][1]:.3f} a,k={ak}  beats BOCPD {w_bo}/{len(DEV)}, RBO-blind {w_rb}/{len(DEV)}", flush=True)
json.dump(dict(rbo=rb[:2], bocpd=bo["res"][:2], res=res), open("round2.json", "w"), indent=1)
