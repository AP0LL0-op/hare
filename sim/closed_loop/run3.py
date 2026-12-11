"""M1c scoreboard: HARE-tau (commit share learned at several speeds, or off) vs told / blind / learning Bayesians."""
import sys, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sim1 import world, run_rbo, score, R
from agent3 import run_hare_tau, run_bocpd, world_regime

CONDS = [("cp", 10., .05), ("cp", 10., .15), ("cp", 25., .05), ("cp", 25., .15), ("noise_switch", 15., .1), ("mixed", 15., .05), ("regime", 15., None)]
AK = [(a, k) for a in (0., .02, .05, .1) for k in (.8, 1., 1.3)]
QE = (.015, .05, .1, .2)
def mk(kind, sig, h, seed0, m):
    return [world_regime(400, np.random.default_rng(seed0 + i)) if kind == "regime" else world(kind, 400, np.random.default_rng(seed0 + i), sig, h) for i in range(m)]
def ms(f, S): return np.mean([score(f(s), s[1], s[2]) for s in S], 0)
def leak(f):
    x, mu, cp, sg = world("cp", 400, np.random.default_rng(3), 10., .1); y = x.copy(); y[200] += 99
    return f(x)[200] == f(y)[200]
assert leak(lambda z: run_hare_tau(z, .05, 1.)) and leak(lambda z: run_bocpd(z)), "look-ahead leak"

board = {}
for ci, (kind, sig, h) in enumerate(CONDS):
    name = f"{kind}_s{int(sig)}_h{h}"
    tr = mk(kind, sig, h, 1000 + 100 * ci, 15); te = mk(kind, sig, h, 50000 + 1000 * ci, 40)
    a1, k1 = min(AK, key=lambda ak: ms(lambda s: run_hare_tau(s[0], *ak, q_fixed=1.), tr)[0])
    a2, k2, qe = min(((a, k, q) for a, k in AK for q in QE), key=lambda c: ms(lambda s: run_hare_tau(s[0], c[0], c[1], q_eta=c[2]), tr)[0])
    told = (lambda s: run_rbo(s[0], s[3], h)) if h is not None else None
    res = {
        "HARE_tau_learnedq": ms(lambda s: run_hare_tau(s[0], a2, k2, q_eta=qe), te),
        "HARE_tau_q1": ms(lambda s: run_hare_tau(s[0], a1, k1, q_fixed=1.), te),
        "RBO_told": ms(told, te) if told else [np.nan] * 3,
        "RBO_blind": ms(lambda s: run_rbo(s[0], np.full(400, R / 20.), .1), te),
        "BOCPD_learns_noise": ms(lambda s: run_bocpd(s[0]), te),
    }
    board[name] = dict(tuned=dict(learnedq=[a2, k2, qe], q1=[a1, k1]), res={k: [round(float(v), 2) for v in r] for k, r in res.items()})
    print(name, "| learned-q a,k,q_eta =", (a2, k2, qe), flush=True)
    for k, r in board[name]["res"].items(): print(f"   {k:20s} {r}")
json.dump(board, open("results3.json", "w"), indent=1)
