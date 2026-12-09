"""R111 analysis against PREREG.md. Usage: python3 analyze111.py"""
import json, numpy as np
HERE = "/home/apollo/biological computing/r111run/bc/r111"
R = json.load(open(f"{HERE}/results111.json"))["R"]; rng = np.random.default_rng(111); out = {}
def gerr(rs, key): return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:12])*100)
def evaluate(rs):
    n = len(rs); bar = 2*n; o = dict(n=n)
    for a, b in (("GD", "MISH"), ("GD", "RBOS"), ("MISH", "RBOS")):
        o[f"dBIC_{a}_vs_{b}"] = float(sum(r[a]["bic"] - r[b]["bic"] for r in rs)); o[f"n_{a}_better_than_{b}"] = int(sum(r[a]["bic"] < r[b]["bic"] for r in rs))
    bs = []
    for _ in range(2000):
        q = [rs[i] for i in rng.integers(0, n, n)]; bs.append(gerr(q, "sim_GD") - gerr(q, "sim_MISH"))
    o["behavior"] = dict(GD=gerr(rs, "sim_GD"), MISH=gerr(rs, "sim_MISH"), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])
    for m in ("N21", "M1SH", "RBO", "DELTA", "T1", "T2"):   # amendment: reported comparisons (not criteria)
        o[f"dBIC_GD_vs_{m}"] = float(sum(r["GD"]["bic"] - r[m]["bic"] for r in rs)); o[f"n_GD_better_than_{m}"] = int(sum(r["GD"]["bic"] < r[m]["bic"] for r in rs))
    o["dBIC_T2_vs_N21"] = float(sum(r["T2"]["bic"] - r["N21"]["bic"] for r in rs)); o["dBIC_T1_vs_N21"] = float(sum(r["T1"]["bic"] - r["N21"]["bic"] for r in rs))
    bs2 = []
    for _ in range(2000):
        q = [rs[i] for i in rng.integers(0, n, n)]; bs2.append(gerr(q, "sim_N21") - gerr(q, "sim_GD"))
    o["behavior_N21"] = dict(N21=gerr(rs, "sim_N21"), GD=o["behavior"]["GD"], ci_N21_minus_GD=[float(np.percentile(bs2, 2.5)), float(np.percentile(bs2, 97.5))])
    g2 = 2*np.concatenate([r["dll_n21_gd"] for r in rs]); z2 = np.concatenate([r["z"] for r in rs])
    o["mechanism_N21_minus_GD_rawfit"] = {f"{lo}-{hi if hi < 1e9 else '+'}": round(float(g2[(z2 >= lo) & (z2 < hi)].sum()), 1) for lo, hi in ((0, .5), (.5, 1), (1, 2), (2, 3), (3, 5), (5, 1e9))}
    T1 = o["dBIC_GD_vs_MISH"] <= -bar and o["n_GD_better_than_MISH"] > n/2; T2 = o["dBIC_GD_vs_RBOS"] <= -bar; T3 = o["behavior"]["ci"][0] <= 0
    o["T"] = dict(T1=T1, T2=T2, T3=T3); o["verdict"] = "CONFIRMED" if (T1 and T3) else "NOT CONFIRMED"
    g = 2*np.concatenate([r["dll"] for r in rs]); z = np.concatenate([r["z"] for r in rs])
    o["mechanism_GD_minus_MISH_by_surprise"] = {f"{lo}-{hi if hi < 1e9 else '+'}": round(float(g[(z >= lo) & (z < hi)].sum()), 1)
                                              for lo, hi in ((0, .5), (.5, 1), (1, 2), (2, 3), (3, 5), (5, 1e9))}
    return o
for ds in ("mcguire", "vaghi"): out[ds] = evaluate([r for r in R if r["w"] == ds])
out["ADOPT_GD"] = all(out[ds]["verdict"] == "CONFIRMED" for ds in ("mcguire", "vaghi"))
# reported, not criteria: Vaghi groups separately
for g, nm in ((1, "vaghi_HC"), (0, "vaghi_OCD")): out[nm] = evaluate([r for r in R if r["w"] == "vaghi" and r["group"] == g])
json.dump(out, open(f"{HERE}/summary111.json", "w"), indent=1); print(json.dumps(out, indent=1))
