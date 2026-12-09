"""R115 analysis.  python3 analyze115.py dev|sealed"""
import sys, os, json, numpy as np
HERE = "/home/apollo/biological computing/r110run/bc/r115"
PHASE = sys.argv[1] if len(sys.argv) > 1 else "dev"; tag = PHASE + ("_smoke" if os.environ.get("SMOKE") else "")
R = json.load(open(f"{HERE}/results115_{tag}.json"))
OTHERS = ["N21", "MISH", "M1SH", "RBOS", "RBO", "DELTA", "T1"]
def setname(r): return ("seow" if r["w"].startswith("seow") else r["w"]) if PHASE == "dev" else (r["w"] + ("" if r["w"] != "vaghi" else ("_HC" if r["group"] == 1 else "_OCD")))
def block(q):
    o = dict(n=len(q))
    for m in OTHERS: o[f"GD_minus_{m}"] = round(float(sum(r["GD"]["bic"] - r[m]["bic"] for r in q)), 1); o[f"share_GD_better_than_{m}"] = round(float(np.mean([r["GD"]["bic"] < r[m]["bic"] for r in q])), 3)
    o["T1_minus_N21"] = round(float(sum(r["T1"]["bic"] - r["N21"]["bic"] for r in q)), 1)
    return o
out = {}
groups = {"all": R}
if PHASE == "dev":
    groups["dev"] = [r for r in R if not r["w"].startswith("seow")]; groups["seow"] = [r for r in R if r["w"].startswith("seow")]
    groups["bruckner+controls (z0 was 1.5)"] = [r for r in R if r["w"] in ("b1", "b2", "b3", "controls")]
for g, q in groups.items():
    if q: out[g] = block(q)
for s in sorted({setname(r) for r in R}): out["set_" + s] = block([r for r in R if setname(r) == s])
if PHASE == "sealed":
    for ds in ("mcguire", "vaghi"): out[ds] = block([r for r in R if r["w"] == ds])
if PHASE == "dev":
    d = out["all"]; dv = out["dev"]; bc = out["bruckner+controls (z0 was 1.5)"]; s19 = out.get("set_2019", {})
    out["predictions"] = {
        "P1 GD ahead of N21 on all development data (GD_minus_N21 < 0)": d["GD_minus_N21"] < 0,
        "P2 Bruckner+controls: N21's former +20,285 lead gone (GD_minus_N21 <= 0)": bc["GD_minus_N21"] <= 0,
        "P3 N21 still ahead on Nassar 2019 cannon (GD_minus_N21 > 0)": s19.get("GD_minus_N21", 0) > 0,
        "P4 GD still beats Mish (GD_minus_MISH < 0)": d["GD_minus_MISH"] < 0,
        "P5 GD still beats RBO-S on both parts": dv["GD_minus_RBOS"] < 0 and out["seow"]["GD_minus_RBOS"] < 0}
json.dump(out, open(f"{HERE}/summary115_{tag}.json", "w"), indent=1); print(json.dumps(out, indent=1))
