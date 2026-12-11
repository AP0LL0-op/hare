import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from dev_bench import bench, leak, bocpd_dev, DEV
from sim1 import run_rbo
from agent11 import run_hare2
bo = bocpd_dev(); rb = bench(lambda s: run_rbo(s[0], np.full(400, 15.), .1))
res = {}
for nm, kw in [("2node", dict()), ("2node no-q", dict(use_q=False)), ("2node no-meta", dict(meta=False))]:
    assert leak(lambda z: run_hare2(z, .05, 1., **kw)), nm + " leaks"
    grid = [(a, k) for a in (.01, .03, .06, .1) for k in (.8, 1., 1.3)]
    sc = {ak: bench(lambda s: run_hare2(s[0], *ak, **kw)) for ak in grid}; ak = min(sc, key=lambda q: sc[q][0])
    w_bo = sum(p < b for p, b in zip(sc[ak][2], bo["res"][2])); w_rb = sum(p < b for p, b in zip(sc[ak][2], rb[2]))
    res[nm] = dict(ak=list(ak), kw=kw, mean=sc[ak][0], calm=sc[ak][1], per=sc[ak][2], beats_bocpd=w_bo, beats_rbo=w_rb)
    print(f"{nm:14s} dev mean {sc[ak][0]:.3f} calm {sc[ak][1]:.3f} a,k={ak}  beats BOCPD {w_bo}/{len(DEV)}, RBO-blind {w_rb}/{len(DEV)}", flush=True)
print("reference: best 1-node 18.484-18.521 / ~7.5, 16/27 | BOCPD %.3f / %.3f | RBO blind %.3f" % (bo["res"][0], bo["res"][1], rb[0]))
json.dump(res, open("round6.json", "w"), indent=1, default=str)
