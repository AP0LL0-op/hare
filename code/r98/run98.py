import sys, json, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/r98"; sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/bc/r84")
import data84 as D, swap98 as M
P = D.load_all(); SETS = D.SETS; KS = ("a", "th", "floor", "pi0")
GU = json.load(open("/home/claude/bc/d91/knobs91.json"))["G"]["U"]
FC = {(t["w"], t["id"]): t["fit"] for t in json.load(open("/home/claude/bc/d90/t1.json")) if "fit" in t}
def J1(x): w, i = x; p = P[w][i]; return dict(w=w, id=p["id"], **{v: M.fit(p, v) for v in M.V})
def J2(x):
    w, i, best, F = x; p = P[w][i]; k = (w, p["id"]); out = dict(w=w, id=p["id"])
    for v in best:
        kn = {q: F[k][v][q] for q in KS}; rng = np.random.default_rng(9600 + 1000*SETS.index(w) + i); out["own_" + v] = M.sim(p, kn, v, rng).tolist(); out["k_" + v] = kn
        rng = np.random.default_rng(9800 + 1000*SETS.index(w) + i); out["one_" + v] = M.sim(p, GU, v, rng).tolist()
    fc = FC[k]; kn = {q: fc[q] for q in KS}; rng = np.random.default_rng(9600 + 1000*SETS.index(w) + i)
    out["own_FC"] = M.sim(p, kn, "FC", rng, c=fc["c"]).tolist(); out["k_FC"] = dict(kn, c=fc["c"])
    return out
if __name__ == "__main__":
    J = [(w, i) for w in SETS for i in range(len(P[w]))]
    with Pool(2) as pool: R = pool.map(J1, J, chunksize=8)
    json.dump(R, open(f"{HERE}/fits98.json", "w")); tot = {v: round(sum(r[v]["bic"] for r in R)) for v in M.V}
    b1 = min(("Q1_60", "Q1_70", "Q1_80"), key=tot.get); b2 = min(("Q2_22", "Q2_25", "Q2_28"), key=tot.get); print("fits done", tot, b1, b2, flush=True)
    F = {(r["w"], r["id"]): r for r in R}
    with Pool(2) as pool: S = pool.map(J2, [(w, i, (b1, b2), F) for w, i in J], chunksize=8)
    json.dump(dict(best=[b1, b2], S=S), open(f"{HERE}/sims98.json", "w")); print("sims done", flush=True)
