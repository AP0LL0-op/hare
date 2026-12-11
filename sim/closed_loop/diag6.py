"""Research: where does the spiking bank's synaptic-storage gap come from? Dev worlds, no fixes."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diag3 import bench2
from agent16 import run_bank_spiking
from dev_bench import leak
part = int(sys.argv[1]); out = {}
base = dict(Ns=300., alpha=.5, nu0=5., hs=.5, htau=300., recruit="weight")
grid = [("B1.2 frozen", {}), ("exact mean readout", dict(com_mode="exact")), ("scalar Gaussian likelihood", dict(lik_mode="scalar")),
        ("both", dict(com_mode="exact", lik_mode="scalar")), ("both + exact posterior + exact input", dict(com_mode="exact", lik_mode="scalar", post="exact", inp="exact")),
        ("both + exact posterior", dict(com_mode="exact", lik_mode="scalar", post="exact"))]
for nm, kw in grid[part::2]:
    assert leak(lambda z: run_bank_spiking(z, **base, **kw))
    per, cal = bench2(lambda s: run_bank_spiking(s[0], **base, **kw)); out[nm] = dict(per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)))
    print(f"{nm:40s} {np.mean(per):.3f} calm {np.nanmean(cal):.3f}", flush=True)
json.dump(out, open(f"results/diag6_{part}.json", "w"))
