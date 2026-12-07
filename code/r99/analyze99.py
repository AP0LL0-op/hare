import sys, json, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D
SETS = D.SETS; S7 = SETS[:7]; BAR = 1926
R = json.load(open("results99.json")); assert len(R) == 963 and len({(r["w"], r["id"]) for r in R}) == 963
F91 = {(r["w"], r["id"]): r["U"] for r in json.load(open("/home/claude/bc/d91/fits91.json"))}
FC = {(t["w"], t["id"]): t["fit"] for t in json.load(open("/home/claude/bc/d90/t1.json")) if "fit" in t}
F95 = {(r["w"], r["id"]): r["DWU"] for r in json.load(open("/home/claude/bc/r95/fits95.json"))}
S96 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/d96/sims96.json"))}
S98 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/r98/sims98.json"))["S"]}
for r in R: k = (r["w"], r["id"]); r["U"] = F91[k]; r["FC"] = FC[k]; r["DW"] = F95[k]; r["h"] = S96[k]["h"]; r["own_U"] = S96[k]["own_U"]; r["own_FC"] = S98[k]["own_FC"]
def dd(x, y): return dict(total=float(sum(r[x]["bic"] - r[y]["bic"] for r in R)), share=float(np.mean([r[x]["bic"] < r[y]["bic"] for r in R])), by_set={w: float(sum(r[x]["bic"] - r[y]["bic"] for r in R if r["w"] == w)) for w in SETS})
out = dict(AS2_U=dd("AS2", "U"), AS2_FC=dd("AS2", "FC"), FC_U=dd("FC", "U"), DW_U=dd("DW", "U"))
out["interaction"] = out["AS2_U"]["total"] - (out["DW_U"]["total"] + out["FC_U"]["total"])
by = {w: [r for r in R if r["w"] == w] for w in SETS}
def g(rs, key, w):
    nc = 24 if w in ("controls", "2019") else 12
    return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:nc])*100)
grp = lambda key, B=by: float(np.mean([g(B[w], key, w) for w in S7]))
out["own"] = {m: grp("own_" + m) for m in ("U", "FC", "AS2")}; out["own_by_set"] = {m: {w: g(by[w], "own_" + m, w) for w in SETS} for m in ("U", "FC", "AS2")}
rng = np.random.default_rng(99); bs = []
for _ in range(1000):
    B = {w: [by[w][j] for j in rng.integers(0, len(by[w]), len(by[w]))] for w in SETS}; bs.append(grp("own_AS2", B) - grp("own_U", B))
out["own_gap"] = out["own"]["AS2"] - out["own"]["U"]; out["own_ci"] = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
out["v_integration"] = "holds" if out["AS2_U"]["total"] <= BAR and out["own_ci"][0] <= 0 else "fails"
out["v_detector"] = "holds" if out["AS2_FC"]["total"] <= BAR else "fails"; out["v_additive"] = abs(out["interaction"]) < BAR
out["c_agree"] = float(np.mean([r["AS2"]["c"] == r["FC"]["c"] for r in R])); out["c_median"] = float(np.median([r["AS2"]["c"] for r in R]))
json.dump(out, open("summary99.json", "w"), indent=1)
for k in ("AS2_U", "AS2_FC", "FC_U", "DW_U"): x = out[k]; print(k, round(x["total"]), "share", round(x["share"], 2), {w: round(y) for w, y in x["by_set"].items()})
print("interaction", round(out["interaction"])); print("own", {k: round(v, 2) for k, v in out["own"].items()}, "gap", round(out["own_gap"], 2), "CI", [round(a, 2) for a in out["own_ci"]])
print("own by set", {m: {w: round(x, 2) for w, x in d.items()} for m, d in out["own_by_set"].items()}); print("c agree w/ FC", round(out["c_agree"], 2), "median c", out["c_median"])
print("INTEGRATION:", out["v_integration"], "| DETECTOR:", out["v_detector"], "| ADDITIVE:", out["v_additive"])
