import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from dev_bench import bench, leak, bocpd_dev, DEV
from sim1 import run_rbo
from agent10 import run_hare_u
bo = bocpd_dev(); rb = bench(lambda s: run_rbo(s[0], np.full(400, 15.), .1))
base = dict(unc="bg", bg_rate=.05, meta=True, mc=1., eta_max=.1)
x0 = DEV[0][0][0]; assert np.allclose(run_hare_u(x0, .1, 1., **base), run_hare_u(x0, .1, 1., **base, adapt=False))
res = {}
for ea in (.01, .02, .05):
    for a0 in (.03, .1):
        kw = dict(base, adapt=True, eta_a=ea); assert leak(lambda z: run_hare_u(z, a0, 1., **kw))
        grid = [(a0, k) for k in (.8, 1., 1.3)]
        sc = {ak: bench(lambda s: run_hare_u(s[0], *ak, **kw)) for ak in grid}; ak = min(sc, key=lambda q: sc[q][0])
        w_bo = sum(p < b for p, b in zip(sc[ak][2], bo["res"][2])); w_rb = sum(p < b for p, b in zip(sc[ak][2], rb[2]))
        nm = f"+adaptive floor eta{ea} start{a0}"; res[nm] = dict(ak=list(ak), kw=kw, mean=sc[ak][0], calm=sc[ak][1], per=sc[ak][2], beats_bocpd=w_bo, beats_rbo=w_rb)
        print(f"{nm:34s} dev mean {sc[ak][0]:.3f} calm {sc[ak][1]:.3f} k={ak[1]}  beats BOCPD {w_bo}/{len(DEV)}, RBO-blind {w_rb}/{len(DEV)}", flush=True)
print("reference: bg+meta 18.521 / 7.516, 16/27 | BOCPD %.3f / %.3f" % bo["res"][:2])
json.dump(res, open("round5.json", "w"), indent=1, default=str)
