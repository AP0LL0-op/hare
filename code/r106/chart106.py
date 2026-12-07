import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary106.json")); TX, T2, GR = "#191919", "#666666", "#9c9c9c"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 2, figsize=(14, 4.6))
V = ["MD0", "MD1_05", "MD1_1", "MDL_50", "MDL_70"]; nm = ["count\n(no param)", "count\ng .5", "count\ng 1", "trace\nλ .5", "trace\nλ .7"]
for j, (s, ttl) in enumerate((("dev", "963 development people (change-point tasks)"), ("seow", "437 Seow people (Vaghi task)"))):
    v = [O[s]["vs_mish"][k] for k in V]; ax[j].bar(range(5), np.clip(v, -2000, 3000), .6, color=["#257de0" if x < 0 else "#e24d8b" for x in v], edgecolor="white", lw=2)
    yb = min(O[s]["rbos_vs_mish"], 3200); ax[j].axhline(yb, color="#00b894", lw=1.5, ls="--"); ax[j].text(.0, yb + (60 if yb < 3000 else -250), f"fair Bayesian: {O[s]['rbos_vs_mish']:+,.0f}" + (" (off scale)" if O[s]["rbos_vs_mish"] > 3000 else ""), ha="left", fontsize=8, color="#00b894")
    for i, x in enumerate(v): ax[j].text(i, min(x, 3000) + (60 if x >= 0 else -60), f"{x:+,.0f}", ha="center", va="bottom" if x >= 0 else "top", fontsize=8.5, color=TX)
    ax[j].axhline(0, color=GR, lw=1); ax[j].set_xticks(range(5)); ax[j].set_xticklabels(nm, fontsize=8.5); ax[j].set_ylim(-1000, 3300 if s == "dev" else 1800)
    ax[j].set_ylabel("Σ ΔBIC vs Mish (lower = better)"); ax[j].set_title(ttl, color=TX, fontsize=10, loc="left")
fig.suptitle("R106 — A small post-reset boost brings Mish level with the fair Bayesian model on the Vaghi task; no gain on change-point tasks (partial)", fontsize=11, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart106.png", dpi=130)
