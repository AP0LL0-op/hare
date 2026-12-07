import sys, json, numpy as np, warnings, collections; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D
SETS = D.SETS; S7 = SETS[:7]; MS = ("U", "E", "B55", "AS")
S = json.load(open("sims96.json")); by = {w: [r for r in S if r["w"] == w] for w in SETS}
def g(rs, key, w):
    nc = 24 if w in ("controls", "2019") else 12
    return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:nc])*100)
grp = lambda key, B=by: float(np.mean([g(B[w], key, w) for w in S7]))
out = dict(own={m: grp("own_" + m) for m in MS}, fou1={m: g(by["fou1"], "own_" + m, "fou1") for m in MS}, by_set={m: {w: g(by[w], "own_" + m, w) for w in SETS} for m in MS})
med_gap = dict(E=.27, B55=.62, AS=.60)  # from D93 / R95 summaries
rng = np.random.default_rng(96); bs = {m: [] for m in MS[1:]}
for _ in range(1000):
    B = {w: [by[w][j] for j in rng.integers(0, len(by[w]), len(by[w]))] for w in SETS}; u = grp("own_U", B)
    for m in MS[1:]: bs[m].append(grp("own_" + m, B) - u)
out["gap"] = {m: out["own"][m] - out["own"]["U"] for m in MS[1:]}; out["ci"] = {m: [float(np.percentile(bs[m], 2.5)), float(np.percentile(bs[m], 97.5))] for m in MS[1:]}
def verdict(m):
    gp, lo = out["gap"][m], out["ci"][m][0]
    return "artifact supported" if lo <= 0 and gp < med_gap[m]/3 else "real cost" if lo > 0 and gp >= .30 else "partial"
out["verdict"] = {m: verdict(m) for m in ("B55", "AS")}
out["knob_dist"] = {m: {k: sorted(collections.Counter(round(r["k_" + m][k], 3) for r in S).items()) for k in ("floor", "th")} for m in MS}
json.dump(out, open("summary96.json", "w"), indent=1)
print("own-knob group error:", {m: round(x, 2) for m, x in out["own"].items()}, "| fou1:", {m: round(x, 2) for m, x in out["fou1"].items()})
print("gap vs U:", {m: round(x, 2) for m, x in out["gap"].items()}, "CI:", {m: [round(a, 2) for a in x] for m, x in out["ci"].items()})
print("by set:", {m: {w: round(x, 2) for w, x in d.items()} for m, d in out["by_set"].items()})
for m in MS: print("knobs", m, out["knob_dist"][m])
print("VERDICT:", out["verdict"])
