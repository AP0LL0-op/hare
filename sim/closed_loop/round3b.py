import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from dev_bench import bench, leak, bocpd_dev, DEV
from sim1 import run_rbo
from agent8 import run_hare_r
from agent10 import run_hare_u
x0 = DEV[0][0][0]; assert np.allclose(run_hare_u(x0, .1, 1.), run_hare_r(x0, .1, 1., hazard="D")), "base mismatch"
bo = bocpd_dev(); rb = bench(lambda s: run_rbo(s[0], np.full(400, 15.), .1))
res = {}
for br in (.02, .05, .15):
    kw = dict(unc="bg", bg_rate=br); assert leak(lambda z: run_hare_u(z, .05, 1., **kw))
    grid = [(a, k) for a in (0., .05, .1) for k in (.8, 1., 1.3)]
    sc = {ak: bench(lambda s: run_hare_u(s[0], *ak, **kw)) for ak in grid}; ak = min(sc, key=lambda q: sc[q][0])
    w_bo = sum(p < b for p, b in zip(sc[ak][2], bo["res"][2])); w_rb = sum(p < b for p, b in zip(sc[ak][2], rb[2]))
    res[str(br)] = dict(ak=list(ak), mean=sc[ak][0], calm=sc[ak][1], per=sc[ak][2], beats_bocpd=w_bo, beats_rbo=w_rb)
    print(f"bg rate {br:<5} dev mean {sc[ak][0]:.3f} calm {sc[ak][1]:.3f} a,k={ak}  beats BOCPD {w_bo}/{len(DEV)}, RBO-blind {w_rb}/{len(DEV)}", flush=True)
print("reference: round-1 winner 18.521 / 8.226 | BOCPD %.3f / %.3f | RBO blind %.3f" % (bo["res"][0], bo["res"][1], rb[0]))
json.dump(res, open("round3b.json", "w"), indent=1)
