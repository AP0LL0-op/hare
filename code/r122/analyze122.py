"""R122 analysis against PREREG.md.  python3 analyze122.py A|B"""
import sys, json, numpy as np
HERE = "/home/apollo/biological computing/r110run/bc/r122"; HALF = sys.argv[1] if len(sys.argv) > 1 else "A"
R = json.load(open(f"{HERE}/results122_{HALF}.json"))["R"]; n = len(R); bar = 2*n; rng = np.random.default_rng(122); out = dict(half=HALF, n=n)
d = np.array([r["EN"]["bic"] - r["GD"]["bic"] for r in R]); nz = d[np.abs(d) > 1e-9]
out["EN_minus_GD"] = round(float(d.sum()), 1); out["n_EN_better"] = int((d < -1e-9).sum()); out["n_tied"] = int((np.abs(d) <= 1e-9).sum()); out["n_EN_worse"] = int((d > 1e-9).sum())
for m in ("N21", "MISH", "RBOS"):
    for v in ("EN", "GD"):
        out[f"{v}_minus_{m}"] = round(float(sum(r[v]["bic"] - r[m]["bic"] for r in R)), 1); out[f"n_{v}_better_than_{m}"] = int(sum(r[v]["bic"] < r[m]["bic"] for r in R))
out["by_experiment_EN_minus_GD"] = {w: round(float(sum(r["EN"]["bic"] - r["GD"]["bic"] for r in R if r["w"] == w)), 1) for w in sorted({r["w"] for r in R})}
def gerr(rs, key): return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:12])*100)
def berr(rs, key, j): return float(abs(np.nanmean([r[key][j] for r in rs]) - np.nanmean([r["obs"][j] for r in rs])))
def boot(f):
    bs = []
    for _ in range(2000):
        q = [R[i] for i in rng.integers(0, n, n)]; bs.append(f(q))
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
beh = {}
for j, name in ((0, "stickiness"), (1, "drift")):
    beh[name] = dict(observed=float(np.nanmean([r["obs"][j] for r in R])), sim_GD=float(np.nanmean([r["beh_GD"][j] for r in R])), sim_EN=float(np.nanmean([r["beh_EN"][j] for r in R])),
                     err_GD=berr(R, "beh_GD", j), err_EN=berr(R, "beh_EN", j), ci_errEN_minus_errGD=boot(lambda q, j=j: berr(q, "beh_EN", j) - berr(q, "beh_GD", j)))
beh["profile"] = dict(err_GD=gerr(R, "sim_GD"), err_EN=gerr(R, "sim_EN"), ci_EN_minus_GD=boot(lambda q: gerr(q, "sim_EN") - gerr(q, "sim_GD")))
out["behavior"] = beh
H1 = out["EN_minus_GD"] <= -bar and out["n_EN_better"] > out["n_EN_worse"]
H2 = beh["stickiness"]["ci_errEN_minus_errGD"][1] < 0
H3 = beh["drift"]["ci_errEN_minus_errGD"][1] < 0
H4 = beh["profile"]["ci_EN_minus_GD"][0] <= 0
out["criteria"] = dict(H1_EN_beats_GD_fit=H1, H2_EN_closer_on_stickiness=H2, H3_EN_closer_on_drift_reported_only=H3, H4_profile_not_worse=H4)
out["verdict"] = "EN CONFIRMED -> adopt into HARE" if (H1 and H2 and H4) else "EN NOT CONFIRMED by the pre-registered rule"
json.dump(out, open(f"{HERE}/summary122_{HALF}.json", "w"), indent=1); print(json.dumps(out, indent=1))
