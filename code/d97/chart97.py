import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S = json.load(open("/home/claude/bc/d96/sims96.json")); TX, T2, GR = "#191919", "#666666", "#9c9c9c"; CU, CA = "#257de0", "#f2a600"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
COST = ["pt1", "b1", "b2", "b3"]; TY = ["hold", "wrong-way", "partial\n(0–.8)", "full\n(>.8)"]
fig, ax = plt.subplots(1, 3, figsize=(16, 4.6), sharey=True)
for k, (lab, lo, hi) in enumerate((("low rate (a ≤ .45)", 0, .46), ("mid rate (a .6–.7)", .55, .75), ("high rate (a ≥ .8)", .79, 1.1))):
    rs = [r for r in S if r["w"] in COST and lo <= r["k_AS"]["a"] < hi]; x = np.arange(4)
    for j, (m, c, nm) in enumerate((("U", CU, "M1S-h (proportional)"), ("AS", CA, "MiSh-L (saturating)"))):
        dm = np.nanmean([np.array(r["own_" + m][:12]) - np.array(r["h"][:12]) for r in rs], 0)
        v = [float(np.nanmean([dm[b*4 + t] for b in (0, 1)]))*100 for t in range(4)]
        ax[k].bar(x + (j - .5)*.38, v, .36, color=c, edgecolor="white", lw=2, label=nm)
        for i in range(4): ax[k].text(x[i] + (j - .5)*.38, v[i] + (.25 if v[i] >= 0 else -.25), f"{v[i]:+.1f}", ha="center", va="bottom" if v[i] >= 0 else "top", fontsize=8, color=TX)
    ax[k].axhline(0, color=GR, lw=1); ax[k].set_xticks(x); ax[k].set_xticklabels(TY, fontsize=8.5); ax[k].set_title(f"{lab}, n = {len(rs)}", color=TX, fontsize=10, loc="left")
ax[0].set_ylabel("model − people (pp), small+mid errors\nBruckner 1–3 + Loosen 1"); ax[0].legend(frameon=False, fontsize=8, loc="lower left"); ax[0].set_ylim(-11.5, 6.5)
fig.suptitle("D97 — The new law gives slow learners too much jitter (fewer partial moves, more wrong-way) and helps fast learners", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart97.png", dpi=130)
