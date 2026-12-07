import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary101.json")); TX, T2, GR = "#191919", "#666666", "#9c9c9c"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 2, figsize=(14, 4.6), gridspec_kw=dict(width_ratios=[1.6, 1]))
it = sorted(O["tot_vs_AS2"].items(), key=lambda x: x[1]); x = np.arange(len(it))
ax[0].bar(x, [v for _, v in it], .65, color=["#f47230" if k.endswith("-0.27") else "#257de0" for k, _ in it], edgecolor="white", lw=2)
ax[0].axhline(0, color=GR, lw=1); ax[0].axhline(-O["AS2_vs_U"], color="#e24d8b", lw=1.2, ls="--"); ax[0].text(len(it) - .5, -O["AS2_vs_U"] + 600, "M1S-h level", ha="right", fontsize=8, color="#e24d8b")
ax[0].set_xticks(x); ax[0].set_xticklabels([k.replace("_", "\n") for k, _ in it], fontsize=7.5); ax[0].set_xlabel("rate = β0 + β1·noise  (β0 / β1; orange = theory slope −.27)")
ax[0].set_ylabel("Σ ΔBIC vs MiSh-L with free rate"); ax[0].set_title("Every link loses by 18–34k, worse than M1S-h", color=TX, fontsize=10, loc="left")
ks = [O["DO"], O["DL"]]; v = [O[k]["own"] - O[k]["own_AS2"] for k in ks]; ci = [O[k]["own_ci"] for k in ks]
for i in range(2): ax[1].errorbar(i, v[i], yerr=[[v[i] - ci[i][0]], [ci[i][1] - v[i]]], fmt="o", color=["#f47230", "#257de0"][i], ms=9, capsize=3, lw=1.6); ax[1].text(i + .08, v[i], f"{v[i]:+.2f}", va="center", fontsize=9)
ax[1].axhline(0, color=GR, lw=1); ax[1].set_xticks([0, 1]); ax[1].set_xticklabels(["theory slope\n(.75, −.27)", "best fit\n(.85, −.50)"]); ax[1].set_xlim(-.5, 1.6)
ax[1].set_ylabel("own-knob group error vs free rate (pp)"); ax[1].set_title("Behavior clearly worse", color=TX, fontsize=10, loc="left")
fig.suptitle("R101 — The learning rate is not derivable from noise level: it carries its own information", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart101.png", dpi=130)
