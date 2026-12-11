import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from diag3 import bench2
from agent13 import run_bank
B = json.load(open("bocpd_best.json")); part = int(sys.argv[1]); out = {}
grid = [dict(K=K, nu0=nu, outlier=False, hs=h) for K in (3, 5, 8) for nu in (5., 10., 20.) for h in (.35, .5, .7)]
grid += [dict(K=5, nu0=10., outlier=True, hs=.5, o0=.005, c0=100.), dict(K=5, nu0=10., outlier=True, hs=.7, o0=.005, c0=100.)]
for kw in grid[part::2]:
    per, cal = bench2(lambda s: run_bank(s[0], **kw)); w = sum(p < b for p, b in zip(per, B["per"])); wc = sum(p < b for p, b in zip(cal, B["cal"]))
    nm = str(kw); out[nm] = dict(per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=w, cwins=wc)
    print(f"{nm:75s} {np.mean(per):.3f} calm {np.nanmean(cal):.3f} wins {w}/27 calm-wins {wc}/27", flush=True)
json.dump(out, open(f"round10_{part}.json", "w"))
