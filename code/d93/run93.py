import sys, os, json, numpy as np
from multiprocessing import Pool
HERE = "/home/claude/bc/d93"; sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/bc/r84")
import data84 as D, swap93 as M
P = D.load_all(); SETS = D.SETS; KS = ("a", "th", "floor", "pi0"); NEW = ("B45", "B55", "B65", "L09", "L11", "L13")
F91 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/d91/fits91.json"))}
GU = json.load(open("/home/claude/bc/d91/knobs91.json"))["G"]["U"]
def J1(x):
    w, i = x; p = P[w][i]; o = dict(w=w, id=p["id"], U=F91[(w, p["id"])]["U"], E=F91[(w, p["id"])]["E25"])
    for v in NEW: o[v] = M.fit(p, v)
    return o
def J2(x):
    w, i, PK, vs = x; p = P[w][i]; out = dict(w=w, id=p["id"], h=M.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist())
    for v in vs:
        rng = np.random.default_rng(9300 + 1000*SETS.index(w) + i); out["one_" + v] = M.sim(p, GU, v, rng).tolist(); out["pop_" + v] = M.sim(p, PK[v][w], v, rng).tolist()
    return out
if __name__ == "__main__":
    J = [(w, i) for w in SETS for i in range(len(P[w]))]
    with Pool(2) as pool: R = pool.map(J1, J, chunksize=8)
    json.dump(R, open(f"{HERE}/fits93.json", "w"))
    tot = lambda v: sum(r[v]["bic"] for r in R); bB = min(("B45", "B55", "B65"), key=tot); bL = min(("L09", "L11", "L13"), key=tot)
    print("fits done; best B", bB, "best L", bL, flush=True); vs = ["U", "E", bB, bL]
    PK = {v: {w: {k: float(np.median([r[v][k] for r in R if r["w"] == w])) for k in KS} for w in SETS} for v in vs}
    json.dump(dict(GU=GU, PK=PK, bB=bB, bL=bL), open(f"{HERE}/knobs93.json", "w"), indent=1)
    with Pool(2) as pool: S = pool.map(J2, [(w, i, PK, vs) for w, i in J], chunksize=8)
    json.dump(S, open(f"{HERE}/sims93.json", "w")); print("sims done", flush=True)
