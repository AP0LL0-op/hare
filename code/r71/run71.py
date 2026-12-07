import sys, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/home/claude/bc/r71"); sys.path.insert(0, "/home/claude/bc/r69")
import rate71 as R, foucault_load as FL; N = R.N; W = R.W
W.F5.DATA["fou"] = FL.runs_foucault; W.F6.CIRC["fou"] = True
SETS = list(W.SETS) + ["fou"]; P = {w: W.load(w) for w in SETS}; V = sys.argv[1].split(","); tag = sys.argv[2]
KS = ("k", "th", "floor", "pi0"); gN = json.load(open("/home/claude/bc/r62/knobs62.json"))["gN"]
def J1(a): w, i = a; p = P[w][i]; return dict(w=w, id=p["id"], **{v: R.fit(p, v) for v in V})
def J2(a):
    w, i, g, pk = a; p = P[w][i]; s = 7100 + 1000*SETS.index(w) + i; out = dict(w=w, id=p["id"], h=W.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist())
    out["one_N"] = N.sim(p, gN, "N", np.random.default_rng(s))[0].tolist()
    for j, v in enumerate(V):
        pr, at = R.sim(p, g[v], v, np.random.default_rng(s + 100000*(j + 1))); out["one_" + v] = pr.tolist(); out["a_" + v] = float(np.mean(at))
        if w in pk[v]: out["pop_" + v] = R.sim(p, pk[v][w], v, np.random.default_rng(s + 500000*(j + 1)))[0].tolist()
    return out
if __name__ == "__main__":
    with Pool(2) as pool: F = pool.map(J1, [(w, i) for w in SETS for i in range(len(P[w]))], chunksize=8)
    json.dump(F, open(f"/home/claude/bc/r71/fits71_{tag}.json", "w"))
    g = {v: {k: float(np.median([r[v][k] for r in F if r["w"] == "controls"])) for k in KS} for v in V}
    pk = {v: {w: {k: float(np.median([r[v][k] for r in F if r["w"] == w])) for k in KS} for w in SETS} for v in V}
    json.dump(dict(g=g, pk=pk), open(f"/home/claude/bc/r71/knobs71_{tag}.json", "w"), indent=1); print(g, flush=True)
    with Pool(2) as pool: S = pool.map(J2, [(w, i, g, pk) for w in SETS for i in range(len(P[w]))], chunksize=8)
    json.dump(S, open(f"/home/claude/bc/r71/sims71_{tag}.json", "w")); print("done", tag, flush=True)
