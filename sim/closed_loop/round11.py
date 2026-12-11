import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from diag3 import bench2
from agent14 import run_bank_local
from dev_bench import DEV
B = json.load(open("bocpd_best.json")); part = int(sys.argv[1]); out = {}
kw0 = dict(K=5, nu0=10., outlier=False, hs=.7)
grid = [(b, T) for b in (1., .5, .2) for T in (0., .3, 1.)][part::2]
for b, T in grid:
    f = lambda s: run_bank_local(s[0], beta=b, T=T, **kw0)
    per, cal = bench2(f); w = sum(p < q for p, q in zip(per, B["per"]))
    mis = np.mean([run_bank_local(s[0], beta=b, T=T, log=True, **kw0)[2] for S in DEV for s in S[:2]])
    out[f"{b},{T}"] = dict(per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=w, mismatch=float(mis))
    print(f"beta {b} T {T}: {np.mean(per):.3f} calm {np.nanmean(cal):.3f} wins {w}/27 | winner != min-weight unit on {100*mis:.1f}% of trials", flush=True)
json.dump(out, open(f"round11_{part}.json", "w"))
