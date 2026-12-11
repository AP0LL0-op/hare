import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from dev_bench import bench, leak, bocpd_dev, DEV
from agent10 import run_hare_u
from agent11 import run_hare2
bo = bocpd_dev()
U1 = lambda x: run_hare_u(x, .1, 1., unc="bg", meta=True, mc=1., eta_max=.1, adapt=True, eta_a=.02)
U2 = lambda x: run_hare2(x, .1, 1.)
def mix(x, rate):
    p1, p2 = U1(x), U2(x); P = np.empty(len(x)); e1 = e2 = 1.
    for t in range(len(x)):
        w = e2 / (e1 + e2) if rate else .5; P[t] = w * p1[t] + (1 - w) * p2[t]
        if rate: e1 += rate * (abs(x[t] - p1[t]) - e1); e2 += rate * (abs(x[t] - p2[t]) - e2)
    return P
out = {}
for nm, f in [("u1", U1), ("2node", U2), ("avg", lambda x: mix(x, 0)), ("mix.05", lambda x: mix(x, .05)), ("mix.2", lambda x: mix(x, .2))]:
    assert leak(f); m, c, per = bench(lambda s: f(s[0])); w = sum(p < b for p, b in zip(per, bo["res"][2]))
    out[nm] = dict(mean=m, calm=c, per=per, wins=w); print(f"{nm:8s} {m:.3f} calm {c:.3f} beats BOCPD {w}/27", flush=True)
print("losses u1:", [i for i, (p, b) in enumerate(zip(out["u1"]["per"], bo["res"][2])) if p >= b])
print("losses 2n:", [i for i, (p, b) in enumerate(zip(out["2node"]["per"], bo["res"][2])) if p >= b])
json.dump(out, open("round7.json", "w"))
