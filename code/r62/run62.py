import sys, os, json, numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/d61")
import noiseN as N
W = N.W
P_ALL = {w: W.load(w) for w in W.SETS}
FM = {(r["w"], r["id"]): r["M1"] for r in json.load(open("/home/claude/bc/r56/fits56.json"))}
KS = ("a", "th", "floor", "pi0")
def J1(args): w, i = args; p = P_ALL[w][i]; return dict(w=w, id=p["id"], N=N.fit(p))
def J2(args):
    w, i, gN, gM, pN, pM, gT = args; p = P_ALL[w][i]; rng = np.random.default_rng(6200 + 1000*W.SETS.index(w) + i)
    out = dict(w=w, id=p["id"], h=W.profile4(p["d"], p["y"], p["sig"], p["ctx"]).tolist())
    m = np.concatenate([r["m"] for r in p["runs"]]); ctx = np.concatenate([np.full(len(r["x"]), r["ctx"]) for r in p["runs"]]); sig = np.concatenate([r["sig"] for r in p["runs"]])
    prof, sh = N.sim(p, gN, "N", rng); out["one_N"] = prof.tolist(); out["early_N"] = float(np.median(sh[:20]/p["sig"][:20]))
    out["one_M1"] = W.sim(p, gM, "M1", rng)[0].tolist(); shM, _, _ = W.learn(p, gM["a"], "M1"); out["early_M1"] = float(np.median(shM[:20]/p["sig"][:20]))
    out["pop_N"] = N.sim(p, pN[w], "N", rng)[0].tolist(); out["pop_M1"] = W.sim(p, pM[w], "M1", rng)[0].tolist()
    for lab, fn, kn in (("loop_N", N.play, gN), ("loop_M1", W.play, gM)):
        pr = []
        for _ in range(10):
            Dd, Y = fn(p["runs"], kn, "N" if lab == "loop_N" else "M1", p["U"], p["rng"], p["circ"], rng); d, y = np.concatenate(Dd), np.concatenate(Y)
            pr.append(W.profile4(d[m], y[m], sig[m], ctx[m]))
        out[lab] = np.nanmean(pr, 0).tolist()
    return out
if __name__ == "__main__":
    with Pool(2) as pool: FN = pool.map(J1, [(w, i) for w in W.SETS for i in range(len(P_ALL[w]))], chunksize=8)
    json.dump(FN, open(os.path.join(HERE, "fits62.json"), "w")); print("fits done", flush=True)
    gN = {k: float(np.median([r["N"][k] for r in FN if r["w"] == "controls"])) for k in KS}; gM = json.load(open("/home/claude/bc/r56/generic56.json"))["M1"]
    pN = {w: {k: float(np.median([r["N"][k] for r in FN if r["w"] == w])) for k in KS} for w in W.SETS}
    pM = {w: {k: float(np.median([FM[(r["w"], r["id"])][k] for r in FN if r["w"] == w])) for k in KS} for w in W.SETS}
    json.dump(dict(gN=gN, gM=gM, pN=pN, pM=pM), open(os.path.join(HERE, "knobs62.json"), "w"), indent=1); print("generic N:", gN, flush=True)
    with Pool(2) as pool: S = pool.map(J2, [(w, i, gN, gM, pN, pM, None) for w in W.SETS for i in range(len(P_ALL[w]))], chunksize=8)
    json.dump(S, open(os.path.join(HERE, "sims62.json"), "w")); print("sims done", flush=True)
