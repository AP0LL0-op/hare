"""M1f: dev ranking of candidates, then ONE chosen candidate scored on held-out G1-G5 (plan: claude/m1f-plan.md)."""
import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sim1 import world, run_rbo, score, R
from agent3 import run_bocpd, world_regime
from agent4 import run_hare_v, world_new

def wf(n, rng, sig, h, switch=None, regime=None, ramp=None):
    mu = np.empty(n); x = np.empty(n); cp = np.zeros(n, bool); s = np.empty(n); m = rng.uniform(0, R); cp[0] = True
    for t in range(n):
        s[t] = (switch[0] if (t // switch[2]) % 2 == 0 else switch[1]) if switch else (ramp[0] + (ramp[1] - ramp[0]) * t / (n - 1) if ramp else sig)
        hh = h; out = False
        if regime:
            clean = (t // regime[0]) % 2 == 0; hh = regime[1] if clean else regime[2]; out = (not clean) and rng.random() < regime[3]
        if t > 0 and rng.random() < hh: m = rng.uniform(0, R); cp[t] = True
        mu[t] = m; x[t] = rng.uniform(0, R) if out else float(np.clip(rng.normal(m, s[t]), 0, R))
    return x, mu, cp, s
ms = lambda f, S: np.mean([score(f(s), s[1], s[2]) for s in S], 0)


# development worlds (all seen kinds, new seeds 200000+)
gens = [lambda r, c=c: world(c[0], 400, r, c[1], c[2]) for c in [("cp", 10., .05), ("cp", 10., .15), ("cp", 25., .05), ("cp", 25., .15), ("noise_switch", 15., .1), ("mixed", 15., .05)]]
gens += [lambda r: world_regime(400, r)] + [lambda r, w=w: world_new(w, 400, r) for w in ("N1", "N2", "N3", "N4", "N5")]
gens += [lambda r, p=p: wf(400, r, *p) for p in [(5., .05), (5., .15), (40., .05), (40., .15)]] + [lambda r: wf(400, r, None, .08, switch=(5., 40., 200))]
DEV = [[g(np.random.default_rng(200000 + 1000 * j + i)) for i in range(12)] for j, g in enumerate(gens)]
