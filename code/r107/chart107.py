import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary107.json")); TX, T2, GR = "#191919", "#666666", "#9c9c9c"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 3, figsize=(16, 4.6), gridspec_kw=dict(width_ratios=[1.2, 1, .8]))
nm = ["fair\nBayesian", "shared boost\n(R106)", "per-person\ndial", f"task-stability\n(g {O['tb'].split('_')[1]})"]; col = ["#00b894", "#9c9c9c", "#ee7fac", "#f2a600"]
v = [O["seow"]["RBOS"], O["seow"]["R106"], O["seow"]["PB"], O["seow"]["TB"][O["tb"]]]
ax[0].bar(range(4), v, .6, color=col, edgecolor="white", lw=2); ax[0].axhline(0, color=GR, lw=1); ax[0].axhline(-874, color="#257de0", lw=1.2, ls="--"); ax[0].text(3.45, -840, "pass bar −874", ha="right", fontsize=8, color="#257de0")
for i, x in enumerate(v): ax[0].text(i, x + (40 if x >= 0 else -40), f"{x:+,.0f}", ha="center", va="bottom" if x >= 0 else "top", fontsize=9, color=TX)
ax[0].set_xticks(range(4)); ax[0].set_xticklabels(nm, fontsize=8.5); ax[0].set_ylabel("Σ ΔBIC vs Mish, Seow 437 (lower = better)"); ax[0].set_title("Fit on Seow: neither new form passes", color=TX, fontsize=10, loc="left")
for i, (k, s) in enumerate((("PB", "seow"), ("TB", "seow"), ("PB", "dev"), ("TB", "dev"))):
    b = O[s][k + "_beh"]; d = b["best"] - b["mish"]; ax[1].errorbar(i, d, yerr=[[d - b["ci"][0]], [b["ci"][1] - d]], fmt="o", color=col[2] if k == "PB" else col[3], ms=8, capsize=3, lw=1.5)
    ax[1].text(i + .08, d, f"{d:+.2f}", va="center", fontsize=8.5)
ax[1].axhline(0, color=GR, lw=1); ax[1].set_xticks(range(4)); ax[1].set_xticklabels(["dial\nSeow", "stability\nSeow", "dial\ndev", "stability\ndev"], fontsize=8.5); ax[1].set_xlim(-.5, 3.6)
ax[1].set_ylabel("own-knob group error vs Mish (pp)"); ax[1].set_title("Behavior: both improve it", color=TX, fontsize=10, loc="left")
r = O["retest_g"]; ax[2].errorbar(0, r["rho"], yerr=[[r["rho"] - r["ci"][0]], [r["ci"][1] - r["rho"]]], fmt="o", color=col[2], ms=9, capsize=4, lw=1.6)
ax[2].axhline(0, color=GR, lw=1); ax[2].set_xlim(-1, 1); ax[2].set_xticks([0]); ax[2].set_xticklabels(["boost dial\nsession 1 → 2"]); ax[2].text(.08, r["rho"], f"ρ {r['rho']:.2f}\n[{r['ci'][0]:+.2f}, {r['ci'][1]:+.2f}]", va="center", fontsize=9)
ax[2].set_ylabel("test–retest ρ (Loosen, 219)"); ax[2].set_title("Physiology check: weak, CI touches 0", color=TX, fontsize=10, loc="left"); ax[2].set_ylim(-.2, .7)
fig.suptitle("R107 — Boost as a per-person dial or tied to task stability: neither passes on fit; both help behavior", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart107.png", dpi=130)
