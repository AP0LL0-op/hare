import sys, os, json, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/r89"; sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/bc/r84")
import data84 as D, swap89 as M
P = D.load_all(); SETS = D.SETS; KS = ("a", "th", "floor", "pi0")
F84 = {(r["w"], r["id"]): r["N"] for r in json.load(open("/home/claude/bc/r84/fits84b.json"))}
def J1(x): w, i = x; p = P[w][i]; return dict(w=w, id=p["id"], N=F84[(w, p["id"])], **{v: M.fit(p, v) for v in ("PF", "PFh", "PF2")})
def J2(x):
    w, i, G, PK = x; p = P[w][i]; out = dict(w=w, id=p["id"], h=M.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist())
    for v in ("N", "PF"):
        rng = np.random.default_rng(8900 + 1000*SETS.index(w) + i)
        out["one_" + v] = M.sim(p, G[v], v, rng).tolist(); out["pop_" + v] = M.sim(p, PK[v][w], v, rng).tolist()
    return out
if __name__ == "__main__":
    J = [(w, i) for w in SETS for i in range(len(P[w]))]
    with Pool(2) as pool: R = pool.map(J1, J, chunksize=8)
    json.dump(R, open(f"{HERE}/fits89.json", "w")); print("fits done", flush=True)
    G = {v: {k: float(np.median([r[v][k] for r in R if r["w"] == "controls"])) for k in KS} for v in ("N", "PF")}
    PK = {v: {w: {k: float(np.median([r[v][k] for r in R if r["w"] == w])) for k in KS} for w in SETS} for v in ("N", "PF")}
    json.dump(dict(G=G, PK=PK), open(f"{HERE}/knobs89.json", "w"), indent=1)
    with Pool(2) as pool: S = pool.map(J2, [(w, i, G, PK) for w, i in J], chunksize=8)
    json.dump(S, open(f"{HERE}/sims89.json", "w")); print("sims done", flush=True)
