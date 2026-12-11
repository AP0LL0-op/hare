import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diag3 import bench2
from agent18 import run_bank1
B = json.load(open("results/bocpd_best.json")); part = int(sys.argv[1]); out = {}
FULL = dict(inp="spikes", lik="synaptic", post="spikes")
grid = [("rate bank (all off)", {}), ("+ spike input", dict(inp="spikes")), ("+ synaptic likelihood", dict(lik="synaptic")), ("+ spike posterior", dict(post="spikes")),
        ("full spiking", FULL), ("full spiking, leaky noise", dict(FULL, noise="leaky")), ("full spiking, posterior-scaled learning", dict(FULL, gain="posterior")),
        ("full spiking, Ns 1000", dict(FULL, Ns=1000.)), ("full spiking, nu0 5 hs .5", dict(FULL, nu0=5., hs=.5)), ("full spiking, Ns 100", dict(FULL, Ns=100.))]
for nm, kw in grid[part::2]:
    per, cal = bench2(lambda s: run_bank1(s[0], **kw)); w = sum(p < q for p, q in zip(per, B["per"]))
    out[nm] = dict(kw=kw, per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=w)
    print(f"{nm:42s} {np.mean(per):.3f} calm {np.nanmean(cal):.3f} wins {w}/27", flush=True)
json.dump(out, open(f"results/round19_{part}.json", "w"))
