import sys, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D
sys.path.insert(0, "/home/claude/bc/d93"); import swap93 as M93
sys.path.insert(0, "/home/claude/bc/r95"); import swap95 as M95
P = D.load_all(); SETS = D.SETS; KS = ("a", "th", "floor", "pi0")
F91 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/d91/fits91.json"))}
F93 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/d93/fits93.json"))}
F95 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/r95/fits95.json"))}
def knobs(k, m): src = {"U": F91[k]["U"], "E": F91[k]["E25"], "B55": F93[k]["B55"], "AS": F95[k]["AS"]}[m]; return {x: src[x] for x in KS}
def J(x):
    w, i = x; p = P[w][i]; k = (w, p["id"]); out = dict(w=w, id=p["id"], h=M93.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist())
    for m in ("U", "E", "B55", "AS"):
        rng = np.random.default_rng(9600 + 1000*SETS.index(w) + i)
        out["own_" + m] = (M95.sim(p, knobs(k, m), "AS", rng) if m == "AS" else M93.sim(p, knobs(k, m), m, rng)).tolist(); out["k_" + m] = knobs(k, m)
    return out
if __name__ == "__main__":
    with Pool(2) as pool: S = pool.map(J, [(w, i) for w in SETS for i in range(len(P[w]))], chunksize=8)
    json.dump(S, open("sims96.json", "w")); print("sims done", flush=True)
