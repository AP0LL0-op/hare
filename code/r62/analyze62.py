import sys, os, json, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/bc/r62"); import noiseN as N; W = N.W
from fit25 import BINS
S = json.load(open("/home/claude/bc/r62/sims62.json")); FN = {(r["w"], r["id"]): r["N"] for r in json.load(open("/home/claude/bc/r62/fits62.json"))}
FM = {(r["w"], r["id"]): r["M1"] for r in json.load(open("/home/claude/bc/r56/fits56.json"))}
VALID = {}
for w in W.SETS:
    for p in W.load(w):
        c = []
        for cx in ("CP", "OB"):
            for lo, hi in BINS:
                k = (p["ctx"] == cx) & (np.abs(p["d"])/p["sig"] >= lo) & (np.abs(p["d"])/p["sig"] < hi) & (p["d"] != 0); c += [k.sum()]*4
        VALID[(w, p["id"])] = np.array(c) >= 6
def score(key, R=S):
    G, PE, GS = [], [], {}
    for w in W.SETS:
        by = [r for r in R if r["w"] == w]; nc = 24 if w in ("controls", "2019") else 12
        g = np.nanmean(np.abs(np.nanmean([r[key] for r in by], 0) - np.nanmean([r["h"] for r in by], 0))[:nc])*100; G.append(g); GS[w] = float(g)
        for r in by:
            e = np.nanmean(np.abs(np.array(r[key], float) - np.array(r["h"], float))[VALID[(w, r["id"])]])*100
            if np.isfinite(e): PE.append(e)
    return dict(group=float(np.mean(G)), pp=float(np.median(PE)), by_set=GS)
def boot(k1, k2, B=1000):
    rng = np.random.default_rng(62); by = {w: [r for r in S if r["w"] == w] for w in W.SETS}; o = []
    for _ in range(B):
        R = [by[w][j] for w in W.SETS for j in rng.integers(0, len(by[w]), len(by[w]))]; o.append(score(k2, R)["group"] - score(k1, R)["group"])
    return [float(np.percentile(o, 2.5)), float(np.percentile(o, 97.5))]
sc = {k: score(k) for k in ("one_M1", "one_N", "pop_M1", "pop_N", "loop_M1", "loop_N")}
ci_pop = boot("pop_M1", "pop_N"); ci_one = boot("one_M1", "one_N")
db = {w: float(sum(FN[k]["bic"] - FM[k]["bic"] for k in FN if k[0] == w)) for w in W.SETS}; dbic = sum(db.values())
share = float(np.mean([FN[k]["bic"] < FM[k]["bic"] for k in FN]))
early = {w: dict(M1=float(np.median([r["early_M1"] for r in S if r["w"] == w])), N=float(np.median([r["early_N"] for r in S if r["w"] == w]))) for w in W.SETS}
p4 = sum(abs(np.log(e["N"])) < abs(np.log(e["M1"])) for e in early.values())
dec = dict(P1=dict(dBIC=dbic, share_better=share, ci_pop=ci_pop, pass_=bool(dbic < 0 and ci_pop[1] < 0)),
           P2=dict(group=sc["one_N"]["group"], ci=ci_one, pass_=bool(sc["one_N"]["group"] <= 6.40 and ci_one[1] < 0)),
           P3=dict(group=sc["loop_N"]["group"], pass_=bool(sc["loop_N"]["group"] <= 6.40)), P4=dict(early=early, n_closer=int(p4), pass_=bool(p4 >= 5)))
dec["adopt"] = bool(dec["P1"]["pass_"])
json.dump(dict(scores=sc, dBIC_by_set=db, decisions=dec), open("/home/claude/bc/r62/summary62.json", "w"), indent=1)
for k, v in sc.items(): print(f"{k:8s} group {v['group']:.2f} pp {v['pp']:.2f}  " + " ".join(f"{w} {g:.1f}" for w, g in v["by_set"].items()))
print("dBIC by set:", {w: round(x) for w, x in db.items()}, "total", round(dbic), "share better", round(share, 2))
print("early σ̂/σ:", {w: (round(e["M1"], 2), round(e["N"], 2)) for w, e in early.items()})
for k, v in dec.items(): print(k, v if k != "P4" else {kk: vv for kk, vv in v.items() if kk != "early"})
