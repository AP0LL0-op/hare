import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary88.json")); S = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3", "fou1"]; L = ["2021", "2019", "Loos1", "Loos2", "B1", "B2", "B3", "Fou1"]
NC, AUc, UGc, TX, T2 = "#257de0", "#00b894", "#f47230", "#191919", "#666666"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 3, figsize=(17, 4.7), gridspec_kw=dict(width_ratios=[1.5, 1, 1.5])); x = np.arange(8)
a = ax[0]
for j, (v, c, l) in enumerate((("AU", AUc, "AU: gain = raw gated error trace"), ("UG", UGc, "UG: gain = ungated adaptation to all errors"))):
    a.bar(x + (j - .5)*.38, [O["dBIC"][v]["by_set"][w] for w in S], .36, color=c, label=f"{l} ({O['dBIC'][v]['total']:+,.0f})")
a.axhline(0, color="#999", lw=1); a.axhline(1926/8, color="#bbb", ls=":", lw=1); a.set_xticks(x); a.set_xticklabels(L); a.legend(frameon=False, fontsize=8)
a.set_ylabel("ΔBIC vs M1S-h (lower = better)"); a.set_title("Fit: AU within the grounded bar (≤ +1,926); UG far outside", color=TX, fontsize=10)
a = ax[1]; ks = ["N", "AU", "UG"]; nm = ["M1S-h", "AU", "UG"]; cs = [NC, AUc, UGc]
sh = [O["scores"]["one_" + k]["group7"] for k in ks]; pp = [O["scores"]["pop_" + k]["group7"] for k in ks]
a.bar(np.arange(3) - .2, sh, .38, color=cs, label="shared knobs"); a.bar(np.arange(3) + .2, pp, .38, color=cs, alpha=.45, label="population knobs")
for i in range(3): a.text(i - .2, sh[i] + .08, f"{sh[i]:.2f}", ha="center", fontsize=8); a.text(i + .2, pp[i] + .08, f"{pp[i]:.2f}", ha="center", fontsize=8)
a.set_xticks(range(3)); a.set_xticklabels(nm); a.legend(frameon=False, fontsize=8, loc="upper left"); a.set_ylim(0, 9.5); a.set_ylabel("group behavior error, 7 sets")
a.set_title("Behavior: both worse with shared knobs;\npopulation knobs n.s.", color=TX, fontsize=10)
a = ax[2]
for j, (k, c, l) in enumerate([("N", NC, "M1S-h"), ("AU", AUc, "AU")]): a.bar(x + (j - .5)*.38, [O["scores"]["one_" + k]["by_set"][w] for w in S], .36, color=c, label=l)
a.set_xticks(x); a.set_xticklabels(L); a.legend(frameon=False, fontsize=8); a.set_ylabel("shared-knob behavior error")
a.set_title("AU's shared-knob loss: 2021 medians land on different grid points\n(equivalent knobs a .525 / θ .29 / f .35 vs .6 / .25 / .5)", color=TX, fontsize=10)
fig.suptitle("R88 — Swap 2: f and θ already are fixed noise and a fixed gate in adapted units; the gain must come from the gated noise trace", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart88.png", dpi=130)
