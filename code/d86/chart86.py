import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
D = json.load(open("d86.json")); Wh = json.load(open("where86.json")); TX, T2 = "#191919", "#666666"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 2, figsize=(14, 4.6))
S = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3", "fou1"]; L = ["2021", "2019", "Loos1", "Loos2", "B1", "B2", "B3", "Fou1"]; x = np.arange(8); E = D["e"]["by_set"]
for j, (k, c, l) in enumerate([("people", "#4d4d4d", "people"), ("M1Sh", "#257de0", "M1S-h (t test)"), ("NT", "#f47230", "Gaussian test")]):
    ax[0].bar(x + (j - 1)*.27, [E[w][k] for w in S], .25, color=c, label=l)
ax[0].axhline(0, color="#999", lw=1); ax[0].set_xticks(x); ax[0].set_xticklabels(L); ax[0].legend(frameon=False, fontsize=8)
ax[0].set_ylabel("full-jump rate, first 30 trials − later\n(big errors, z ≥ 2)")
ax[0].set_title(f"Pre-registered: early vs late full jumps — inconclusive\n(mean G {D['e']['mean_G']:+.3f}, CI {D['e']['ci_G'][0]:+.3f}..{D['e']['ci_G'][1]:+.3f})", color=TX, fontsize=10)
C = Wh["cells"]; tot = Wh["total"]; win = ["first30", "31-100", "101+"]; zs = ["z<2", "2-4", "z>=4"]; share = [.110, .258, .632]
for j, (z, c) in enumerate(zip(zs, ["#9fc4f0", "#257de0", "#0b3d91"])):
    ax[1].bar(np.arange(3) + (j - 1)*.27, [100*C[w + "|" + z]/tot for w in win], .25, color=c, label=f"errors {z}")
ax[1].plot(np.arange(3), [100*s for s in share], "k_", ms=40, mew=2, label="share of trials")
ax[1].set_xticks(range(3)); ax[1].set_xticklabels(["first 30 trials", "trials 31–100", "trial 101+"]); ax[1].legend(frameon=False, fontsize=8)
ax[1].set_ylabel("% of the t test's fit gain"); ax[1].axhline(0, color="#999", lw=1)
ax[1].set_title("Exploratory: the gain is front-loaded (30% of it in 11% of trials)\nbut sits on small errors, not big-error jumps", color=TX, fontsize=10)
fig.suptitle("D86 — The evidence-weighted surprise test matters most early in a session, but not through fewer early jumps", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart86.png", dpi=130)
