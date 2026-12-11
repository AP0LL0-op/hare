import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from diag3 import bench2
from agent3 import run_bocpd
part = int(sys.argv[1]); out = {}
A0 = [(1.,), (5., 20.)][part]
for a0 in A0:
    for h in (.01, .02, .04):
        for sd in (10., 20., 35.):
            b0 = a0 * sd * sd                      # prior mean of variance ~ sd^2 for any a0
            per, cal = bench2(lambda s: run_bocpd(s[0], h=h, a0=a0, b0=b0)); out[f"{h},{sd},{a0}"] = dict(per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)))
            print(h, sd, a0, f"{np.mean(per):.3f} calm {np.nanmean(cal):.3f}", flush=True)
json.dump(out, open(f"bocpd_tune{part}.json", "w"))
