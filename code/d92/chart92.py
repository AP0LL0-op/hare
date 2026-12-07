import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary92.json")); SETS = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3", "fou1"]; L = ["2021", "2019", "Loos1", "Loos2", "B1", "B2", "B3", "Fou1"]
TX, T2 = "#191919", "#666666"; cs = {"JU": "#f47230", "JE": "#00b894"}
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 2, figsize=(14, 4.5), gridspec_kw=dict(width_ratios=[1, 2]))
T = O["T"]; v = [T["JU"] - T["J0"], T["JE"] - T["J0"]]
ax[0].bar([0, 1], v, .55, color=[cs["JU"], cs["JE"]]); ax[0].axhline(0, color="#999", lw=1); ax[0].set_xticks([0, 1]); ax[0].set_xticklabels(["jump spread\n∝ .45·|d|\n(update law)", "jump spread\n∝ .25·|d|\n(error law)"])
for i, x in enumerate(v): ax[0].text(i, x + 400, f"{x:+,.0f}", ha="center", fontsize=9)
ax[0].set_ylabel("ΔBIC vs fixed jump spread (M1S-h)"); ax[0].set_title("Both scaled laws lose to a fixed jump spread", color=TX, fontsize=10)
x = np.arange(8)
for j, k in enumerate(("JU", "JE")): ax[1].bar(x + (j - .5)*.38, [O["byset"][k][w] for w in SETS], .36, color=cs[k], label=k)
ax[1].axhline(0, color="#999", lw=1); ax[1].set_xticks(x); ax[1].set_xticklabels(L); ax[1].legend(frameon=False, fontsize=8)
ax[1].set_title("By dataset: losses everywhere except tiny gains for the error law in B3/Fou1", color=TX, fontsize=10)
fig.suptitle("D92 — Full jumps don't carry the size-scaled noise: it lives in the partial-update (gain) step only", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart92.png", dpi=130)
