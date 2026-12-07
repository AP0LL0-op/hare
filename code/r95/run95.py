import sys, json, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/r95"; sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/bc/r84")
import data84 as D, swap95 as M
P = D.load_all(); SETS = D.SETS; KS = ("a", "th", "floor", "pi0"); VS = ("AS", "DWU")
GU = json.load(open("/home/claude/bc/d91/knobs91.json"))["G"]["U"]
def J1(x): w, i = x; p = P[w][i]; return dict(w=w, id=p["id"], **{v: M.fit(p, v) for v in VS})
def J2(x):
    w, i, PK = x; p = P[w][i]; rng = np.random.default_rng(9500 + 1000*SETS.index(w) + i)
    return dict(w=w, id=p["id"], one_AS=M.sim(p, GU, "AS", rng).tolist(), pop_AS=M.sim(p, PK[w], "AS", rng).tolist())
if __name__ == "__main__":
    J = [(w, i) for w in SETS for i in range(len(P[w]))]
    with Pool(2) as pool: R = pool.map(J1, J, chunksize=8)
    json.dump(R, open(f"{HERE}/fits95.json", "w")); print("fits done", {v: round(sum(r[v]["bic"] for r in R)) for v in VS}, flush=True)
    PK = {w: {k: float(np.median([r["AS"][k] for r in R if r["w"] == w])) for k in KS} for w in SETS}
    json.dump(dict(GU=GU, PK=PK), open(f"{HERE}/knobs95.json", "w"), indent=1)
    with Pool(2) as pool: S = pool.map(J2, [(w, i, PK) for w, i in J], chunksize=8)
    json.dump(S, open(f"{HERE}/sims95.json", "w")); print("sims done", flush=True)
