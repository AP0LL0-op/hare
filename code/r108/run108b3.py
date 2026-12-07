import sys, os, json, numpy as np
from multiprocessing import Pool
for d in ("r99", "r105", "r84"): sys.path.insert(0, f"/home/claude/bc/{d}")
import data84 as D, swap99 as M, seal105 as S
P = D.load_all(); SW = {p["id"]: p for p in S.load("A") + S.load("B")}
SC = json.load(open("/home/claude/bc/r108/" + (sys.argv[1] if len(sys.argv) > 1 else "screen108.json")))["screen"]
def person(src, w, i): return SW[i] if src == "seow" else next(p for p in P[w] if p["id"] == i)
def J(x):
    src, w, i = x; p = person(src, w, i); n = len(p["y"]); TBL = {"a": {}, "th": {}}; full = (-np.inf,)
    for a in M.A:
        sh, qt, r = M.learn(p, a)
        for c in M.CG:
            for lp, L in M.lik(p, a, sh, qt, r, c).items():
                ll = L.sum(-1)
                j = np.unravel_index(np.argmax(ll), ll.shape); k = dict(a=float(a), c=c, pi0=float(lp), th=float(M.TP[j[0]]), floor=float(M.F0[j[1]]))
                if ll[j] > full[0]: full = (float(ll[j]), k)
                for ti, th in enumerate(M.TP):
                    fi = int(np.argmax(ll[ti, :])); v = float(ll[ti, fi])
                    if v > TBL["th"].get(str(th), (-np.inf,))[0]: TBL["th"][str(th)] = (v, dict(a=float(a), c=c, pi0=float(lp), th=float(th), floor=float(M.F0[fi])))
                if ll[j] > TBL["a"].get(str(float(a)), (-np.inf,))[0]: TBL["a"][str(float(a))] = (float(ll[j]), k)
    return dict(src=src, w=w, id=i, n=n, full=full, tbl=TBL, h=M.W.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist())
def J2(x):
    k, src, w, i, knobs = x; p = person(src, w, i); return M.sim(p, knobs, np.random.default_rng(10800 + k)).tolist()
if __name__ == "__main__":
    with Pool(os.cpu_count() or 2) as pool: R = pool.map(J, [tuple(s) for s in SC])
    out = dict(R=R, shared={})
    for dial in ("a", "th"):
        vals = R[0]["tbl"][dial].keys(); tot = {v: sum(-2*r["tbl"][dial][v][0] for r in R) for v in vals}; out["shared"][dial] = min(tot, key=tot.get)
    jobs = []
    for k, r in enumerate(R):
        jobs.append((k, r["src"], r["w"], r["id"], r["full"][1]))
        for dial in ("a", "th"): jobs.append((k, r["src"], r["w"], r["id"], r["tbl"][dial][out["shared"][dial]][1]))
    with Pool(os.cpu_count() or 2) as pool: S2 = pool.map(J2, jobs)
    for k, r in enumerate(R): r["own"] = dict(full=S2[3*k], a=S2[3*k + 1], th=S2[3*k + 2])
    json.dump(out, open("/home/claude/bc/r108/results108_b3.json", "w")); print("done; shared values", out["shared"])
