import json, numpy as np, matplotlib, collections; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary98.json")); TX, T2, GR = "#191919", "#666666", "#9c9c9c"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 3, figsize=(16.5, 4.8), gridspec_kw=dict(width_ratios=[1.15, 1.15, .8]))
nm = ["additive\n.25", "saturating\n.55√(a(1−a))", "capped\nmin(.45a,.28)", "prop. × sat.\n.70·a√(1−a)", "per-person c\n(trait)"]
col = ["#f47230", "#00b894", "#f2a600", "#257de0", "#ee7fac"]
bic = [-2888, -2864, O["dBIC"]["Q2_28"]["total"], O["dBIC"]["Q1_70"]["total"], O["dBIC"]["FC"]["total"]]
ax[0].bar(range(5), bic, .62, color=col, edgecolor="white", lw=2); ax[0].axhline(0, color=GR, lw=1)
for i, v in enumerate(bic): ax[0].text(i, v - 150, f"{v:+,.0f}", ha="center", va="top", fontsize=8.8, color=TX)
ax[0].set_xticks(range(5)); ax[0].set_xticklabels(nm, fontsize=8); ax[0].set_ylim(-10500, 600)
ax[0].set_ylabel("Σ ΔBIC vs M1S-h (lower = better)"); ax[0].set_title("Fit (first two from D91/D93)", color=TX, fontsize=10, loc="left")
gap = [(.23, [.02, .39]), (.29, [.03, .51]), (O["own_gap"]["Q2_28"], O["own_ci"]["Q2_28"]), (O["own_gap"]["Q1_70"], O["own_ci"]["Q1_70"]), (O["own_gap"]["FC"], O["own_ci"]["FC"])]
for i, (v, ci) in enumerate(gap):
    ax[1].errorbar(i, v, yerr=[[v - ci[0]], [ci[1] - v]], fmt="o", color=col[i], ms=8, capsize=3, lw=1.5); ax[1].text(i + .1, v, f"{v:+.2f}", va="center", fontsize=8.5, color=TX)
ax[1].axhline(0, color=GR, lw=1); ax[1].set_xticks(range(5)); ax[1].set_xticklabels(nm, fontsize=8); ax[1].set_xlim(-.4, 4.6)
ax[1].set_ylabel("own-knob group error vs M1S-h (pp)"); ax[1].set_title("Behavior gate: last three pass (CI reaches 0)", color=TX, fontsize=10, loc="left")
T = [t["fit"]["c"] for t in json.load(open("/home/claude/bc/d90/t1.json")) if "fit" in t]; cc = sorted(collections.Counter(T).items())
ax[2].bar(range(len(cc)), [n for _, n in cc], .7, color="#ee7fac", edgecolor="white", lw=2)
for i, (_, n) in enumerate(cc): ax[2].text(i, n + 4, str(n), ha="center", fontsize=8, color=TX)
ax[2].set_xticks(range(len(cc))); ax[2].set_xticklabels([f"{c:g}" for c, _ in cc]); ax[2].set_xlabel("person's fitted c (grid)"); ax[2].set_ylabel("people")
ax[2].set_title("c is a trait: median .35 (IQR .25–.6)", color=TX, fontsize=10, loc="left")
fig.suptitle("R98 — Rate noise is best as a per-person trait (−9,191, behavior ok); best single constant: proportional × saturating (−4,741)", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart98.png", dpi=130)
