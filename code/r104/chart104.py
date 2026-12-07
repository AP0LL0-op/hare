import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
B = json.load(open("seal104_B.json"))["summary"]; TX, T2, GR = "#191919", "#666666", "#9c9c9c"
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 3, figsize=(16, 4.6), gridspec_kw=dict(width_ratios=[1.1, 1.3, .8]))
ks = ["M1Sh", "M1N", "RBOS"]; nm = ["M1S-h", "M1N", "fair Bayesian\n(RBO-S)"]; v = [-B["dBIC_MiShL_vs"][k] for k in ks]
ax[0].bar(range(3), v, .6, color=["#257de0", "#f47230", "#00b894"], edgecolor="white", lw=2)
for i, x in enumerate(v): ax[0].text(i, x + 60, f"+{x:,.0f}", ha="center", fontsize=9, color=TX)
ax[0].text(2.4, max(v)*.97, f"textbook Bayesian (RBO):\n+{-B['dBIC_MiShL_vs']['RBO']:,.0f} (off scale)", ha="right", va="top", fontsize=8, color=T2)
ax[0].set_xticks(range(3)); ax[0].set_xticklabels(nm, fontsize=8.5); ax[0].set_ylabel("how much worse than Mish (Σ ΔBIC)"); ax[0].set_title("P1/P2: Mish beats every model", color=TX, fontsize=10, loc="left")
pp = sorted(B["per_person_dBIC_vs_M1Sh"].values()); ax[1].bar(range(15), pp, .7, color=["#008a17" if x < 0 else "#e24d8b" for x in pp], edgecolor="white", lw=1.5)
ax[1].axhline(0, color=GR, lw=1); ax[1].set_xticks([]); ax[1].set_xlabel("15 sealed people (sorted)"); ax[1].set_ylabel("Mish − M1S-h (ΔBIC, < 0 = Mish better)")
ax[1].set_title(f"P1: better for {B['n_better_than_M1Sh']} of 15; losses are small", color=TX, fontsize=10, loc="left")
d = B["beh"]["MiShL"] - B["beh"]["M1Sh"]; lo, hi = B["beh_ci"]; ax[2].errorbar(0, d, yerr=[[d - lo], [hi - d]], fmt="o", color="#f2a600", ms=10, capsize=4, lw=1.8)
ax[2].axhline(0, color=GR, lw=1); ax[2].set_xlim(-1, 1); ax[2].set_xticks([0]); ax[2].set_xticklabels(["Mish − M1S-h"]); ax[2].text(.08, d, f"{d:+.2f}\n[{lo:+.2f}, {hi:+.2f}]", va="center", fontsize=9)
ax[2].set_ylabel("own-knob group error (pp)"); ax[2].set_title("P3: behavior not reliably worse", color=TX, fontsize=10, loc="left")
fig.suptitle("R104 — Sealed test (Foucault exp 2, 15 untouched people, different task): Mish CONFIRMED", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart104.png", dpi=130)
