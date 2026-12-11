"""Shared development benchmark for M2 rounds: all seen world types (DEV from run6_worlds + the N/F/G/H sets with new seeds)."""
import sys, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sim1 import world, run_rbo, score, R
from agent3 import run_bocpd, world_regime
from agent4 import world_new
from run6_worlds import wf, ms
gens = [lambda r, c=c: world(c[0], 400, r, c[1], c[2]) for c in [("cp", 10., .05), ("cp", 10., .15), ("cp", 25., .05), ("cp", 25., .15), ("noise_switch", 15., .1), ("mixed", 15., .05)]]
gens += [lambda r: world_regime(400, r)] + [lambda r, w=w: world_new(w, 400, r) for w in ("N1", "N2", "N3", "N4", "N5")]
gens += [lambda r, p=p: wf(400, r, *p) for p in [(5., .05), (5., .15), (40., .05), (40., .15)]] + [lambda r: wf(400, r, None, .08, switch=(5., 40., 200))]
gens += [lambda r: wf(400, r, 20., .03), lambda r: wf(400, r, 60., .1), lambda r: wf(400, r, None, .06, switch=(8., 30., 150)),
         lambda r: wf(400, r, 30., None, regime=(80, .1, .02, .2)), lambda r: wf(400, r, 12., .2)]
gens += [lambda r: wf(400, r, None, .05, switch=(6., 35., 120)), lambda r: wf(400, r, None, .05, ramp=(8., 40.)), lambda r: wf(400, r, 25., .05),
         lambda r: wf(400, r, 20., None, regime=(70, .1, .02, .2)), lambda r: wf(400, r, 50., .15)]
DEV = [[g(np.random.default_rng(500000 + 1000 * j + i)) for i in range(10)] for j, g in enumerate(gens)]
def calm(P, mu, cp):
    since = np.zeros(len(mu), int); c = 0
    for t in range(len(mu)): c = 0 if cp[t] else c + 1; since[t] = c
    m = since > 20; return float(np.abs(P - mu)[m].mean()) if m.any() else np.nan
def bench(f):
    per = [float(np.mean([score(f(s), s[1], s[2])[0] for s in S])) for S in DEV]
    cal = float(np.nanmean([np.nanmean([calm(f(s), s[1], s[2]) for s in S]) for S in DEV]))
    return float(np.mean(per)), cal, per
def leak(f):
    x = DEV[3][0][0]; y = x.copy(); y[200] += 99; return f(x)[200] == f(y)[200]
_bo = {}
def bocpd_dev():
    if not _bo:
        G = [(h, b) for h in (.01, .02, .05) for b in ((R / 60.) ** 2, (R / 20.) ** 2)]
        sc = {g: bench(lambda s, g=g: run_bocpd(s[0], h=g[0], b0=g[1]))[0] for g in G}
        g = min(sc, key=sc.get); _bo.update(dict(knobs=g, res=bench(lambda s: run_bocpd(s[0], h=g[0], b0=g[1]))))
    return _bo
