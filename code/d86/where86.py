"""D86 exploratory (post hoc): where in the session does the t test's fit gain over NT sit? Per-trial log-lik difference at each person's best knobs."""
import sys, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D, swap84 as M, expl84 as X
PS = M.PS; P = D.load_all(); SETS = D.SETS
F = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/r84/fits84b.json"))}; K = {(r["w"], r["id"]): r["kNT"] for r in json.load(open("raw86.json"))}
def ll(p, kn, lr):
    a = kn["a"]; sh, hh, qt, r = lr; Mm = PS.lik(p, a, sh, qt, r, hard=True)[kn["pi0"]]
    return Mm[list(M.TP).index(kn["th"]), list(M.F0).index(kn["floor"])]
def J(x):
    w, i = x; p = P[w][i]; kN = F[(w, p["id"])]["N"]; kT = K[(w, p["id"])]
    d = ll(p, kN, M.N.learn(p, kN["a"])) - ll(p, kT, X.learn_X(p, kT["a"], "NT")); z = np.abs(p["d"])/p["sig"]; n = len(d)
    out = {}
    for lab, m in (("first30", np.arange(n) < 30), ("31-100", (np.arange(n) >= 30) & (np.arange(n) < 100)), ("101+", np.arange(n) >= 100)):
        for zl, zm in (("z<2", z < 2), ("2-4", (z >= 2) & (z < 4)), ("z>=4", z >= 4)): out[lab + "|" + zl] = float(d[m & zm].sum())
    return out
if __name__ == "__main__":
    with Pool(2) as pool: R = pool.map(J, [(w, i) for w in SETS for i in range(len(P[w]))], chunksize=8)
    T = {k: sum(r[k] for r in R) for k in R[0]}; tot = sum(T.values())
    json.dump(dict(cells=T, total=tot), open("where86.json", "w"), indent=1)
    print("total ll gain (t over Gaussian):", round(tot), "≈ BIC", round(-2*tot))
    for k, v in T.items(): print(f"{k:16s} {v:9.0f}  ({100*v/tot:5.1f}%)")
