import sys, json, numpy as np, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D
SETS = D.SETS; S7 = SETS[:7]; BAR = 1926
R = json.load(open("fits98.json")); X = json.load(open("sims98.json")); b1, b2 = X["best"]; S = X["S"]
F91 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/d91/fits91.json"))}
FC = {(t["w"], t["id"]): t["fit"] for t in json.load(open("/home/claude/bc/d90/t1.json")) if "fit" in t}
S96 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/d96/sims96.json"))}
S93 = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/d93/sims93.json"))}
for r in R: k = (r["w"], r["id"]); r["U"] = F91[k]["U"]; r["FC"] = FC[k]
for r in S: k = (r["w"], r["id"]); r["h"] = S96[k]["h"]; r["own_U"] = S96[k]["own_U"]; r["k_U"] = S96[k]["k_U"]; r["one_U"] = S93[k]["one_U"]
VS = list(next(iter(R))[k] for k in []) or [v for v in R[0] if v not in ("w", "id", "U")]
out = dict(best=[b1, b2], dBIC={v: dict(total=float(sum(r[v]["bic"] - r["U"]["bic"] for r in R)), share=float(np.mean([r[v]["bic"] < r["U"]["bic"] for r in R])),
           by_set={w: float(sum(r[v]["bic"] - r["U"]["bic"] for r in R if r["w"] == w)) for w in SETS}) for v in VS})
by = {w: [r for r in S if r["w"] == w] for w in SETS}
def g(rs, key, w):
    nc = 24 if w in ("controls", "2019") else 12
    return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:nc])*100)
grp = lambda key, B=by: float(np.mean([g(B[w], key, w) for w in S7]))
C = {b1: b1, b2: b2, "FC": "FC"}
out["own"] = {v: grp("own_" + v) for v in ("U", b1, b2, "FC")}; out["one"] = {v: grp("one_" + v) for v in ("U", b1, b2)}
out["own_by_set"] = {v: {w: g(by[w], "own_" + v, w) for w in SETS} for v in ("U", b1, b2, "FC")}
rng = np.random.default_rng(98); bs = {v: [] for v in (b1, b2, "FC")}
for _ in range(1000):
    B = {w: [by[w][j] for j in rng.integers(0, len(by[w]), len(by[w]))] for w in SETS}; u = grp("own_U", B)
    for v in bs: bs[v].append(grp("own_" + v, B) - u)
out["own_gap"] = {v: out["own"][v] - out["own"]["U"] for v in bs}; out["own_ci"] = {v: [float(np.percentile(bs[v], 2.5)), float(np.percentile(bs[v], 97.5))] for v in bs}
cand = {v: out["dBIC"][v]["total"] for v in (b1, b2, "FC") if out["own_ci"][v][0] <= 0}
out["passing_behavior"] = list(cand); win = min(cand, key=cand.get) if cand else None
out["adopted"] = win if (win and cand[win] <= -BAR) else "U (M1S-h proportional stays)"
# D97 rate split for adopted (or best-BIC candidate if none adopted) vs U, cost sets, small+mid errors
COST = ["pt1", "b1", "b2", "b3"]; tgt = win or min((b1, b2, "FC"), key=lambda v: out["dBIC"][v]["total"]); TY = ["hold", "wrong", "partial", "full"]
out["rate_split"] = {}
for lab, lo, hi in (("low", 0, .46), ("mid", .55, .75), ("high", .79, 1.1)):
    o = {}
    for m in ("U", tgt):
        rs = [r for r in S if r["w"] in COST and lo <= r["k_" + m]["a"] < hi]; dm = np.nanmean([np.array(r["own_" + m][:12]) - np.array(r["h"][:12]) for r in rs], 0)
        o[m] = dict(n=len(rs), **{TY[t]: round(float(np.nanmean([dm[b*4 + t] for b in (0, 1)]))*100, 1) for t in range(4)})
    out["rate_split"][lab] = o
json.dump(out, open("summary98.json", "w"), indent=1)
for v in VS: x = out["dBIC"][v]; print(f"{v:6s} {x['total']:+9.0f} share {x['share']:.2f}", {w: round(y) for w, y in x["by_set"].items()})
print("best Q1", b1, "best Q2", b2); print("own-knob", {k: round(v, 2) for k, v in out["own"].items()}, "gap", {k: round(v, 2) for k, v in out["own_gap"].items()}, "CI", {k: [round(a, 2) for a in v] for k, v in out["own_ci"].items()})
print("matched shared", {k: round(v, 2) for k, v in out["one"].items()}); print("own by set", {v: {w: round(x, 2) for w, x in d.items()} for v, d in out["own_by_set"].items()})
print("rate split (", tgt, ")", out["rate_split"]); print("passing behavior:", out["passing_behavior"], "| ADOPTED:", out["adopted"])
