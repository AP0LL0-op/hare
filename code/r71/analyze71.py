import json, numpy as np, warnings; warnings.filterwarnings("ignore")
SETS = ["controls", "2019", "pt1", "t2", "b1", "b2", "b3"]; tags = ["a", "b"]
FN = {(r["w"], r["id"]): r["N"] for r in json.load(open("/home/claude/bc/r62/fits62.json"))}
FN.update({("fou", r["id"]): r["N"] for r in json.load(open("/home/claude/bc/r69/fits69.json"))})
F, S, G = {}, {}, {}
for t in tags:
    for r in json.load(open(f"/home/claude/bc/r71/fits71_{t}.json")): F.setdefault((r["w"], r["id"]), {}).update({k: v for k, v in r.items() if k not in ("w", "id")})
    G.update(json.load(open(f"/home/claude/bc/r71/knobs71_{t}.json"))["g"])
    for r in json.load(open(f"/home/claude/bc/r71/sims71_{t}.json")): S.setdefault((r["w"], r["id"]), {}).update(r)
V = list(G); rows = list(S.values()); by = {w: [r for r in rows if r["w"] == w] for w in SETS + ["fou"]}
def g(rs, key, w): nc = 24 if w in ("controls", "2019") else 12; return float(np.nanmean(np.abs(np.nanmean([r[key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:nc])*100)
def grp(key, B=by): return float(np.mean([g(B[w], key, w) for w in SETS]))
rng = np.random.default_rng(71); bo = {v: [] for v in V}; bf = {v: [] for v in V}
for _ in range(1000):
    B = {w: [by[w][j] for j in rng.integers(0, len(by[w]), len(by[w]))] for w in SETS + ["fou"]}; b0 = grp("one_N", B); f0 = g(B["fou"], "one_N", "fou")
    for v in V: bo[v].append(grp("one_" + v, B) - b0); bf[v].append(g(B["fou"], "one_" + v, "fou") - f0)
out = dict(one_N=grp("one_N"), fou_N=g(by["fou"], "one_N", "fou"), by_set_N={w: round(g(by[w], "one_N", w), 2) for w in SETS + ["fou"]})
for v in V:
    db = {w: float(sum(F[(w, r["id"])][v]["bic"] - FN[(w, r["id"])]["bic"] for r in by[w])) for w in SETS + ["fou"]}; dB = sum(db[w] for w in SETS)
    sh = float(np.mean([F[(r["w"], r["id"])][v]["bic"] < FN[(r["w"], r["id"])]["bic"] for w in SETS for r in by[w]]))
    ci = [float(np.percentile(bo[v], 2.5)), float(np.percentile(bo[v], 97.5))]; cf = [float(np.percentile(bf[v], 2.5)), float(np.percentile(bf[v], 97.5))]
    med = {w: float(np.median([F[(w, r["id"])][v]["k"] for r in by[w]])) for w in SETS + ["fou"]}
    ma = {w: float(np.median([F[(w, r["id"])][v]["mean_a"] for r in by[w]])) for w in SETS + ["fou"]}
    pop = float(np.mean([g(by[w], "pop_" + v, w) for w in SETS]))
    out[v] = dict(one=grp("one_" + v), ci=ci, dBIC=dB, dBIC_by_set=db, share=sh, fou=g(by["fou"], "one_" + v, "fou"), fou_ci=cf, pop=pop,
                  by_set={w: round(g(by[w], "one_" + v, w), 2) for w in SETS + ["fou"]}, knob_med=med, mean_a_med=ma, shared=G[v],
                  P1=bool(dB <= 0 and ci[1] < 0), P2=bool(cf[1] < 0))
    out[v]["knob_cv"] = float(np.std(list(med.values()))/np.mean(list(med.values())))
pas = [v for v in V if out[v]["P1"]]; out["adopt"] = min(pas, key=lambda v: out[v]["one"]) if pas else None
aN = {w: float(np.median([FN[(w, r["id"])]["a"] for r in by[w]])) for w in SETS + ["fou"]}; out["a_med"] = aN; out["a_cv"] = float(np.std(list(aN.values()))/np.mean(list(aN.values())))
json.dump(out, open("/home/claude/bc/r71/summary71.json", "w"), indent=1)
print("M1N shared", round(out["one_N"], 2), "Foucault", round(out["fou_N"], 2), out["by_set_N"], "a medians", aN, "cv", round(out["a_cv"], 2))
for v in V:
    o = out[v]; print(f"{v}: shared {o['one']:.2f} CI {o['ci'][0]:+.2f}..{o['ci'][1]:+.2f} | pop {o['pop']:.2f} | dBIC {o['dBIC']:+.0f} share {o['share']:.2f} | Fou {o['fou']:.2f} CI {o['fou_ci'][0]:+.2f}..{o['fou_ci'][1]:+.2f} | P1 {o['P1']} P2 {o['P2']}")
    print("   by set", o["by_set"]); print("   dBIC", {w: round(x) for w, x in o["dBIC_by_set"].items()})
    print("   knob med", o["knob_med"], "cv", round(o["knob_cv"], 2), "| shared", o["shared"]); print("   mean rate med", {w: round(x, 2) for w, x in o["mean_a_med"].items()})
print("adopt:", out["adopt"])
