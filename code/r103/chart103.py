import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary103.json")); TX, T2, GR = "#191919", "#666666", "#9c9c9c"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
nm = ["learned\n(current)", f"shared constant\nq = {O['qf']}", "derived from\nnoise", "per-person\ntrait"]; col = ["#257de0", "#f47230", "#00b894", "#ee7fac"]
y = [0, O["T"]["QF"][O["qf"]], O["T"]["QD"][O["qd"]], O["T"]["QT"]]
ax[0].axhspan(-1926, 1926, color=GR, alpha=.12, lw=0); ax[0].bar(range(4), y, .6, color=col, edgecolor="white", lw=2); ax[0].axhline(0, color=GR, lw=1)
for i, v in enumerate(y): ax[0].text(i, v + (60 if v >= 0 else -60), f"{v:+,.0f}", ha="center", va="bottom" if v >= 0 else "top", fontsize=9, color=TX)
ax[0].text(3.45, 1800, "within the ±1,926 bar", ha="right", va="top", fontsize=8, color=T2); ax[0].set_ylim(-2200, 2200)
ax[0].set_xticks(range(4)); ax[0].set_xticklabels(nm, fontsize=8.5); ax[0].set_ylabel("Σ ΔBIC vs learned q"); ax[0].set_title("Fit: all four forms tie", color=TX, fontsize=10, loc="left")
for i, k in enumerate(("QF", "QD", "QT")):
    b = O["beh"][k]; v = b["own"] - b["base"]; ax[1].errorbar(i + 1, v, yerr=[[v - b["ci"][0]], [b["ci"][1] - v]], fmt="o", color=col[i + 1], ms=9, capsize=3, lw=1.6); ax[1].text(i + 1.08, v, f"{v:+.2f}", va="center", fontsize=9)
ax[1].plot(0, 0, "o", color=col[0], ms=9); ax[1].axhline(0, color=GR, lw=1); ax[1].set_xticks(range(4)); ax[1].set_xticklabels(nm, fontsize=8.5); ax[1].set_xlim(-.5, 3.7)
ax[1].set_ylabel("own-knob group error vs learned q (pp)"); ax[1].set_title("Behavior: only the shared constant is reliably worse", color=TX, fontsize=10, loc="left")
fig.suptitle("R103 — q's form is unresolved on fit; a fixed constant hurts behavior → keep learned q (decision, not a finding)", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart103.png", dpi=130)
