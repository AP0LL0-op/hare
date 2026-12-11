import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diag3 import bench2
from agent18 import run_bank1
from dev_bench import leak
B = json.load(open("results/bocpd_best.json")); part = int(sys.argv[1]); out = {}
assert leak(lambda z: run_bank1(z, inp="spikes", lik="bump", post="spikes"))
FB = dict(inp="spikes", lik="bump", post="spikes")
grid = [("+ bump likelihood only", dict(lik="bump")), ("full spiking, bump", FB), ("full spiking, bump, Ns 100", dict(FB, Ns=100.)), ("full spiking, bump, nu0 5 hs .5", dict(FB, nu0=5., hs=.5))]
for nm, kw in grid[part::2]:
    per, cal = bench2(lambda s: run_bank1(s[0], **kw)); w = sum(p < q for p, q in zip(per, B["per"]))
    out[nm] = dict(kw=kw, per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=w)
    print(f"{nm:38s} {np.mean(per):.3f} calm {np.nanmean(cal):.3f} wins {w}/27", flush=True)
json.dump(out, open(f"results/round20_{part}.json", "w"))
