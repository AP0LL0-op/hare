import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("/home/claude/bc/r84/summary84b.json")); ALL = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3", "fou1"]; LAB = ["2021", "2019", "Loos1", "Loos2", "B1", "B2", "B3", "Fou1"]
NC, L1c, L0c, TX, T2 = "#257de0", "#f47230", "#9c9c9c", "#191919", "#666666"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 3, figsize=(17, 4.8), gridspec_kw=dict(width_ratios=[1.6, 1, 1.6])); x = np.arange(8)
a = ax[0]
for j, (v, c) in enumerate((("L1", L1c), ("L0", L0c))):
    a.bar(x + (j - .5)*.38, [O["dBIC"][v]["by_set"][w] for w in ALL], .36, color=c, label=f"{v}: total {O['dBIC'][v]['total']:+,.0f} ({100*O['dBIC'][v]['share_better']:.0f}% of people better)")
a.axhline(0, color="#999", lw=1); a.set_xticks(x); a.set_xticklabels(LAB); a.legend(frameon=False, fontsize=8); a.set_ylabel("ΔBIC vs M1S-h (lower = local rule better)")
a.set_title("Fit: local spread rule vs M1S-h's Bayesian noise layer\n(grounded bar: ≤ +1,926 total)", color=TX, fontsize=10); a.grid(axis="y", color="#eee"); a.set_axisbelow(True)
a = ax[1]; ks = ["N", "L1", "L0"]; nm = ["M1S-h\n(Bayesian t)", "L1\n(local, count step)", "L0\n(local, fixed step)"]
sh = [O["scores"]["one_" + k]["group7"] for k in ks]; pp = [O["scores"]["pop_" + k]["group7"] for k in ks]
a.bar(np.arange(3) - .2, sh, .38, color=[NC, L1c, L0c], label="shared knobs"); a.bar(np.arange(3) + .2, pp, .38, color=[NC, L1c, L0c], alpha=.45, label="population knobs")
for i in range(3): a.text(i - .2, sh[i] + .08, f"{sh[i]:.2f}", ha="center", fontsize=8); a.text(i + .2, pp[i] + .08, f"{pp[i]:.2f}", ha="center", fontsize=8)
a.axhline(6.40, color="#999", ls="--", lw=1); a.text(2.45, 6.5, "target 6.40", ha="right", fontsize=8, color=T2)
a.set_xticks(range(3)); a.set_xticklabels(nm, fontsize=8); a.set_ylabel("group behavior error, 7 sets (lower = better)"); a.legend(frameon=False, fontsize=8, loc="upper left")
a.set_title("Target behavior\n(L1 shared worse: CI +.11..+.48)", color=TX, fontsize=10); a.set_ylim(0, 9.5)
a = ax[2]; X = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/r84/expl84.json"))}; F = {(r["w"], r["id"]): r for r in json.load(open("/home/claude/bc/r84/fits84b.json"))}
vals = [O["dBIC"]["L1"]["total"], sum(X[k]["L2"] - F[k]["N"]["bic"] for k in X), sum(X[k]["NT"] - F[k]["N"]["bic"] for k in X)]
nm = ["L1: local estimator\n+ Gaussian test\n(pre-registered)", "L2: plain running mean\n+ Gaussian test\n(exploratory)", "NT: M1S-h's own estimator\n+ Gaussian test\n(exploratory)"]
a.bar(range(3), vals, .55, color=[L1c, "#f4a37a", "#9fc4f0"]); a.axhline(0, color="#999", lw=1)
for i_, v in enumerate(vals): a.text(i_, v + 150, f"{v:+,.0f}", ha="center", fontsize=9)
a.set_xticks(range(3)); a.set_xticklabels(nm, fontsize=8); a.set_ylabel("ΔBIC vs M1S-h"); a.set_ylim(0, 7800)
a.set_title("Why (exploratory): the estimator form doesn't matter;\nswapping the heavy-tailed surprise test for a Gaussian one costs ~6k", color=TX, fontsize=10)
fig.suptitle("R84 — Swap 1 FAIL: the single-variable local spread rule fits people worse than M1S-h's noise layer", fontsize=12, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("/home/claude/bc/r84/chart84.png", dpi=130)
