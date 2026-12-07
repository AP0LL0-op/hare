import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary89.json")); R = json.load(open("fits89.json")); S = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3", "fou1"]; L = ["2021", "2019", "Loos1", "Loos2", "B1", "B2", "B3", "Fou1"]
NC, PC, TX, T2 = "#257de0", "#f47230", "#191919", "#666666"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 3, figsize=(16, 4.5), gridspec_kw=dict(width_ratios=[1.5, .9, 1]))
a = ax[0]; a.bar(np.arange(8), [O["dBIC"]["PF"]["by_set"][w] for w in S], .6, color=PC); a.axhline(0, color="#999", lw=1); a.set_xticks(range(8)); a.set_xticklabels(L)
a.set_ylabel("ΔBIC vs M1S-h (lower = better)"); a.set_title(f"Fit: spread ∝ √|u| (spike-count-like) loses in every set\ntotal {O['dBIC']['PF']['total']:+,.0f}; better for {100*O['dBIC']['PF']['share_better']:.0f}% of people", color=TX, fontsize=10)
a = ax[1]; ks = [("κ = c²/2", "PFh"), ("κ = c²", "PF"), ("κ = 2c²", "PF2")]; v = [sum(r[k]["bic"] - r["N"]["bic"] for r in R) for _, k in ks]
a.bar(range(3), v, .55, color=PC); a.set_xticks(range(3)); a.set_xticklabels([l for l, _ in ks]); a.set_title("Not a tuning problem:\nevery κ loses", color=TX, fontsize=10)
for i, x in enumerate(v): a.text(i, x + 300, f"{x:+,.0f}", ha="center", fontsize=8.5)
a = ax[2]; sh = [O["scores"]["one_N"]["group7"], O["scores"]["one_PF"]["group7"]]; pp = [O["scores"]["pop_N"]["group7"], O["scores"]["pop_PF"]["group7"]]
a.bar(np.arange(2) - .2, sh, .38, color=[NC, PC], label="shared knobs"); a.bar(np.arange(2) + .2, pp, .38, color=[NC, PC], alpha=.45, label="population knobs")
for i in range(2): a.text(i - .2, sh[i] + .08, f"{sh[i]:.2f}", ha="center", fontsize=8); a.text(i + .2, pp[i] + .08, f"{pp[i]:.2f}", ha="center", fontsize=8)
a.set_xticks(range(2)); a.set_xticklabels(["M1S-h\n(spread ∝ |u|)", "spread ∝ √|u|"]); a.legend(frameon=False, fontsize=8, loc="upper left"); a.set_ylim(0, 9.5)
a.set_ylabel("group behavior error, 7 sets"); a.set_title("Behavior: worse at both knob levels", color=TX, fontsize=10)
fig.suptitle("R89 — Swap 3: update spread grows in proportion to the update (constant CV = multiplicative gain noise), not like spike-count noise", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart89.png", dpi=130)
