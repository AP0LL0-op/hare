import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary99.json")); TX, T2, GR = "#191919", "#666666", "#9c9c9c"; CB, CP, CO = "#257de0", "#ee7fac", "#f47230"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 2, figsize=(14, 4.8), gridspec_kw=dict(width_ratios=[1.1, 1.3]))
y = [O["DW_U"]["total"], O["FC_U"]["total"], O["DW_U"]["total"] + O["FC_U"]["total"], O["AS2_U"]["total"]]
ax[0].bar(range(4), y, .62, color=[CB, CP, GR, CO], edgecolor="white", lw=2); ax[0].axhline(0, color=GR, lw=1)
for i, v in enumerate(y): ax[0].text(i, v - 200, f"{v:+,.0f}", ha="center", va="top", fontsize=9, color=TX)
ax[0].set_xticks(range(4)); ax[0].set_xticklabels(["Gaussian change\ndetector alone", "per-person noise\nalone", "sum of parts", "assembled\nMiSh-L"], fontsize=8.5); ax[0].set_ylim(-10800, 800)
ax[0].set_ylabel("Σ ΔBIC vs M1S-h (lower = better)"); ax[0].set_title(f"Fit: parts add up (interaction {O['interaction']:+,.0f})", color=TX, fontsize=10, loc="left")
SETS = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3", "fou1"]; L = ["2021", "2019", "Loos1", "Loos2", "B1", "B2", "B3", "Fou1*"]; x = np.arange(8)
for j, (m, c, nm) in enumerate((("U", CB, "M1S-h"), ("AS2", CO, "MiSh-L"))):
    v = [O["own_by_set"][m][w] for w in SETS]; ax[1].bar(x + (j - .5)*.38, v, .36, color=c, edgecolor="white", lw=2, label=nm)
ax[1].set_xticks(x); ax[1].set_xticklabels(L); ax[1].legend(frameon=False, fontsize=8.5, loc="upper center", ncol=2); ax[1].set_ylim(0, 6.2)
ax[1].set_ylabel("own-knob group error (pp, lower = better)")
ax[1].set_title(f"Behavior: {O['own']['AS2']:.2f} vs {O['own']['U']:.2f} overall (CI of diff {O['own_ci'][0]:+.2f}..{O['own_ci'][1]:+.2f}); *Fou1 not in mean", color=TX, fontsize=10, loc="left")
fig.suptitle("R99 — MiSh-L with per-person noise holds: −9,074 BIC vs M1S-h, group behavior equal or better", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart99.png", dpi=130)
