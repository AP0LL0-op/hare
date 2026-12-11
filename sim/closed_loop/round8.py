import sys, json, numpy as np, itertools
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from diag3 import bench2, NAMES
from agent13 import run_bank
core = json.load(open("diag3_core.json")); B = core["BOCPD"]; Hh = core["HARE"]
print("BOCPD %.3f calm %.3f | HARE1 %.3f calm %.3f" % (np.mean(B[0]), np.nanmean(B[1]), np.mean(Hh[0]), np.nanmean(Hh[1])))
out = {}
grid = [dict(K=K, nu0=nu, outlier=o) for K in (3, 5, 8) for nu in (2., 10.) for o in (True, False)]
for kw in grid:
    per, cal = bench2(lambda s: run_bank(s[0], **kw)); w = sum(p < b for p, b in zip(per, B[0]))
    nm = str(kw); out[nm] = dict(per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=w)
    print(f"{nm:45s} {np.mean(per):.3f} calm {np.nanmean(cal):.3f} wins {w}/27", flush=True)
json.dump(out, open("round8.json", "w"))
