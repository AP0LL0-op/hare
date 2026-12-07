import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = json.load(open("summary93.json")); TX, T2, GR = "#191919", "#666666", "#9c9c9c"
C = {"U": "#257de0", "E": "#f47230", "B": "#00b894", "L": "#f2a600"}
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 3, figsize=(16, 4.8), gridspec_kw=dict(width_ratios=[1.25, 1.2, .9]))
# 1 BIC
vs = ["E", "B45", "B55", "B65", "L09", "L11", "L13"]; y = [O["dBIC"][v]["vsU"] for v in vs]; e = O["dBIC"]["E"]["vsU"]
ax[0].axhspan(e - 1926, e + 1926, color="#f47230", alpha=.10, lw=0); ax[0].text(6.45, e - 1926 + 150, "tie zone (±1,926 of E)", ha="right", va="bottom", fontsize=8, color=T2)
ax[0].bar(range(7), y, .62, color=[C[v[0]] for v in vs], edgecolor="white", lw=2); ax[0].axhline(0, color=GR, lw=1)
for i, v in enumerate(y): ax[0].text(i, v + (250 if v > 0 else -250), f"{v:+,.0f}", ha="center", va="bottom" if v > 0 else "top", fontsize=8.5, color=TX)
ax[0].set_xticks(range(7)); ax[0].set_xticklabels(["additive\n.25", "√ .45", "√ .55", "√ .65", "logist.\n.9", "logist.\n1.1", "logist.\n1.3"], fontsize=8.5)
ax[0].set_ylim(-5300, 2100); ax[0].set_ylabel("Σ ΔBIC vs M1S-h (lower = better)"); ax[0].set_title("Fit: best saturating (√, κ=.55) ties additive (+24)", color=TX, fontsize=10, loc="left")
# 2 sigma(a)
a = np.linspace(.01, .99, 200); cur = {"U": .45*a, "E": .25 + 0*a, "B": .55*np.sqrt(a*(1 - a)), "L": 1.1*a*(1 - a)}
nm = {"U": "proportional .45·a (M1S-h)", "E": "additive .25", "B": "saturating .55·√(a(1−a))", "L": "logistic 1.1·a(1−a)"}
for k in "UEBL": ax[1].plot(a, cur[k], color=C[k], lw=2)
ax[1].text(.72, .36, nm["U"], fontsize=8.2, color=TX); ax[1].text(.03, .262, nm["E"], fontsize=8.2, color=TX)
ax[1].annotate(nm["B"], (.22, .228), xytext=(.02, .43), fontsize=8.2, color=TX, arrowprops=dict(arrowstyle="-", color=GR, lw=.8))
ax[1].annotate(nm["L"], (.16, .148), xytext=(.02, .385), fontsize=8.2, color=TX, arrowprops=dict(arrowstyle="-", color=GR, lw=.8))
F = O["freec"]; ab = np.array([float(k) for k in F if F[k]["n"] >= 10]); sm = np.array([F[str(k) if str(k) in F else k]["sig_med"] for k in [kk for kk in F if F[kk]["n"] >= 10]]); nn = np.array([F[kk]["n"] for kk in F if F[kk]["n"] >= 10])
ax[1].scatter(ab, sm, s=12 + nn*.5, color="#555555", edgecolor="white", lw=1.5, zorder=5); ax[1].text(.42, .008, "● people: median σ from free-c fits (size = n)\n- - lowest c tested (.15·a)", fontsize=7.8, color=T2)
ax[1].plot(a, .15*a, color=GR, lw=1, ls="--"); ax[1].set_xlabel("learning rate a"); ax[1].set_ylabel("rate noise σ(a)"); ax[1].set_ylim(0, .48)
ax[1].set_title("The laws: saturating → 0 at a = 1 (full jump needs no exception)", color=TX, fontsize=10, loc="left")
# 3 behavior
ms = ["E", "B55", "L11"]; x = np.arange(3)
for j, (key, lab, mk) in enumerate((("shared", "matched shared knobs (pre-registered)", "o"), ("pop", "own medians", "D"))):
    d = [O["beh"][m][key] - O["beh"]["U"][key] for m in ms]; c = O["ci_" + key]
    for i, m in enumerate(ms):
        ax[2].errorbar(i + (j - .5)*.3, d[i], yerr=[[d[i] - c[m][0]], [c[m][1] - d[i]]], fmt=mk, color=C[m[0]], mfc=C[m[0]] if j == 0 else "white", mew=2, ms=8, capsize=3, lw=1.5)
ax[2].axhline(0, color=GR, lw=1); ax[2].set_xticks(x); ax[2].set_xticklabels(["additive .25", "saturating √", "logistic"], fontsize=8.5)
ax[2].text(.25, 1.42, "● matched shared knobs (pre-reg)\n◇ own medians (median artifact)", fontsize=7.8, color=T2, va="top")
ax[2].set_ylabel("group error vs M1S-h (pp, lower = better)"); ax[2].set_title("Behavior: matched knobs = M1S-h; own medians worse", color=TX, fontsize=10, loc="left")
fig.suptitle("D93 — Saturating ('full chemical signal') rate noise ties the best fit and makes jumps a special case of the same law", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart93.png", dpi=130)
