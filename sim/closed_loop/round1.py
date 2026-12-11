import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from dev_bench import bench, leak, bocpd_dev, DEV
from agent8 import run_hare_r
from agent6 import run_hare_x
x0 = DEV[0][0][0]; assert np.allclose(run_hare_r(x0, .05, 1.), run_hare_x(x0, .05, 1.)), "baseline mismatch"
bo = bocpd_dev(); print("BOCPD (tuned on dev)", bo["knobs"][0], round(bo["knobs"][1] ** .5, 1), "dev mean %.3f calm %.3f" % bo["res"][:2], flush=True)
AK = [(a, k) for a in (0., .05, .1) for k in (.8, 1., 1.3)]
C = {"V0": dict(), "D-hazard": dict(hazard="D")}
for qe in (.02, .05, .1):
    C[f"quant{qe}"] = dict(noise="quant", qeta=qe); C[f"quant{qe}+D-hazard"] = dict(noise="quant", qeta=qe, hazard="D")
res = {}
for nm, kw in C.items():
    assert leak(lambda z: run_hare_r(z, .05, 1., **kw))
    sc = {ak: bench(lambda s: run_hare_r(s[0], *ak, **kw)) for ak in AK}; ak = min(sc, key=lambda q: sc[q][0])
    res[nm] = dict(ak=ak, mean=sc[ak][0], calm=sc[ak][1], per=sc[ak][2]); print(f"{nm:22s} dev mean {sc[ak][0]:.3f} calm {sc[ak][1]:.3f} a,k={ak}", flush=True)
best = min(res, key=lambda q: res[q]["mean"])
wins = sum(p < b for p, b in zip(res[best]["per"], bo["res"][2])); print(f"best {best}: beats BOCPD in {wins}/{len(DEV)} dev worlds")
json.dump(dict(bocpd=bo["knobs"], bocpd_res=bo["res"][:2], res={k: dict(v, ak=list(v["ak"])) for k, v in res.items()}), open("round1.json", "w"), indent=1)
