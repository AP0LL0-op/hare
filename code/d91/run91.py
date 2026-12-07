import sys, os, json, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/d91"; sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/bc/r84")
import data84 as D, swap91 as M
P = D.load_all(); SETS = D.SETS; KS = ("a", "th", "floor", "pi0"); EV = ("E20", "E25", "E30", "E35")
F84 = {(r["w"], r["id"]): r["N"] for r in json.load(open("/home/claude/bc/r84/fits84b.json"))}
def J1(x): w, i = x; p = P[w][i]; return dict(w=w, id=p["id"], U=F84[(w, p["id"])], **{v: M.fit(p, v) for v in EV})
def J2(x):
    w, i, G, PK, vs = x; p = P[w][i]; out = dict(w=w, id=p["id"], h=M.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist())
    for v in vs:
        rng = np.random.default_rng(9100 + 1000*SETS.index(w) + i); out["one_" + v] = M.sim(p, G[v], v, rng).tolist(); out["pop_" + v] = M.sim(p, PK[v][w], v, rng).tolist()
    return out
if __name__ == "__main__":
    J = [(w, i) for w in SETS for i in range(len(P[w]))]
    with Pool(2) as pool: R = pool.map(J1, J, chunksize=8)
    json.dump(R, open(f"{HERE}/fits91.json", "w"))
    best = min(EV, key=lambda v: sum(r[v]["bic"] for r in R)); print("fits done; best zeta", best, flush=True)
    vs = ["U", best] + (["E25"] if best != "E25" else [])
    G = {v: {k: float(np.median([r[v][k] for r in R if r["w"] == "controls"])) for k in KS} for v in vs}
    PK = {v: {w: {k: float(np.median([r[v][k] for r in R if r["w"] == w])) for k in KS} for w in SETS} for v in vs}
    json.dump(dict(G=G, PK=PK, best=best), open(f"{HERE}/knobs91.json", "w"), indent=1)
    with Pool(2) as pool: S = pool.map(J2, [(w, i, G, PK, vs) for w, i in J], chunksize=8)
    json.dump(S, open(f"{HERE}/sims91.json", "w")); print("sims done", flush=True)
