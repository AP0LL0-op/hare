"""M1g run (plan: claude/m1g-plan.md)."""
import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sim1 import world, run_rbo, score, R
from agent3 import run_bocpd, world_regime
from agent4 import world_new
from agent6 import run_hare_x
from agent7 import run_hare_m
from run6_worlds import wf, DEV, ms

x0 = world("cp", 400, np.random.default_rng(5), 10., .1)[0]
assert np.allclose(run_hare_m(x0, .05, 1., meta=False), run_hare_x(x0, .05, 1.)), "meta-off != V0"
dev_mean = lambda f: float(np.mean([ms(f, S)[0] for S in DEV]))
AK = [(a, k) for a in (0., .02, .05, .1) for k in (.8, 1., 1.3)]
v0 = {ak: dev_mean(lambda s: run_hare_m(s[0], *ak, meta=False)) for ak in AK}; ak0 = min(v0, key=v0.get)
mm = {(a, k, c): dev_mean(lambda s: run_hare_m(s[0], a, k, c=c)) for a, k in AK for c in (.3, .5, 1.)}; akc = min(mm, key=mm.get)
print(f"dev: V0 {v0[ak0]:.3f} a,k={ak0} | M {mm[akc]:.3f} a,k,c={akc}", flush=True)

H = {"H1_switch6-35_h.05": lambda r: wf(400, r, None, .05, switch=(6., 35., 120)),
     "H2_ramp8-40_h.05": lambda r: wf(400, r, None, .05, ramp=(8., 40.)),
     "H3_s25_h.05": lambda r: wf(400, r, 25., .05),
     "H4_regime70_s20": lambda r: wf(400, r, 20., None, regime=(70, .1, .02, .2)),
     "H5_s50_h.15": lambda r: wf(400, r, 50., .15)}
TE = {w: [g(np.random.default_rng(400000 + 1000 * j + i)) for i in range(40)] for j, (w, g) in enumerate(H.items())}
xx = TE["H1_switch6-35_h.05"][0][0]; yy = xx.copy(); yy[200] += 99
assert run_hare_m(xx, *akc[:2], c=akc[2])[200] == run_hare_m(yy, *akc[:2], c=akc[2])[200], "leak"
L = {"V0": lambda s: run_hare_m(s[0], *ak0, meta=False), "M": lambda s: run_hare_m(s[0], akc[0], akc[1], c=akc[2]),
     "BOCPD": lambda s: run_bocpd(s[0], h=.02, b0=25.), "RBO_blind": lambda s: run_rbo(s[0], np.full(400, 15.), .1)}
out = {}
for w, S in TE.items():
    out[w] = {nm: [round(float(v), 2) for v in ms(f, S)] for nm, f in L.items()}
    if w in ("H1_switch6-35_h.05", "H2_ramp8-40_h.05", "H3_s25_h.05", "H5_s50_h.15"):
        hh = .15 if w.startswith("H5") else .05
        out[w]["RBO_told_ceiling"] = [round(float(v), 2) for v in ms(lambda s: run_rbo(s[0], s[3], hh), S)]
    print(w); [print(f"   {nm:16s} {r}") for nm, r in out[w].items()]
mean = {nm: round(float(np.mean([out[w][nm][0] for w in TE])), 3) for nm in L}
print("\nheld-out mean:", mean)
worst = max((out[w]["M"][0] / out[w]["V0"][0] - 1) * 100 for w in TE); print(f"worst M vs V0 on any world: {worst:+.1f}%")
json.dump(dict(dev=dict(V0=[ak0, v0[ak0]], M=[akc, mm[akc]]), test=out, mean=mean, worst_pct=worst), open("results7.json", "w"), indent=1)
