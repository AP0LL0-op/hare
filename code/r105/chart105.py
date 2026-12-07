import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
X = json.load(open("seal105_B.json")); B = X["summary"]; R = X["R"]; TX, T2, GR = "#191919", "#666666", "#9c9c9c"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 3, figsize=(16, 4.6), gridspec_kw=dict(width_ratios=[1.1, 1.3, .8]))
ks = ["M1Sh", "M1N", "RBOS"]; nm = ["M1S-h", "M1N", "fair Bayesian\n(RBO-S)"]; v = [-B["dBIC_MiShL_vs"][k] for k in ks]
ax[0].bar(range(3), v, .6, color=["#257de0", "#f47230", "#00b894"], edgecolor="white", lw=2); ax[0].axhline(0, color=GR, lw=1); ax[0].axhline(438, color=GR, lw=1, ls="--")
for i, x in enumerate(v): ax[0].text(i, x + (150 if x >= 0 else -150), f"{x:+,.0f}", ha="center", va="bottom" if x >= 0 else "top", fontsize=9, color=TX)
ax[0].text(2.4, 520, "bar (+438)", ha="right", fontsize=8, color=T2); ax[0].set_xticks(range(3)); ax[0].set_xticklabels(nm, fontsize=8.5)
ax[0].set_ylabel("how much worse than Mish (Σ ΔBIC)"); ax[0].set_title(f"Fit: beats M1S-h in total; fair Bayesian ties (textbook RBO +{-B['dBIC_MiShL_vs']['RBO']:,.0f})", color=TX, fontsize=9.5, loc="left")
d = np.sort([r["MiShL"]["bic"] - r["M1Sh"]["bic"] for r in R]); ax[1].bar(range(len(d)), np.clip(d, -60, 60), 1., color=["#008a17" if x < 0 else "#e24d8b" for x in d])
ax[1].axhline(np.log(290), color=T2, lw=1, ls="--"); ax[1].text(5, np.log(290) + 2, "cost of Mish's extra dial (5.7)", fontsize=8, color=T2)
ax[1].axhline(0, color=GR, lw=1); ax[1].set_xticks([]); ax[1].set_xlabel("219 sealed people (sorted; clipped at ±60)"); ax[1].set_ylabel("Mish − M1S-h (ΔBIC)")
ax[1].set_title(f"P1 fails: better for only {B['n_better_than_M1Sh']} of 219 (needed > 109)", color=TX, fontsize=10, loc="left")
dd = B["beh"]["MiShL"] - B["beh"]["M1Sh"]; lo, hi = B["beh_ci"]; ax[2].errorbar(0, dd, yerr=[[dd - lo], [hi - dd]], fmt="o", color="#f2a600", ms=10, capsize=4, lw=1.8)
ax[2].axhline(0, color=GR, lw=1); ax[2].set_xlim(-1, 1); ax[2].set_xticks([0]); ax[2].set_xticklabels(["Mish − M1S-h"]); ax[2].text(.08, dd, f"{dd:+.2f}\n[{lo:+.2f}, {hi:+.2f}]", va="center", fontsize=9)
ax[2].set_ylabel("own-knob group error (pp)"); ax[2].set_title("P3 passes: behavior better", color=TX, fontsize=10, loc="left")
fig.suptitle("R105 — Second sealed test (Seow & Gillan, 219 untouched people, Vaghi task): NOT CONFIRMED (P1 fails on the majority rule)", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart105.png", dpi=130)
