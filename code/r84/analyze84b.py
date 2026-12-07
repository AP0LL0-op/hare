import sys, os, json, numpy as np, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import data84 as D
from fit25 import BINS
P = D.load_all(); SETS = D.SETS; S7 = SETS[:7]
R = json.load(open(os.path.join(HERE, "fits84b.json"))); S = json.load(open(os.path.join(HERE, "sims84b.json")))
VALID = {}
for w in SETS:
    for p in P[w]:
        c = []
        for cx in ("CP", "OB"):
            for lo, hi in BINS:
                k = (p["ctx"] == cx) & (np.abs(p["d"])/p["sig"] >= lo) & (np.abs(p["d"])/p["sig"] < hi) & (p["d"] != 0); c += [k.sum()]*4
        VALID[(w, p["id"])] = np.array(c) >= 6
def gset(by, key, w):
    nc = 24 if w in ("controls", "2019") else 12
    return np.nanmean(np.abs(np.nanmean([r[key] for r in by], 0) - np.nanmean([r["h"] for r in by], 0))[:nc])*100
def score(key, Rs=S):
    GS = {w: float(gset([r for r in Rs if r["w"] == w], key, w)) for w in SETS}
    return dict(group7=float(np.mean([GS[w] for w in S7])), by_set=GS)
def boot(k1, k2, B=1000):
    rng = np.random.default_rng(84); by = {w: [r for r in S if r["w"] == w] for w in S7}; o = []
    for _ in range(B):
        idx = {w: rng.integers(0, len(by[w]), len(by[w])) for w in S7}
        o.append(np.mean([gset([by[w][j] for j in idx[w]], k2, w) - gset([by[w][j] for j in idx[w]], k1, w) for w in S7]))
    return [float(np.percentile(o, 2.5)), float(np.percentile(o, 97.5))]
out = dict(scores={}, dBIC={}, decisions={})
for nl in ("N", "L1", "L0"):
    out["scores"]["one_" + nl] = score("one_" + nl); out["scores"]["pop_" + nl] = score("pop_" + nl)
n_people = len(R)
for nl in ("L1", "L0"):
    db = {w: float(sum(r[nl]["bic"] - r["N"]["bic"] for r in R if r["w"] == w)) for w in SETS}; tot = sum(db.values())
    share = float(np.mean([r[nl]["bic"] < r["N"]["bic"] for r in R]))
    ci = boot("one_N", "one_" + nl); cip = boot("pop_N", "pop_" + nl)
    G = bool(tot <= 2*n_people and ci[0] <= 0); B = bool(tot < 0 and ci[1] < 0)
    out["dBIC"][nl] = dict(by_set=db, total=tot, share_better=share)
    out["decisions"][nl] = dict(shared=out["scores"]["one_" + nl]["group7"], ci_shared=ci, ci_pop=cip, grounded=G, better=B,
                                verdict="better (adopt)" if B else ("grounded" if G else "fail"))
# baseline check vs published (R80: M1S-h shared 6.60 on the same 7 sets, same scoring)
out["baseline_check"] = dict(shared_N=out["scores"]["one_N"]["group7"], pop_N=out["scores"]["pop_N"]["group7"], published_shared=6.60,
                             fou1_shared_N=out["scores"]["one_N"]["by_set"]["fou1"])
out["ratio_s_over_sigma"] = {nl: {w: dict(early=float(np.median([r["ratio"][nl][0] for r in R if r["w"] == w])), whole=float(np.median([r["ratio"][nl][1] for r in R if r["w"] == w]))) for w in SETS} for nl in ("N", "L1", "L0")}
K = json.load(open(os.path.join(HERE, "knobs84b.json"))); out["knobs_shared"] = K["G"]
json.dump(out, open(os.path.join(HERE, "summary84b.json"), "w"), indent=1)
print(json.dumps({k: out[k] for k in ("baseline_check", "decisions")}, indent=1))
for k, v in out["scores"].items(): print(f"{k:7s} {v['group7']:.2f} | " + " ".join(f"{w} {g:.2f}" for w, g in v["by_set"].items()))
for nl in ("L1", "L0"): print(nl, {w: round(x) for w, x in out["dBIC"][nl]["by_set"].items()}, round(out["dBIC"][nl]["total"]), round(out["dBIC"][nl]["share_better"], 2))
print("shared knobs", K["G"])
