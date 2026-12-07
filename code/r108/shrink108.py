import sys, os, json, numpy as np
from multiprocessing import Pool
for d in ("r104", "r99", "r105", "r84", "d93"): sys.path.insert(0, f"/home/claude/bc/{d}")
import data84 as D, swap99 as M, swap93 as M93, rbos104 as RS, rbo104 as RB, seal105 as S
P = D.load_all(); SW = {p["id"]: p for p in S.load("A") + S.load("B")}; SC = json.load(open("/home/claude/bc/r108/screen108.json"))["screen"]
def person(src, w, i): return SW[i] if src == "seow" else next(p for p in P[w] if p["id"] == i)
def tables(p):
    n = len(p["y"]); fold = (np.arange(n)//10) % 2; out = {}
    def acc(arr_by_lp):   # dict lp -> [TP, F0, n] -> per fold sums [LP, TP, F0]
        L = np.stack([arr_by_lp[lp] for lp in M.LP]); return np.stack([L[..., fold == f].sum(-1) for f in (0, 1)])
    # Mish: [fold, A, C, LP, TP, F0]
    T = np.zeros((2, len(M.A), len(M.CG), len(M.LP), len(M.TP), len(M.F0)))
    for ia, a in enumerate(M.A):
        sh, qt, r = M.learn(p, a)
        for ic, c in enumerate(M.CG): T[:, ia, ic] = acc(M.lik(p, a, sh, qt, r, c))
    out["Mish"] = T
    T = np.zeros((2, len(M93.A), len(M.LP), len(M.TP), len(M.F0)))
    for ia, a in enumerate(M93.A):
        sh, hh, qt, r = M93.N.learn(p, a); T[:, ia] = acc(M93.lik(p, a, sh, qt, r, "U"))
    out["M1Sh"] = T
    T = np.zeros((2, len(RS.HG), len(RS.KG), len(M.CG), len(M.LP), len(M.TP), len(M.F0))); sig = np.asarray(p["sig"], float)
    for ih, H in enumerate(RS.HG):
        for ik, k in enumerate(RS.KG):
            at = RB.alpha(p, H, k); sh = k*sig
            for ic, c in enumerate(M.CG): T[:, ih, ik, ic] = acc(RS.lik(p, at, sh, c))
    out["RBOS"] = T
    return out
def J(x):
    src, w, i = x; T = tables(person(src, w, i)); return {m: T[m].astype(np.float32) for m in T}
if __name__ == "__main__":
    with Pool(2) as pool: TT = pool.map(J, [tuple(s) for s in SC])
    np.savez_compressed("/home/claude/bc/r108/shrink108_tables.npz", **{f"{m}_{k}": TT[k][m] for k in range(len(TT)) for m in TT[k]})
    print("tables done", len(TT), flush=True)
