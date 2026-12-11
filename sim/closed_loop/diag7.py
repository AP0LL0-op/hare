import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diag3 import bench2
from agent16 import run_bank_spiking
part = int(sys.argv[1]); out = {}
EX = dict(com_mode="exact", lik_mode="scalar", post="exact", inp="exact", recruit="weight", htau=300., alpha=.5, Ns=300.)
grid = [("exact-all, nu0 10 hs .7, noise sums", dict(nu0=10., hs=.7, noise="sums")),
        ("exact-all, nu0 10 hs .7, noise leaky", dict(nu0=10., hs=.7)),
        ("exact-all, nu0 5 hs .5, noise sums", dict(nu0=5., hs=.5, noise="sums")),
        ("B1.2 spiking, noise sums", dict(com_mode="synaptic", lik_mode="synaptic", post="spikes", inp="spikes", nu0=5., hs=.5, noise="sums")),
        ("B1.2 spiking, nu0 10 hs .7, noise sums", dict(com_mode="synaptic", lik_mode="synaptic", post="spikes", inp="spikes", nu0=10., hs=.7, noise="sums")),
        ("exact-all, nu0 10 hs .7, sums, eta_s .02 Tn .3", dict(nu0=10., hs=.7, noise="sums", eta_s=.02))]
for nm, kw in grid[part::2]:
    k = {**EX, **kw}
    per, cal = bench2(lambda s: run_bank_spiking(s[0], **k)); out[nm] = dict(per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)))
    print(f"{nm:48s} {np.mean(per):.3f} calm {np.nanmean(cal):.3f}", flush=True)
json.dump(out, open(f"results/diag7_{part}.json", "w"))
