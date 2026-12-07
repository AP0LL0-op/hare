import sys, os, json, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/r88"; sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/bc/r84")
import data84 as D, swap88 as M
P = D.load_all(); SETS = D.SETS; NL = ("N", "AU", "UG"); KS = ("a", "th", "floor", "pi0")
def J1(a):
    w, i = a; p = P[w][i]; o = dict(w=w, id=p["id"])
    for nl in NL: o[nl] = M.fit(p, nl)
    o["ratio"] = {nl: M.ratio(p, o[nl]["a"], nl) for nl in NL}; return o
def J2(a):
    w, i, G, PK = a; p = P[w][i]; out = dict(w=w, id=p["id"], h=M.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist())
    for nl in NL:
        rng = np.random.default_rng(8800 + 1000*SETS.index(w) + i)
        out["one_" + nl] = M.sim(p, G[nl], nl, rng).tolist(); out["pop_" + nl] = M.sim(p, PK[nl][w], nl, rng).tolist()
    return out
if __name__ == "__main__":
    jobs = [(w, i) for w in SETS for i in range(len(P[w]))]
    f1 = os.path.join(HERE, "fits88.json")
    if not os.path.exists(f1):
        with Pool(2) as pool: R = pool.map(J1, jobs, chunksize=8)
        json.dump(R, open(f1, "w")); print("fits done", flush=True)
    R = json.load(open(f1))
    G = {nl: {k: float(np.median([r[nl][k] for r in R if r["w"] == "controls"])) for k in KS} for nl in NL}
    PK = {nl: {w: {k: float(np.median([r[nl][k] for r in R if r["w"] == w])) for k in KS} for w in SETS} for nl in NL}
    json.dump(dict(G=G, PK=PK), open(os.path.join(HERE, "knobs88.json"), "w"), indent=1)
    with Pool(2) as pool: S = pool.map(J2, [(w, i, G, PK) for w, i in jobs], chunksize=8)
    json.dump(S, open(os.path.join(HERE, "sims88.json"), "w")); print("sims done", flush=True)
