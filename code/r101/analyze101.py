import sys, json, numpy as np, warnings; warnings.filterwarnings("ignore")
from scipy.stats import spearmanr
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D
SETS = D.SETS; S7 = SETS[:7]; BAR = 1926
X = json.load(open("results101.json")); R, S, DL, DO = X["R"], X["S"], X["DL"], X["DO"]; assert len(R) == 963
A2 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/r99/results99.json"))}
U = {(r["w"], r["id"]): r["U"] for r in json.load(open("/home/claude/bc/d91/fits91.json"))}
H = {(r["w"], r["id"]): r["h"] for r in json.load(open("/home/claude/bc/d96/sims96.json"))}
tAS2 = sum(A2[(r["w"], r["id"])]["AS2"]["bic"] for r in R); tU = sum(U[(r["w"], r["id"])]["bic"] for r in R)
out = dict(DL=DL, DO=DO, tot_vs_AS2={k: float(v - tAS2) for k, v in X["tot"].items()}, AS2_vs_U=float(tAS2 - tU))
for k in sorted({DL, DO}):
    d = {w: float(sum(r["D"][k]["bic"] - A2[(r["w"], r["id"])]["AS2"]["bic"] for r in R if r["w"] == w)) for w in SETS}
    out[k] = dict(vsAS2=float(sum(d.values())), vsU=float(X["tot"][k] - tU), by_set=d, share=float(np.mean([r["D"][k]["bic"] < A2[(r["w"], r["id"])]["AS2"]["bic"] for r in R])),
                  rho_a=float(spearmanr([r["D"][k]["a"] for r in R], [A2[(r["w"], r["id"])]["AS2"]["a"] for r in R])[0]))
for r in S: k = (r["w"], r["id"]); r["h"] = H[k]; r["own_AS2"] = A2[k]["own_AS2"]
by = {w: [r for r in S if r["w"] == w] for w in SETS}
def g(rs, key, w):
    nc = 24 if w in ("controls", "2019") else 12
    return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:nc])*100)
grp = lambda key, B=by: float(np.mean([g(B[w], key, w) for w in S7]))
rng = np.random.default_rng(101)
for k in sorted({DL, DO}):
    bs = []
    for _ in range(1000):
        B = {w: [by[w][j] for j in rng.integers(0, len(by[w]), len(by[w]))] for w in SETS}; bs.append(grp("own_" + k, B) - grp("own_AS2", B))
    out[k]["own"] = grp("own_" + k); out[k]["own_AS2"] = grp("own_AS2"); out[k]["own_ci"] = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
best = min({DL, DO}, key=lambda k: out[k]["vsAS2"]); b = out[best]
out["verdict"] = ("derivable" if b["vsAS2"] <= BAR and b["own_ci"][0] <= 0 else "partly" if b["vsU"] < 0 else "not derivable")
json.dump(out, open("summary101.json", "w"), indent=1)
print("all links vs AS2:", {k: round(v) for k, v in sorted(out["tot_vs_AS2"].items(), key=lambda x: x[1])})
for k in sorted({DL, DO}): x = out[k]; print(k, "vsAS2", round(x["vsAS2"]), "vsU", round(x["vsU"]), "share", round(x["share"], 2), "rho(a_derived, a_fitted)", round(x["rho_a"], 2), "own", round(x["own"], 2), "vs AS2", round(x["own_AS2"], 2), "CI", [round(a, 2) for a in x["own_ci"]], {w: round(y) for w, y in x["by_set"].items()})
print("AS2 vs U", round(out["AS2_vs_U"]), "VERDICT:", out["verdict"], "(best", best, ")")
