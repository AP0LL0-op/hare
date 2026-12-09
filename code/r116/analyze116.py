"""R116 analysis against PREREG.md.  python3 analyze116.py A|B"""
import sys, json, numpy as np
HERE = "/home/apollo/biological computing/r110run/bc/r116"; HALF = sys.argv[1] if len(sys.argv) > 1 else "A"
R = json.load(open(f"{HERE}/results116_{HALF}.json"))["R"]; n = len(R); bar = 2*n; rng = np.random.default_rng(116); out = dict(half=HALF, n=n)
for m in ("N21", "MISH", "RBOS", "M1SH", "RBO", "DELTA", "T1"):
    out[f"GD_minus_{m}"] = round(float(sum(r["GD"]["bic"] - r[m]["bic"] for r in R)), 1); out[f"n_GD_better_than_{m}"] = int(sum(r["GD"]["bic"] < r[m]["bic"] for r in R))
out["T1_minus_N21"] = round(float(sum(r["T1"]["bic"] - r["N21"]["bic"] for r in R)), 1)
def gerr(rs, key): return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:12])*100)
def boot(a, b):
    bs = []
    for _ in range(2000):
        q = [R[i] for i in rng.integers(0, n, n)]; bs.append(gerr(q, a) - gerr(q, b))
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
out["behavior"] = dict(GD=gerr(R, "sim_GD"), MISH=gerr(R, "sim_MISH"), N21=gerr(R, "sim_N21"), ci_GD_minus_MISH=boot("sim_GD", "sim_MISH"), ci_GD_minus_N21=boot("sim_GD", "sim_N21"))
g = 2*np.concatenate([r["dll_gd_n21"] for r in R]); z = np.concatenate([r["z"] for r in R]); c = np.concatenate([r["ctx"] for r in R])
out["rawfit_GD_minus_N21_by_context"] = {ctx: round(float(g[c == ctx].sum()), 1) for ctx in ("CP", "OB")}   # + = GD better
out["rawfit_GD_minus_N21_by_surprise"] = {f"{lo}-{hi if hi < 1e9 else '+'}": round(float(g[(z >= lo) & (z < hi)].sum()), 1) for lo, hi in ((0, .5), (.5, 1), (1, 2), (2, 3), (3, 5), (5, 1e9))}
H1 = out["GD_minus_N21"] <= -bar and out["n_GD_better_than_N21"] > n/2
H2 = out["GD_minus_MISH"] <= -bar and out["n_GD_better_than_MISH"] > n/2
H3 = out["GD_minus_RBOS"] <= -bar
H4 = out["behavior"]["ci_GD_minus_MISH"][0] <= 0
out["criteria"] = dict(H1_GD_beats_N21=H1, H2_GD_beats_Mish=H2, H3_GD_beats_RBOS=H3, H4_behavior_not_worse_than_Mish=H4)
out["verdict_headline"] = "GD BEATS N21 on fresh independent data" if H1 else "GD does NOT beat N21 by the pre-registered bar"
out["verdict_graded_rate"] = "CONFIRMED" if (H2 and H4) else "NOT CONFIRMED"
json.dump(out, open(f"{HERE}/summary116_{HALF}.json", "w"), indent=1); print(json.dumps(out, indent=1))
