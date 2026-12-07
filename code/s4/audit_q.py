# Swap 4 paper check (no fitting): how much do q (jump trust) and r (change belief) vary? Uses M1S-h per-person a (R84 fits).
import sys, json, numpy as np
sys.path.insert(0, "/home/claude/bc/r80"); sys.path.insert(0, "/home/claude/bc/r84")
import pass80 as PS, data84 as D
N = PS.N; P = D.load_all(); F = {(r["w"], r["id"]): r["N"] for r in json.load(open("/home/claude/bc/r84/fits84b.json"))}
rows = []; allr = []; allq = []; allD = []
for w in D.SETS:
    for p in P[w]:
        a = F[(w, p["id"])]["a"]; sh, hh, qt, r = N.learn(p, a)
        qt, r = np.asarray(qt, float), np.asarray(r, float); m = np.isfinite(qt) & np.isfinite(r)
        q2 = qt[m][len(qt[m])//4:]  # after warm-up
        rows.append(dict(w=w, qm=float(np.mean(q2)), qsd=float(np.std(q2)), mid=float(np.mean((r[m] > .1) & (r[m] < .9))), hi=float(np.mean(r[m] >= .9))))
        allr += list(r[m]); allq += list(qt[m]); allD += list((qt*r)[m])
qm = np.array([x["qm"] for x in rows]); qsd = np.array([x["qsd"] for x in rows]); allr = np.array(allr); allD = np.array(allD)
print("q per person: median %.2f, IQR %.2f-%.2f, range %.2f-%.2f" % (np.median(qm), *np.percentile(qm, [25, 75]), qm.min(), qm.max()))
print("q within person over time (SD after warm-up): median %.3f" % np.median(qsd))
print("by set median q:", {w: round(float(np.median([x['qm'] for x in rows if x['w'] == w])), 2) for w in D.SETS})
print("r: share of trials <.1 %.3f | .1-.9 %.3f | >=.9 %.3f" % (np.mean(allr < .1), np.mean((allr >= .1) & (allr < .9)), np.mean(allr >= .9)))
print("jump prob q*r: share >.1 %.3f, >.5 %.3f; mean %.3f" % (np.mean(allD > .1), np.mean(allD > .5), allD.mean()))
print("among r>=.9 trials, median q*r %.2f" % np.median(allD[allr >= .9]))
json.dump(rows, open("audit_q.json", "w"))
