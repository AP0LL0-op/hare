import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diag3 import bench2
from agent15 import run_bank_neural
B = json.load(open("results/bocpd_best.json")); part = int(sys.argv[1]); out = {}
base = dict(K=5, nu0=10., outlier=False, hs=.7, beta=1., T=.3)
grid = [("M4 frozen", {}), ("gauss", dict(lik="gauss")), ("leaky h tau100", dict(hazard="leaky", htau=100.)), ("leaky h tau300", dict(hazard="leaky", htau=300.)),
        ("gauss+leaky300", dict(lik="gauss", hazard="leaky", htau=300.)), ("gauss+leaky300 eps.02", dict(lik="gauss", hazard="leaky", htau=300., eps=.02)),
        ("gauss+leaky300 eps.05", dict(lik="gauss", hazard="leaky", htau=300., eps=.05)), ("gauss+leaky300 eps.1", dict(lik="gauss", hazard="leaky", htau=300., eps=.1)),
        ("gauss+leaky300 eps.2", dict(lik="gauss", hazard="leaky", htau=300., eps=.2))]
for nm, kw in grid[part::2]:
    per, cal = bench2(lambda s: run_bank_neural(s[0], **base, **kw)); w = sum(p < q for p, q in zip(per, B["per"]))
    out[nm] = dict(per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=w)
    print(f"{nm:24s} {np.mean(per):.3f} calm {np.nanmean(cal):.3f} wins vs BOCPD {w}/27", flush=True)
json.dump(out, open(f"results/round12_{part}.json", "w"))
