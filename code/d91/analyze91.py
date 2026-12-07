import sys, json, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D
from fit25 import BINS
SETS = D.SETS; S7 = SETS[:7]; EV = ("E20", "E25", "E30", "E35")
R = json.load(open("fits91.json")); S = json.load(open("sims91.json")); K = json.load(open("knobs91.json")); best = K["best"]
def g(rs, key, w):
    nc = 24 if w in ("controls", "2019") else 12
    return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:nc])*100)
by = {w: [r for r in S if r["w"] == w] for w in SETS}
def grp(key, B=by): return float(np.mean([g(B[w], key, w) for w in S7]))
out = dict(best=best, dBIC={})
for v in EV:
    d = {w: float(sum(r[v]["bic"] - r["U"]["bic"] for r in R if r["w"] == w)) for w in SETS}
    out["dBIC"][v] = dict(total=sum(d.values()), by_set=d, share=float(np.mean([r[v]["bic"] < r["U"]["bic"] for r in R])))
vs = [k[4:] for k in S[0] if k.startswith("one_")]
out["beh"] = {v: dict(shared=grp("one_" + v), pop=grp("pop_" + v), fou1_shared=g(by["fou1"], "one_" + v, "fou1"), fou1_pop=g(by["fou1"], "pop_" + v, "fou1")) for v in vs}
rng = np.random.default_rng(91); bs, bp = [], []
for _ in range(1000):
    B = {w: [by[w][j] for j in rng.integers(0, len(by[w]), len(by[w]))] for w in SETS}
    bs.append(grp("one_" + best, B) - grp("one_U", B)); bp.append(grp("pop_" + best, B) - grp("pop_U", B))
ci = lambda x: [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]
out["ci_shared"] = ci(bs); out["ci_pop"] = ci(bp)
tot = out["dBIC"][best]["total"]
out["verdict"] = ("error-scaled" if tot <= -1926 and out["ci_shared"][0] <= 0 else "update-scaled" if tot >= 1926 else "not separated")
out["a_median"] = {v: {w: float(np.median([r[v]["a"] for r in R if r["w"] == w])) for w in SETS} for v in ("U", best)}
json.dump(out, open("summary91.json", "w"), indent=1)
for v in EV: print(v, round(out["dBIC"][v]["total"]), round(out["dBIC"][v]["share"], 2), {w: round(x) for w, x in out["dBIC"][v]["by_set"].items()})
print("best", best, "beh", {k: {kk: round(vv, 2) for kk, vv in x.items()} for k, x in out["beh"].items()}); print("CI shared", out["ci_shared"], "CI pop", out["ci_pop"])
print("a medians", out["a_median"]); print("VERDICT:", out["verdict"])
