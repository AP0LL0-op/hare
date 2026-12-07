import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S = json.load(open("summary62.json")); sc, db, dec = S["scores"], S["dBIC_by_set"], S["decisions"]
BLUE, ORANGE, INK = "#257de0", "#f47230", "#1f1f1f"; sets = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3"]; lab = ["2021", "2019", "Ls1", "Lrt", "B1", "B2", "B3"]
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
for a in ax:
    for s in ("top", "right"): a.spines[s].set_visible(False)
    a.grid(axis="y", color="#e6e6e6", lw=.8); a.set_axisbelow(True)
x = np.arange(3); w = .36
for i, (m, c, nm) in enumerate((("M1", BLUE, "M1 (learned noise, range start)"), ("N", ORANGE, "N (Bayesian noise, no range start)"))):
    v = [sc[f"one_{m}"]["group"], sc[f"pop_{m}"]["group"], sc[f"loop_{m}"]["group"]]; xs = x + (i - .5)*w
    ax[0].bar(xs, v, w - .04, color=c, label=nm)
    for xi, vi in zip(xs, v): ax[0].text(xi, vi + .1, f"{vi:.2f}", ha="center", fontsize=8, color=INK)
ax[0].axhline(6.40, color=INK, ls="--", lw=1); ax[0].text(-.6, 6.5, "shared bar 6.40", fontsize=8, color=INK)
ax[0].set_xticks(x, ["one-step\nshared knobs", "one-step\npopulation knobs", "playing alone\nshared knobs"]); ax[0].set_ylim(0, 8.5)
ax[0].set_ylabel("group behavior error (lower = better)"); ax[0].set_title("Behavior (P1 uses population knobs)", fontsize=11, loc="left"); ax[0].legend(frameon=False, fontsize=8, loc="lower center")
xs = np.arange(7); v = [db[s] for s in sets]
ax[1].bar(xs, v, .6, color=[ORANGE if b < 0 else "#8a8a8a" for b in v]); ax[1].axhline(0, color=INK, lw=.8)
for xi, vi in zip(xs, v): ax[1].text(xi, vi + (60 if vi >= 0 else -160), f"{vi:+.0f}", ha="center", fontsize=8, color=INK)
ax[1].set_xticks(xs, lab); ax[1].set_ylabel("ΔBIC, N − M1 (below 0 = N fits better)")
ax[1].set_title(f"Fit: total {dec['P1']['dBIC']:+.0f}, N better for {100*dec['P1']['share_better']:.0f}% of people", fontsize=11, loc="left")
E = dec["P4"]["early"]
ax[2].axhline(1, color=INK, lw=1, ls="--"); ax[2].text(6.4, 1.05, "task noise", fontsize=8, ha="right", color=INK)
ax[2].scatter(xs - .1, [E[s]["M1"] for s in sets], s=40, color=BLUE, label="M1", zorder=3); ax[2].scatter(xs + .1, [E[s]["N"] for s in sets], s=40, color=ORANGE, label="N", zorder=3)
ax[2].set_xticks(xs, lab); ax[2].set_ylabel("noise estimate / task σ, first 20 trials"); ax[2].set_title("Mechanism: early noise estimate (P4 7/7)", fontsize=11, loc="left"); ax[2].legend(frameon=False, fontsize=8)
fig.suptitle("R62: Bayesian noise layer without a range-based start — P1 PASS (adopted as new baseline M1N); shared bar still missed", fontsize=12, x=.01, ha="left")
fig.tight_layout(); fig.savefig("chart62.png", dpi=140)
