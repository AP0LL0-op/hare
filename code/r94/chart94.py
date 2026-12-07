import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary94.json")); TX, T2, GR = "#191919", "#666666", "#9c9c9c"; CA, CS = "#f47230", "#00b894"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX, "hatch.color": "white", "hatch.linewidth": 1.5})
fig, ax = plt.subplots(1, 3, figsize=(16, 4.8), gridspec_kw=dict(width_ratios=[1, 1.1, 1]))
VS = ["Madd", "Msat", "Gadd", "Gsat"]; col = [CA, CS, CA, CS]; hat = ["", "", "//", "//"]
lab = ["coin flip\nadditive", "coin flip\nsaturating", "graded\nadditive", "graded\nsaturating"]
y = [O["vsU"][v] for v in VS]
for i in range(4): ax[0].bar(i, y[i], .62, color=col[i], hatch=hat[i], edgecolor="white", lw=2)
for i, v in enumerate(y): ax[0].text(i, v + (250 if v > 0 else -250), f"{v:+,.0f}", ha="center", va="bottom" if v > 0 else "top", fontsize=9, color=TX)
ax[0].axhline(0, color=GR, lw=1); ax[0].set_xticks(range(4)); ax[0].set_xticklabels(lab, fontsize=8.5); ax[0].set_ylim(-4500, 10500)
ax[0].set_ylabel("Σ ΔBIC vs M1S-h (lower = better)"); ax[0].set_title("Fit: the graded alarm loses by 7–12k", color=TX, fontsize=10, loc="left")
B = O["bins"]; x = np.arange(3); bl = ["alarm < .1\n(85% of trials)", "alarm .1–.5", "alarm ≥ .5"]
for j, (k, c) in enumerate((("G_M_add", CA), ("G_M_sat", CS))):
    v = B[k]; ax[1].bar(x + (j - .5)*.36, v, .34, color=c, hatch="//", edgecolor="white", lw=2)
    for i in range(3): ax[1].text(x[i] + (j - .5)*.36, v[i] + (120 if v[i] > 0 else -120), f"{v[i]:+,.0f}", ha="center", va="bottom" if v[i] > 0 else "top", fontsize=8.3, color=TX)
ax[1].axhline(0, color=GR, lw=1); ax[1].set_xticks(x); ax[1].set_xticklabels(bl, fontsize=8.5); ax[1].set_ylim(-7300, 3300)
ax[1].text(2.45, 2900, "orange = additive · green = saturating", ha="right", fontsize=8, color=T2)
ax[1].set_ylabel("Σ log-lik, graded − coin flip (+ = graded better)"); ax[1].set_title("Where: graded loses on surprise trials (people jump or don't)", color=TX, fontsize=10, loc="left")
d = [O["beh"][v]["shared"] - O["beh"]["U"]["shared"] for v in VS]; c = O["ci_shared"]
for i, v in enumerate(VS):
    ax[2].errorbar(i, d[i], yerr=[[d[i] - c[v][0]], [c[v][1] - d[i]]], fmt="o" if i < 2 else "s", color=col[i], mfc=col[i] if i < 2 else "white", mew=2, ms=8, capsize=3, lw=1.5)
    ax[2].text(i + .12, d[i], f"{d[i]:+.2f}", va="center", fontsize=8.5, color=TX)
ax[2].axhline(0, color=GR, lw=1); ax[2].set_xticks(range(4)); ax[2].set_xticklabels(lab, fontsize=8.5); ax[2].set_xlim(-.4, 3.6)
ax[2].set_ylabel("group error vs M1S-h (pp, matched shared knobs)"); ax[2].set_title("Behavior: graded clearly worse", color=TX, fontsize=10, loc="left")
fig.suptitle("R94 — Swap 4: the 'change' alarm is all-or-none per trial (coin flip), not graded", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart94.png", dpi=130)
