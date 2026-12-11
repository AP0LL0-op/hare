import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diag3 import bench2
from agent17 import run_bank_integrate
B = json.load(open("results/bocpd_best.json")); part = int(sys.argv[1]); out = {}
grid = [dict(mode=m, Ns=ns, nu0=nu, hs=h) for (m, ns) in (("noisy", 300.), ("noisy", 1000.), ("exact", 300.)) for nu in (5., 10.) for h in (.5, .7)]
for kw in grid[part::2]:
    per, cal = bench2(lambda s: run_bank_integrate(s[0], **kw)); w = sum(p < q for p, q in zip(per, B["per"]))
    out[str(kw)] = dict(per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=w)
    print(f"{str(kw):60s} {np.mean(per):.3f} calm {np.nanmean(cal):.3f} wins {w}/27", flush=True)
json.dump(out, open(f"results/round16_{part}.json", "w"))
