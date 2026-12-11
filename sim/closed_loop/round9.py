import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from diag3 import bench2
from agent13 import run_bank
from dev_bench import leak
B = json.load(open("diag3_core.json"))["BOCPD"]; out = {}
assert leak(lambda z: run_bank(z, hs=.4, noise_fast=1.))
grid = [dict(K=5, nu0=10., outlier=o, hs=h) for o in (True, False) for h in (.25, .5)] + [dict(K=5, nu0=10., outlier=True, hs=.5, noise_fast=1.), dict(K=5, nu0=10., outlier=True, hs=.5, ncap=60.)]
for kw in grid:
    per, cal = bench2(lambda s: run_bank(s[0], **kw)); w = sum(p < b for p, b in zip(per, B[0])); wc = sum(p < b for p, b in zip(cal, B[1]))
    nm = str(kw); out[nm] = dict(per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=w)
    print(f"{nm:70s} {np.mean(per):.3f} calm {np.nanmean(cal):.3f} wins {w}/27 calm-wins {wc}/27", flush=True)
json.dump(out, open("round9.json", "w"))
