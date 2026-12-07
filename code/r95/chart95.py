import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary95.json")); TX, T2, GR = "#191919", "#666666", "#9c9c9c"; CB, CO, CA = "#257de0", "#f47230", "#00b894"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw=dict(width_ratios=[1.2, 1]))
y = [O["DWU"]["total"], O["B55"]["total"], O["DWU"]["total"] + O["B55"]["total"], O["AS"]["total"]]; c = [CB, CA, GR, CO]
lab = ["Gaussian change\ndetector alone", "saturating rate\nnoise alone", "sum of parts\n(expected)", "assembled\nlocal MiSh"]
ax[0].bar(range(4), y, .62, color=c, edgecolor="white", lw=2); ax[0].axhline(0, color=GR, lw=1); ax[0].axhspan(0, 1926, color=GR, alpha=.12, lw=0)
ax[0].text(3.45, 1700, "allowed cost (+1,926)", ha="right", va="top", fontsize=8, color=T2)
for i, v in enumerate(y): ax[0].text(i, v - 120, f"{v:+,.0f}", ha="center", va="top", fontsize=9, color=TX)
ax[0].set_xticks(range(4)); ax[0].set_xticklabels(lab, fontsize=8.5); ax[0].set_ylim(-3700, 2200)
ax[0].set_ylabel("Σ ΔBIC vs M1S-h (lower = better)"); ax[0].set_title(f"Fit: parts add up (interaction {O['interaction']:+,.0f})", color=TX, fontsize=10, loc="left")
B = O["beh"]; ks = ["U", "B", "AS"]; nm = ["M1S-h", "saturating\nonly", "assembled"]; cc = [CB, CA, CO]; x = np.arange(3)
for j, (key, mk) in enumerate((("shared", "o"), ("pop", "D"))):
    for i, k in enumerate(ks):
        ax[1].plot(i + (j - .5)*.3, B[k][key], mk, color=cc[i], mfc=cc[i] if j == 0 else "white", mew=2, ms=9)
        ax[1].text(i + (j - .5)*.3 + .07, B[k][key], f"{B[k][key]:.2f}", va="center", fontsize=8.5, color=TX)
ax[1].set_xticks(x); ax[1].set_xticklabels(nm, fontsize=8.5); ax[1].set_ylim(4, 7.5); ax[1].set_xlim(-.5, 2.7)
ax[1].text(-.45, 7.4, "● matched shared knobs (pre-registered): CI vs M1S-h [−.08, +.04]\n◇ own medians: +.60 [.22, .87] — open issue", fontsize=7.8, color=T2, va="top")
ax[1].set_ylabel("group error (pp, lower = better)"); ax[1].set_title("Behavior: matched knobs equal; own medians worse", color=TX, fontsize=10, loc="left")
fig.suptitle("R95 — Assembled local MiSh holds: −2,677 BIC vs M1S-h, behavior unchanged at matched knobs", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart95.png", dpi=130)
