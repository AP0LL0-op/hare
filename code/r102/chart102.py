import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary102.json")); TX, T2, GR = "#191919", "#666666", "#9c9c9c"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 3, figsize=(16, 4.6), gridspec_kw=dict(width_ratios=[1.1, .9, 1.2]))
es = list(O["G"]); v = [O["G"][e] for e in es]
ax[0].plot(range(len(es)), v, "-o", color="#257de0", lw=2, ms=8); ax[0].axhline(0, color=GR, lw=1)
for i, x in enumerate(v): ax[0].text(i, x + 120, f"{x:+,.0f}", ha="center", fontsize=8.5, color=TX)
ax[0].set_xticks(range(len(es))); ax[0].set_xticklabels([f"{float(e):g}\n(~{1/float(e):.0f} trials)" for e in es], fontsize=8)
ax[0].set_ylabel("Σ ΔBIC vs η = .015"); ax[0].set_title("Shared η: .015 is the best value", color=TX, fontsize=10, loc="left"); ax[0].set_ylim(-500, 3900)
y = [O["ET"], O["EP"]]; ax[1].bar([0, 1], y, .55, color=["#f47230", "#ee7fac"], edgecolor="white", lw=2); ax[1].axhline(0, color=GR, lw=1); ax[1].axhspan(-1926, 1926, color=GR, alpha=.12, lw=0)
for i, x in enumerate(y): ax[1].text(i, x + 80, f"{x:+,.0f}", ha="center", fontsize=9, color=TX)
ax[1].set_xticks([0, 1]); ax[1].set_xticklabels(["set by the task\n(no parameter)", "per-person\ntrait (6th knob)"], fontsize=8.5); ax[1].set_ylabel("Σ ΔBIC vs MiSh-L (η .015)")
ax[1].set_title("Neither beats the constant", color=TX, fontsize=10, loc="left")
SETS = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3", "fou1"]; L = ["2021", "2019", "Loos1", "Loos2", "B1", "B2", "B3", "Fou1"]; E = [0.005, 0.01, 0.015, 0.03, 0.06]
cols = ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]; bottom = np.zeros(8)
for e, c in zip(E, cols):
    frac = np.array([O["EP_eta_by_set"][w].get(str(e), 0)/sum(O["EP_eta_by_set"][w].values()) for w in SETS])
    ax[2].bar(range(8), frac, .7, bottom=bottom, color=c, edgecolor="white", lw=1.5, label=f"η {e:g}"); bottom += frac
ax[2].set_xticks(range(8)); ax[2].set_xticklabels(L, fontsize=8.5); ax[2].set_ylabel("share of people"); ax[2].legend(frameon=False, fontsize=7.5, ncol=5, loc="upper center", bbox_to_anchor=(.5, 1.12))
ax[2].set_title("Per-person η piles at the grid ends; Fou1 (fast-changing noise) picks slow", color=TX, fontsize=9.5, loc="left", pad=22)
fig.suptitle("R102 — η stays a constant: .015 (≈ 67-trial memory) is the best value; not set by the task, not worth a per-person trait", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart102.png", dpi=130)
