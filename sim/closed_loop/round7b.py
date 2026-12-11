import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from dev_bench import bench, leak, bocpd_dev
from agent10 import run_hare_u
from agent11 import run_hare2
bo = bocpd_dev(); out = {}
def mix(x, f1, f2, rate=.2):
    p1, p2 = f1(x), f2(x); P = np.empty(len(x)); e1 = e2 = 1.
    for t in range(len(x)):
        w = e2 / (e1 + e2); P[t] = w * p1[t] + (1 - w) * p2[t]
        e1 += rate * (abs(x[t] - p1[t]) - e1); e2 += rate * (abs(x[t] - p2[t]) - e2)
    return P
for s1 in (.1, .03):
    for a2 in (.1, .06, .03):
        for k2 in (1., 1.3):
            f1 = lambda x, s1=s1: run_hare_u(x, s1, 1., unc="bg", meta=True, mc=1., eta_max=.1, adapt=True, eta_a=.02)
            f2 = lambda x, a2=a2, k2=k2: run_hare2(x, a2, k2)
            f = lambda x, f1=f1, f2=f2: mix(x, f1, f2)
            m, c, per = bench(lambda s: f(s[0])); w = sum(p < b for p, b in zip(per, bo["res"][2]))
            out[f"{s1},{a2},{k2}"] = dict(mean=m, calm=c, per=per, wins=w); print(s1, a2, k2, f"{m:.3f} calm {c:.3f} wins {w}/27", flush=True)
json.dump(out, open("round7b.json", "w"))
