import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary100.json")); TX, T2, GR = "#191919", "#666666", "#9c9c9c"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 2, figsize=(14.5, 4.8), gridspec_kw=dict(width_ratios=[1.4, 1]))
P = ["P1 c~lapse", "P2a c~q", "P2b lapse~q", "P3 a~c", "P4a th~c", "P4b th~lapse"]
lab = ["noise ~ lapse\npred +", "noise ~ q\npred −", "lapse ~ q\npred −", "rate ~ noise\npred +", "threshold ~ noise\npred 0", "threshold ~ lapse\npred 0"]
VC = {"supported": "#008a17", "opposite": "#e24d8b", "no evidence": GR, "not supported": "#e24d8b"}
for i, p in enumerate(P):
    x = O[p]; e, (lo, hi) = x["effect"], x["ci"]; ax[0].errorbar(i, e, yerr=[[e - lo], [hi - e]], fmt="o", color=VC[x["verdict"]], ms=9, capsize=3, lw=1.6)
    ax[0].text(i + .1, e, f"{e:+.2f}\n{x['verdict']}", va="center", fontsize=7.8, color=TX)
ax[0].axhline(0, color=GR, lw=1); ax[0].set_xticks(range(6)); ax[0].set_xticklabels(lab, fontsize=8); ax[0].set_xlim(-.4, 6)
ax[0].set_ylabel("Spearman ρ, observed − fitting-only null"); ax[0].set_title("1 of 6 predictions supported; noise level is a hub trait", color=TX, fontsize=10, loc="left")
R = O["P5_retest"]; ks = ["a", "th", "c", "q", "floor", "pi0"]; nm = ["rate a", "threshold θ", "noise c", "q", "perception f", "lapse"]
v = [R[k]["rho"] for k in ks]; ci = [R[k]["ci"] for k in ks]
ax[1].bar(range(6), v, .6, color=["#257de0"]*2 + ["#f47230"] + ["#257de0"]*3, edgecolor="white", lw=2, yerr=[[a - c[0] for a, c in zip(v, ci)], [c[1] - a for a, c in zip(v, ci)]], capsize=3, ecolor=T2)
for i, x in enumerate(v): ax[1].text(i, .03, f"{x:.2f}", ha="center", fontsize=8.5, color="white")
ax[1].set_xticks(range(6)); ax[1].set_xticklabels(nm, fontsize=8.5); ax[1].set_ylim(0, .8); ax[1].set_ylabel("test–retest ρ (Loosen, 219 people)")
ax[1].set_title("P5: noise is stable (.47) but less than rate (.58)", color=TX, fontsize=10, loc="left")
fig.suptitle("R100 — Trait correlations vs the neurochemistry map: noisier people learn slower, hold more, lapse more", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart100.png", dpi=130)
