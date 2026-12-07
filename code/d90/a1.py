import json, numpy as np
from scipy.stats import spearmanr, rankdata
R = json.load(open("t1.json")); F = {(r["w"], r["id"]): r["N"] for r in json.load(open("/home/claude/bc/r84/fits84b.json"))}
SETS = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3", "fou1"]; KS = ["a", "th", "floor", "pi0"]
real = [r for r in R if "fit" in r]; rec = [r for r in R if "rec" in r]
dbic = sum(r["fit"]["bic"] - F[(r["w"], r["id"])]["bic"] for r in real); share = np.mean([r["fit"]["bic"] < F[(r["w"], r["id"])]["bic"] for r in real])
print("free c vs M1S-h: dBIC", round(dbic), "share better", round(share, 2), "n", len(real))
print("c median by set:", {w: float(np.median([r["fit"]["c"] for r in real if r["w"] == w])) for w in SETS})
print("c distribution overall:", {c: int(sum(r["fit"]["c"] == c for r in real)) for c in [.15, .25, .35, .45, .6, .8, 1.0]})
def within(rows, key):
    X = {k: [] for k in ["c"] + KS}
    for w in SETS:
        rs = [r for r in rows if r["w"] == w]
        if len(rs) < 5: continue
        for k in ["c"] + KS:
            v = rankdata([r[key][k] for r in rs]); X[k] += list((v - v.mean())/(v.std() + 1e-12))
    return {k: float(spearmanr(X["c"], X[k]).correlation) for k in KS}
rr = within(real, "fit"); rn = within(rec, "rec"); print("within-set rho real:", {k: round(v, 2) for k, v in rr.items()}); print("within-set rho null:", {k: round(v, 2) for k, v in rn.items()})
print("recovery: fitted c in null (true .45):", {c: int(sum(r["rec"]["c"] == c for r in rec)) for c in [.15, .25, .35, .45, .6, .8, 1.0]}, "median", np.median([r["rec"]["c"] for r in rec]))
ids = {r["id"] for r in real if r["w"] == "pt1"} & {r["id"] for r in real if r["w"] == "t2"}
c1 = {r["id"]: r["fit"]["c"] for r in real if r["w"] == "pt1"}; c2 = {r["id"]: r["fit"]["c"] for r in real if r["w"] == "t2"}
print("Loosen test-retest c:", round(float(spearmanr([c1[i] for i in ids], [c2[i] for i in ids]).correlation), 2), "n", len(ids))
prom = [k for k in KS if abs(rr[k]) >= .5 and abs(rr[k] - rn[k]) >= .3]; print("T1 promising pairs:", prom)
json.dump(dict(dbic=dbic, share=share, rho_real=rr, rho_null=rn, promising=prom), open("a1.json", "w"), indent=1)
