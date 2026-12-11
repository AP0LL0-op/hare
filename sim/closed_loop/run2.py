"""M1b screen: broad grid of fixes, tuned on training sessions, scored on test sessions."""
import sys, json, itertools, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sim1 import world, run_rbo, score, R
from agent2 import run_agent

CONDS = [("cp", 10., .05), ("cp", 10., .15), ("cp", 25., .05), ("cp", 25., .15), ("noise_switch", 15., .1), ("mixed", 15., .05)]
CI = [0, 1, 2, 3, 4, 5]
AK = [(a, k) for a in (.05, .1, .2, .3) for k in (1., 1.3)]
VARIANTS = {f"q0={q0} qeta={qe} confirm={cf}": dict(q0=q0, q_eta=qe, confirm=cf)
            for q0, qe, cf in itertools.product((.5, .7, .9), (.015, .05), (False, True))}

def S(kind, sig, h, seed0, m): return [world(kind, 400, np.random.default_rng(seed0 + i), sig, h) for i in range(m)]
def ms(f, SS): return np.mean([score(f(s), s[1], s[2]) for s in SS], 0)

data = []
for ci, (kind, sig, h) in zip(CI, CONDS):
    data.append((f"{kind}_s{int(sig)}_h{h}", S(kind, sig, h, 1000 + 100 * ci, 15), S(kind, sig, h, 50000 + 1000 * ci, 40), h))

# stage 1 (broad): each variant tuned per world on training data; rank by mean training score across worlds
train = {}
for vn, kw in VARIANTS.items():
    tot = []
    for name, tr, te, h in data:
        tot.append(min(ms(lambda s: run_agent(s[0], a, k, **kw), tr)[0] for a, k in AK))
    train[vn] = float(np.mean(tot))
rank = sorted(train, key=train.get)
print("training ranking (mean MAE across worlds):")
for vn in rank: print(f"  {train[vn]:6.2f}  {vn}")

# stage 2 (dial in): test scores for the baseline variant and the top 3
out = {}
for vn in ["q0=0.5 qeta=0.015 confirm=False"] + [v for v in rank[:3] if v != "q0=0.5 qeta=0.015 confirm=False"]:
    kw = VARIANTS[vn]; out[vn] = {}
    for name, tr, te, h in data:
        a, k = min(AK, key=lambda ak: ms(lambda s: run_agent(s[0], ak[0], ak[1], **kw), tr)[0])
        out[vn][name] = [round(float(v), 2) for v in ms(lambda s: run_agent(s[0], a, k, **kw), te)]
out["RBO_blind"] = {name: [round(float(v), 2) for v in ms(lambda s: run_rbo(s[0], np.full(400, R / 20.), .1), te)] for name, tr, te, h in data}
out["RBO_told"] = {name: [round(float(v), 2) for v in ms(lambda s: run_rbo(s[0], s[3], h), te)] for name, tr, te, h in data}
print("\nTEST (all / after-change 1-5 / stable >20):")
for vn, res in out.items():
    print(vn)
    for name, r in res.items(): print(f"   {name:24s} {r}")
json.dump(dict(train=train, test=out), open("results2.json", "w"), indent=1)
