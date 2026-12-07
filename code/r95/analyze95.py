import sys, json, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D
SETS = D.SETS; S7 = SETS[:7]; BAR = 1926
R = json.load(open("fits95.json")); S = json.load(open("sims95.json"))
F91 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/d91/fits91.json"))}; F93 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/d93/fits93.json"))}
for r in R: k = (r["w"], r["id"]); r["U"] = F91[k]["U"]; r["B55"] = F93[k]["B55"]
def dd(x, y="U"): return dict(total=float(sum(r[x]["bic"] - r[y]["bic"] for r in R)), by_set={w: float(sum(r[x]["bic"] - r[y]["bic"] for r in R if r["w"] == w)) for w in SETS}, share=float(np.mean([r[x]["bic"] < r[y]["bic"] for r in R])))
out = {v: dd(v) for v in ("AS", "DWU", "B55")}
out["interaction"] = out["AS"]["total"] - (out["DWU"]["total"] + out["B55"]["total"])
S93 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/d93/sims93.json"))}
for r in S: k = (r["w"], r["id"]); r["h"] = S93[k]["h"]; r["one_U"] = S93[k]["one_U"]; r["pop_U"] = S93[k]["pop_U"]; r["one_B"] = S93[k]["one_B55"]; r["pop_B"] = S93[k]["pop_B55"]
def g(rs, key, w):
    nc = 24 if w in ("controls", "2019") else 12
    return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:nc])*100)
by = {w: [r for r in S if r["w"] == w] for w in SETS}; grp = lambda key, B=by: float(np.mean([g(B[w], key, w) for w in S7]))
out["beh"] = {k: dict(shared=grp("one_" + k), pop=grp("pop_" + k), fou1_shared=g(by["fou1"], "one_" + k, "fou1"), fou1_pop=g(by["fou1"], "pop_" + k, "fou1")) for k in ("U", "B", "AS")}
rng = np.random.default_rng(95); bs, bp = [], []
for _ in range(1000):
    B = {w: [by[w][j] for j in rng.integers(0, len(by[w]), len(by[w]))] for w in SETS}
    bs.append(grp("one_AS", B) - grp("one_U", B)); bp.append(grp("pop_AS", B) - grp("pop_U", B))
ci = lambda x: [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]
out["ci_shared"], out["ci_pop"] = ci(bs), ci(bp)
out["verdict"] = "integration holds" if out["AS"]["total"] <= BAR and out["ci_shared"][0] <= 0 else "integration fails"
out["additive"] = abs(out["interaction"]) < BAR
json.dump(out, open("summary95.json", "w"), indent=1)
for v in ("AS", "DWU", "B55"): x = out[v]; print(v, round(x["total"]), "share", round(x["share"], 2), {w: round(y) for w, y in x["by_set"].items()})
print("interaction", round(out["interaction"]), "additive:", out["additive"])
print("beh", {k: {kk: round(vv, 2) for kk, vv in x.items()} for k, x in out["beh"].items()}); print("CI shared", [round(a, 2) for a in out["ci_shared"]], "CI pop", [round(a, 2) for a in out["ci_pop"]])
print("VERDICT:", out["verdict"])
