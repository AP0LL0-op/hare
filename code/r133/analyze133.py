"""R133 analysis against PREREG133.md.  python3 analyze133.py A|B"""
import sys, json, numpy as np
from scipy.stats import wilcoxon
HERE = "/home/apollo/biological computing/r110run/bc/r133"; SPLIT = sys.argv[1] if len(sys.argv) > 1 else "A"
R = json.load(open(f"{HERE}/results133_{SPLIT}.json"))["R"]; n = len(R); bar = 2*n; rng = np.random.default_rng(133); out = dict(split=SPLIT, n=n)
d = np.array([r["H6"]["bic"] - r["GD"]["bic"] for r in R])
out["H6_minus_GD"] = round(float(d.sum()), 1); out["per_person"] = round(float(d.mean()), 2); out["n_H6_better"] = int((d < 0).sum())
out["wilcoxon_p_one_sided"] = float(wilcoxon(d, alternative="less").pvalue)
out["k_counts"] = {str(k): int(sum(r["H6"]["k"] == k for r in R)) for k in sorted({r["H6"]["k"] for r in R})}
for m in ("N21B", "RBOSB", "MISH"):
    for v in ("H6", "GD"):
        out[f"{v}_minus_{m}"] = round(float(sum(r[v]["bic"] - r[m]["bic"] for r in R)), 1); out[f"n_{v}_better_than_{m}"] = int(sum(r[v]["bic"] < r[m]["bic"] for r in R))
out["H6SU_minus_H6"] = round(float(sum(r["H6SU"]["bic"] - r["H6"]["bic"] for r in R)), 1)
out["by_study_H6_minus_GD"] = {s: round(float(sum(r["H6"]["bic"] - r["GD"]["bic"] for r in R if r["study"] == s)), 1) for s in sorted({r["study"] for r in R})}
cp = [r for r in R if r["copier"]]; out["copiers"] = dict(n=len(cp), H6_minus_GD=round(float(sum(r["H6"]["bic"] - r["GD"]["bic"] for r in cp)), 1),
                                                       others_H6_minus_GD=round(float(sum(r["H6"]["bic"] - r["GD"]["bic"] for r in R if not r["copier"])), 1))
def gerr(rs, key): return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:12])*100)
def berr(rs, key, j): return float(abs(np.nanmean([r[key][j] for r in rs]) - np.nanmean([r["obs"][j] for r in rs])))
def boot(f):
    bs = []
    for _ in range(2000):
        q = [R[i] for i in rng.integers(0, n, n)]; bs.append(f(q))
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
beh = {}
for j, name in ((0, "full_jump_share"), (1, "zero_share")):
    beh[name] = dict(observed=float(np.nanmean([r["obs"][j] for r in R])), sim_GD=float(np.nanmean([r["beh_GD"][j] for r in R])), sim_H6=float(np.nanmean([r["beh_H6"][j] for r in R])),
                     err_GD=berr(R, "beh_GD", j), err_H6=berr(R, "beh_H6", j), ci_errH6_minus_errGD=boot(lambda q, j=j: berr(q, "beh_H6", j) - berr(q, "beh_GD", j)))
beh["profile"] = dict(err_GD=gerr(R, "sim_GD"), err_H6=gerr(R, "sim_H6"), ci_H6_minus_GD=boot(lambda q: gerr(q, "sim_H6") - gerr(q, "sim_GD")))
out["behavior"] = beh
P1 = out["H6_minus_GD"] <= -bar and out["wilcoxon_p_one_sided"] < .05
P2 = beh["profile"]["ci_H6_minus_GD"][0] <= 0
out["criteria"] = dict(P1_fit_sum_and_wilcoxon=P1, P2_profile_not_worse=P2)
out["verdict"] = "HARE-6 CONFIRMED -> adopt jumpiness k into HARE" if (P1 and P2) else "HARE-6 NOT CONFIRMED by the pre-registered rule"
json.dump(out, open(f"{HERE}/summary133_{SPLIT}.json", "w"), indent=1); print(json.dumps(out, indent=1))
