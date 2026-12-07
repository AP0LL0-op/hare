"""D91 exploratory (post hoc): is E25's shared-knob behavior loss the floor median (.3 vs .5)? Re-simulate E25 with U's shared knobs (floor .5)."""
import sys, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/home/claude/bc/d91"); sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D, swap91 as M
P = D.load_all(); SETS = D.SETS; G = json.load(open("knobs91.json"))["G"]["U"]
def J(x):
    w, i = x; p = P[w][i]; rng = np.random.default_rng(9100 + 1000*SETS.index(w) + i)
    return dict(w=w, id=p["id"], one_E25u=M.sim(p, G, "E25", rng).tolist())
if __name__ == "__main__":
    with Pool(2) as pool: R = pool.map(J, [(w, i) for w in SETS for i in range(len(P[w]))], chunksize=8)
    S = {(r["w"], r["id"]): r for r in json.load(open("sims91.json"))}
    for r in R: S[(r["w"], r["id"])]["one_E25u"] = r["one_E25u"]
    def g(rs, key, w):
        nc = 24 if w in ("controls", "2019") else 12
        return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:nc])*100)
    by = {w: [v for k, v in S.items() if k[0] == w] for w in SETS}
    for key in ("one_U", "one_E25", "one_E25u"): print(key, round(np.mean([g(by[w], key, w) for w in SETS[:7]]), 2))
    rng = np.random.default_rng(911); bs = []
    for _ in range(1000):
        B = {w: [by[w][j] for j in rng.integers(0, len(by[w]), len(by[w]))] for w in SETS[:7]}
        bs.append(np.mean([g(B[w], "one_E25u", w) - g(B[w], "one_U", w) for w in SETS[:7]]))
    print("E25 with U's shared knobs minus U: CI", np.percentile(bs, [2.5, 97.5]).round(2))
