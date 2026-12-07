import sys, json, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/r94"; sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/bc/r84")
import data84 as D, swap94 as M
P = D.load_all(); SETS = D.SETS; KS = ("a", "th", "floor", "pi0")
GU = json.load(open("/home/claude/bc/d91/knobs91.json"))["G"]["U"]
def J1(x):
    w, i = x; p = P[w][i]; return dict(w=w, id=p["id"], **{v: M.fit(p, v) for v in M.VS})
def J2(x):
    w, i, PK = x; p = P[w][i]; out = dict(w=w, id=p["id"], h=M.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist())
    for v in M.VS:
        rng = np.random.default_rng(9400 + 1000*SETS.index(w) + i); out["one_" + v] = M.sim(p, GU, v, rng).tolist(); out["pop_" + v] = M.sim(p, PK[v][w], v, rng).tolist()
    return out
if __name__ == "__main__":
    J = [(w, i) for w in SETS for i in range(len(P[w]))]
    with Pool(2) as pool: R = pool.map(J1, J, chunksize=8)
    json.dump(R, open(f"{HERE}/fits94.json", "w")); print("fits done", {v: round(sum(r[v]["bic"] for r in R)) for v in M.VS}, flush=True)
    PK = {v: {w: {k: float(np.median([r[v][k] for r in R if r["w"] == w])) for k in KS} for w in SETS} for v in M.VS}
    json.dump(dict(GU=GU, PK=PK), open(f"{HERE}/knobs94.json", "w"), indent=1)
    with Pool(2) as pool: S = pool.map(J2, [(w, i, PK) for w, i in J], chunksize=8)
    json.dump(S, open(f"{HERE}/sims94.json", "w")); print("sims done", flush=True)
