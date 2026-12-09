"""R113 analysis (exploratory). Needs results113.json, R110 GD fits, and R112 N21 fits (results112.json)."""
import os, json, numpy as np
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/r113"; tag = "_smoke" if os.environ.get("SMOKE") else ""
R = json.load(open(f"{HERE}/results113{tag}.json")); GD = {}; N21 = {}
for ph in ("screen", "confirm"):
    for r in json.load(open(f"{B}/r110/results110_{ph}.json"))["R"]: GD[(r["w"], r["id"])] = r["GD"]["bic"]
f112 = f"{B}/r112/results112{tag}.json"
if os.path.exists(f112):
    for r in json.load(open(f112)): N21[(r["w"], r["id"])] = r["N21"]["bic"]
def grp(w): return "seow" if w.startswith("seow") else "dev"
def setname(w): return "seow" if w.startswith("seow") else w
out = {}
def block(q):
    o = dict(n=len(q))
    for m in ("T1", "T2"):
        o[f"{m}_minus_GD"] = float(sum(r[m]["bic"] - GD[(r["w"], r["id"])] for r in q)); o[f"share_{m}_better_than_GD"] = float(np.mean([r[m]["bic"] < GD[(r["w"], r["id"])] for r in q]))
        qq = [r for r in q if (r["w"], r["id"]) in N21]
        if qq: o[f"{m}_minus_N21"] = float(sum(r[m]["bic"] - N21[(r["w"], r["id"])] for r in qq)); o[f"share_{m}_better_than_N21"] = float(np.mean([r[m]["bic"] < N21[(r["w"], r["id"])] for r in qq]))
    qq = [r for r in q if (r["w"], r["id"]) in N21]
    if qq: o["GD_minus_N21"] = float(sum(GD[(r["w"], r["id"])] - N21[(r["w"], r["id"])] for r in qq))
    return o
for g in ("all", "dev", "seow"):
    q = [r for r in R if g == "all" or grp(r["w"]) == g]
    if q: out[g] = block(q)
for s in sorted({setname(r["w"]) for r in R}): out["set_" + s] = block([r for r in R if setname(r["w"]) == s])
json.dump(out, open(f"{HERE}/summary113{tag}.json", "w"), indent=1); print(json.dumps(out, indent=1))
