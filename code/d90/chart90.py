import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
A2 = json.load(open("a2.json"))["by_set"]; R = [r for r in json.load(open("t1.json")) if "fit" in r]; T4 = json.load(open("t4.json"))
SETS = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3", "fou1"]; LAB = ["2021", "2019", "Loos1", "Loos2", "B1", "B2", "B3", "Fou1"]; CG = [0., .15, .3, .45, .6, .8, 1.0]
TX, T2 = "#191919", "#666666"; cols = plt.cm.tab10(np.arange(8))
plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#bbbbbb", "xtick.color": T2, "ytick.color": T2, "axes.labelcolor": TX})
fig, ax = plt.subplots(1, 3, figsize=(17, 4.8))
a = ax[0]
for w, l, c in zip(SETS, LAB, cols):
    acc = np.array(A2[w]["acc_by_c"], float); a.plot(CG, 100*(acc/acc[0] - 1), "-o", ms=3, color=c, label=l)
a.axvline(.45, color="#999", ls="--", lw=1); a.text(.46, 1, "c = .45", fontsize=8, color=T2); a.set_xlabel("update jitter c"); a.set_ylabel("% worse accuracy than c = 0 (playing alone)")
a.legend(frameon=False, fontsize=7.5, ncol=2); a.set_title("Routes 2–3: jitter never helps; .45 costs 3–7% accuracy", color=TX, fontsize=10)
a = ax[1]; cg = [.15, .25, .35, .45, .6, .8, 1.0]
for w, l, c in zip(SETS, LAB, cols):
    rs = [r for r in R if r["w"] == w]; m = [np.mean([r["fit"]["a"] for r in rs if r["fit"]["c"] == x]) if sum(r["fit"]["c"] == x for r in rs) >= 5 else np.nan for x in cg]
    a.plot(cg, m, "-o", ms=3, color=c, alpha=.9)
    a.plot(CG, [float(A2[w]["a_opt_by_c"][str(x)]) for x in CG], ":", color=c, alpha=.6)
a.set_xlabel("person's fitted c"); a.set_ylabel("learning rate a"); a.plot([], [], "k-o", ms=3, label="people (mean fitted a)"); a.plot([], [], "k:", label="accuracy-optimal a (simulated)")
a.legend(frameon=False, fontsize=8); a.set_title("Exploratory: people with more jitter use a lower rate,\nabout as much as optimal compensation predicts", color=TX, fontsize=10)
a = ax[2]; lab = ["hold", "<−.5", "−.5–0", "0–.25", ".25–.5", ".5–.75", ".75–1", "1–1.25", "1.25–1.5", ">1.5"]; P = T4["profile"]; x = np.arange(10)
for j, (k, c, l) in enumerate([("people", "#4d4d4d", "people"), ("G", "#257de0", "Gaussian gain (M1S-h)"), ("Gam", "#f47230", "count-based (gamma) gain")]):
    a.bar(x + (j - 1)*.27, np.mean([P[w][k] for w in SETS], 0), .25, color=c, label=l)
a.set_xticks(x); a.set_xticklabels(lab, rotation=45, fontsize=8); a.set_ylabel("% of mid-surprise trials"); a.legend(frameon=False, fontsize=8)
a.set_title(f"Route 4: Gaussian gain closer in 8/8 sets (CI +.26..+.41);\npeople's moves are tighter than either model", color=TX, fontsize=10)
fig.suptitle("D90 — Can c be derived? Not from task optimality, the 2× rate, or an event count; but the learning rate looks tuned to it", fontsize=11.5, color=TX, x=.01, ha="left")
plt.tight_layout(); plt.savefig("chart90.png", dpi=130)
