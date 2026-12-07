import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary71.json")); INK = "#1f1f1f"; V = ["A1", "A2", "A3", "A4"]
sets = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3", "fou"]; lab = ["2021", "2019", "Ls1", "Lrt", "B1", "B2", "B3", "Foucault"]
col = {"N": "#f47230", "A1": "#9ec5f0", "A2": "#257de0", "A3": "#2a9d6e", "A4": "#a8d8c0"}
nm = {"N": "M1N (fixed a)", "A1": "A1 κ·uncertainty", "A2": "A2 κ·hazard average", "A3": "A3 noise sets rate+spread", "A4": "A4 noise sets rate"}
fig, ax = plt.subplots(1, 2, figsize=(15.5, 4.8), gridspec_kw=dict(width_ratios=[2.2, 1]))
for a in ax:
    for s in ("top", "right"): a.spines[s].set_visible(False)
    a.grid(axis="y", color="#e6e6e6", lw=.8); a.set_axisbelow(True)
x = np.arange(8); w = .16
for i, m in enumerate(["N"] + V):
    v = [O["by_set_N"][s] if m == "N" else O[m]["by_set"][s] for s in sets]; ax[0].bar(x + (i - 2)*w, v, w - .02, color=col[m], label=nm[m])
ax[0].set_xticks(x, lab); ax[0].set_ylabel("group behavior error, shared knobs (lower = better)"); ax[0].legend(frameon=False, fontsize=8, ncol=3, loc="upper left"); ax[0].set_ylim(0, 14)
ax[0].set_title(f"Shared behavior (7-set mean): M1N {O['one_N']:.2f} · A1 {O['A1']['one']:.2f} · A2 {O['A2']['one']:.2f} · A3 {O['A3']['one']:.2f} · A4 {O['A4']['one']:.2f}", fontsize=10.5, loc="left")
v = [O[m]["dBIC"]/1000 for m in V]; ax[1].bar(range(4), v, .6, color=[col[m] for m in V]); ax[1].axhline(0, color=INK, lw=.8)
for i, x_ in enumerate(v): ax[1].text(i, x_ + .8, f"+{x_:.1f}k", ha="center", fontsize=9)
ax[1].set_xticks(range(4), V); ax[1].set_ylabel("ΔBIC vs M1N, thousands (7 sets; above 0 = worse)"); ax[1].set_title("Fit: all worse; uncertainty-driven rates much worse", fontsize=10.5, loc="left")
fig.suptitle("R71: principled base learning rate — none adopted; the hazard-scaled rate (A2) transfers better to Foucault but loses in-sample", fontsize=12, x=.01, ha="left")
fig.tight_layout(); fig.savefig("chart71.png", dpi=140)
