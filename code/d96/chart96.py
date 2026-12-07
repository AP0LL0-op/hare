import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary96.json")); TX, T2, GR = "#191919", "#666666", "#9c9c9c"; C = {"E": "#f47230", "B55": "#00b894", "AS": "#f2a600"}
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 2, figsize=(14, 4.8), gridspec_kw=dict(width_ratios=[1, 1.3]))
MED = {"E": (.27, [.09, .48]), "B55": (.62, [.30, .82]), "AS": (.60, [.22, .87])}; ms = ["E", "B55", "AS"]; nm = ["additive .25", "saturating", "assembled MiSh-L"]
for i, m in enumerate(ms):
    for j, (v, ci, mk) in enumerate(((MED[m][0], MED[m][1], "D"), (O["gap"][m], O["ci"][m], "o"))):
        x = i + (j - .5)*.32; ax[0].errorbar(x, v, yerr=[[v - ci[0]], [ci[1] - v]], fmt=mk, color=C[m], mfc="white" if j == 0 else C[m], mew=2, ms=8, capsize=3, lw=1.5)
        ax[0].text(x + .06, v, f"{v:+.2f}", fontsize=8.5, color=TX, va="center")
ax[0].axhline(0, color=GR, lw=1); ax[0].set_xticks(range(3)); ax[0].set_xticklabels(nm, fontsize=8.5); ax[0].set_xlim(-.5, 2.75)
ax[0].text(-.45, .86, "◇ set-median knobs   ● each person's own knobs", fontsize=8, color=T2)
ax[0].set_ylabel("group error vs M1S-h (pp, + = worse)"); ax[0].set_title("About half the gap was the medians; half is real", color=TX, fontsize=10, loc="left")
SETS = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3", "fou1"]; L = ["2021", "2019", "Loos1", "Loos2", "B1", "B2", "B3", "Fou1"]; x = np.arange(8)
for j, m in enumerate(("E", "AS")):
    v = [O["by_set"][m][w] - O["by_set"]["U"][w] for w in SETS]; ax[1].bar(x + (j - .5)*.38, v, .36, color=C[m], edgecolor="white", lw=2, label=nm[ms.index(m)])
ax[1].axhline(0, color=GR, lw=1); ax[1].set_xticks(x); ax[1].set_xticklabels(L); ax[1].legend(frameon=False, fontsize=8, loc="upper right")
ax[1].set_ylabel("own-knob group error vs M1S-h (pp)"); ax[1].set_title("Where: better in Nassar 2019 and Fou1, worse in Bruckner and Loosen 1", color=TX, fontsize=10, loc="left")
fig.suptitle("D96 — With each person's own knobs, the new rate-noise laws still cost ~.2–.3 pp of group behavior", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart96.png", dpi=130)
