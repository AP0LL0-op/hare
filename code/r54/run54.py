"""R54 pipeline. Stage 1: per-person fits (M1, W). Stage 2: generic knobs (2021 medians) -> one-step + closed-loop sims. Usage: python -I run54.py [procs]"""
import sys, os, json, numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import m1w as W
MODELS = ("M1", "W")
def J1(args):
    w, i = args; p = W.load(w)[i] if False else P_ALL[w][i]
    return dict(w=w, id=p["id"], **{m: W.fit(p, m) for m in MODELS})
def J2(args):
    w, i, gens = args; p = P_ALL[w][i]; rng = np.random.default_rng(5400 + 1000*W.SETS.index(w) + i); res = dict(w=w, id=p["id"], hprof=W.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist())
    m = np.concatenate([r["m"] for r in p["runs"]]); ctx = np.concatenate([np.full(len(r["x"]), r["ctx"]) for r in p["runs"]]); sig = np.concatenate([r["sig"] for r in p["runs"]])
    for lab, model, kn in (("M1_r41", "M1", W.GENERIC_R41), ("M1", "M1", gens["M1"]), ("W", "W", gens["W"])):
        prof, sh = W.sim(p, kn, model, rng); res[f"one_{lab}"] = prof.tolist()
        res[f"sig_end_{lab}"] = float(np.median(sh[-20:]/p["sig"][-20:]))
        if lab == "M1_r41": continue
        pr = []
        for _ in range(10):
            Dd, Y = W.play(p["runs"], kn, model, p["U"], p["rng"], p["circ"], rng); d, y = np.concatenate(Dd), np.concatenate(Y)
            pr.append(W.profile4(d[m], y[m], sig[m], ctx[m]))
        res[f"loop_{lab}"] = np.nanmean(pr, 0).tolist()
    return res
P_ALL = {w: W.load(w) for w in W.SETS}
if __name__ == "__main__":
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else os.cpu_count()
    f1 = os.path.join(HERE, "fits54.json")
    if not os.path.exists(f1):
        with Pool(nproc) as pool: R = pool.map(J1, [(w, i) for w in W.SETS for i in range(len(P_ALL[w]))], chunksize=4)
        json.dump(R, open(f1, "w")); print("fits done", len(R), flush=True)
    R = json.load(open(f1))
    gens = {m: {k: float(np.median([r[m][k] for r in R if r["w"] == "controls"])) for k in ("a", "th", "floor", "pi0")} for m in MODELS}
    json.dump(gens, open(os.path.join(HERE, "generic54.json"), "w"), indent=1); print("generic knobs:", gens, flush=True)
    with Pool(nproc) as pool: S = pool.map(J2, [(w, i, gens) for w in W.SETS for i in range(len(P_ALL[w]))], chunksize=4)
    json.dump(S, open(os.path.join(HERE, "sims54.json"), "w")); print("sims done", len(S), flush=True)
