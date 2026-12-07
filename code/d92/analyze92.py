import json, numpy as np, warnings; warnings.filterwarnings("ignore")
SETS = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3", "fou1"]; S7 = SETS[:7]
R = json.load(open("fits92.json")); S = json.load(open("sims92.json")); K = json.load(open("knobs92.json"))
def tot(v): return sum(r[v]["bic"] for r in R)
def byset(v, ref="J0"): return {w: round(sum(r[v]["bic"] - r[ref]["bic"] for r in R if r["w"] == w)) for w in SETS}
def share(v, ref="J0"): return round(float(np.mean([r[v]["bic"] < r[ref]["bic"] for r in R])), 2)
T = {v: tot(v) for v in ("J0", "JU", "JE", "ME")}
print("vs J0 (M1S-h):", {v: round(T[v] - T["J0"]) for v in ("JU", "JE", "ME")}, "| JE - JU:", round(T["JE"] - T["JU"]))
for v in ("JU", "JE", "ME"): print(v, "by set", byset(v), "share", share(v))
je, ju, j0 = T["JE"], T["JU"], T["J0"]
if je <= ju - 1926 and je < j0: verdict = "error-scaled"
elif ju <= je - 1926 and ju < j0: verdict = "update-scaled"
elif j0 <= min(je, ju) - 1926: verdict = "jumps are separate"
else: verdict = "not separated"
def g(rs, key, w):
    nc = 24 if w in ("controls", "2019") else 12
    return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:nc])*100)
by = {w: [r for r in S if r["w"] == w] for w in SETS}; vs = [k[4:] for k in S[0] if k.startswith("one_")]
beh = {v: dict(shared=round(np.mean([g(by[w], "one_" + v, w) for w in S7]), 2), pop=round(np.mean([g(by[w], "pop_" + v, w) for w in S7]), 2)) for v in vs}
print("behavior", beh); print("shared knobs", K["G"]); print("VERDICT:", verdict)
json.dump(dict(T=T, verdict=verdict, beh=beh, byset={v: byset(v) for v in ("JU", "JE", "ME")}, share={v: share(v) for v in ("JU", "JE", "ME")}), open("summary92.json", "w"), indent=1)
