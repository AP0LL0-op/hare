import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diag3 import bench2
from agent16 import run_bank_spiking
from dev_bench import leak
part = int(sys.argv[1]); out = {}
base = dict(Ns=300., nu0=5., hs=.5, alpha=.5)
A = dict(inp="exact", post="exact", noise="sums", recruit="weight", smooth=True)
grid = [("B1 frozen", {})] + [(f"B1 + {k}={v}", {k: v}) for k, v in A.items()] + [("all rung-A swaps", A), ("all swaps except smooth", {k: v for k, v in A.items() if k != "smooth"})]
assert leak(lambda z: run_bank_spiking(z, **base, **A))
for nm, kw in grid[part::2]:
    per, cal = bench2(lambda s: run_bank_spiking(s[0], **base, **kw))
    out[nm] = dict(per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)))
    print(f"{nm:32s} {np.mean(per):.3f} calm {np.nanmean(cal):.3f}", flush=True)
json.dump(out, open(f"results/round17_{part}.json", "w"))
