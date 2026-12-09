"""R114 analysis against PREREG.md.  python3 analyze114.py screen|confirm"""
import sys, os, json, numpy as np
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/r114"
PHASE = sys.argv[1] if len(sys.argv) > 1 else "screen"; tag = PHASE + ("_smoke" if os.environ.get("SMOKE") else "")
X = json.load(open(f"{HERE}/results114_{tag}.json")); R, R2, best = X["R"], X["R2"], X["best"]
dev = lambda w: not w.startswith("seow"); setname = lambda w: "seow" if w.startswith("seow") else w
variants = [v for v in R[0] if v not in ("w", "id", "GD", "N21")]; nd = sum(dev(r["w"]) for r in R); ns = len(R) - nd
out = dict(phase=PHASE, best=best, n=len(R), n_dev=nd, n_seow=ns)
out["dBIC_vs_GD"] = {v: dict(all=sum(r[v]["bic"] - r["GD"] for r in R), dev=sum(r[v]["bic"] - r["GD"] for r in R if dev(r["w"])),
                            seow=sum(r[v]["bic"] - r["GD"] for r in R if not dev(r["w"])), share_better=float(np.mean([r[v]["bic"] < r["GD"] for r in R]))) for v in variants}
out["dBIC_vs_N21"] = {v: dict(all=sum(r[v]["bic"] - r["N21"] for r in R), dev=sum(r[v]["bic"] - r["N21"] for r in R if dev(r["w"])),
                             seow=sum(r[v]["bic"] - r["N21"] for r in R if not dev(r["w"])), share_better=float(np.mean([r[v]["bic"] < r["N21"] for r in R]))) for v in variants}
out["GD_minus_N21_same_people"] = dict(dev=sum(r["GD"] - r["N21"] for r in R if dev(r["w"])), seow=sum(r["GD"] - r["N21"] for r in R if not dev(r["w"])))
out["by_set_best_minus_GD"] = {s: float(sum(r[best]["bic"] - r["GD"] for r in R if setname(r["w"]) == s)) for s in sorted({setname(r["w"]) for r in R})}
out["by_set_best_minus_N21"] = {s: float(sum(r[best]["bic"] - r["N21"] for r in R if setname(r["w"]) == s)) for s in sorted({setname(r["w"]) for r in R})}
out["best_h_distribution"] = {str(h): int(sum(r[best].get("h") == h for r in R)) for h in sorted({r[best].get("h") for r in R})}
def gerr(rs, key):
    e = []
    for s in sorted({setname(r["w"]) for r in rs}):
        q = [r for r in rs if setname(r["w"]) == s]; e.append(np.nanmean(np.abs(np.nanmean([r[key] for r in q], 0) - np.nanmean([r["h"] for r in q], 0))[:12])*100)
    return float(np.mean(e))
rng = np.random.default_rng(114); out["behavior"] = {}
for part, sel in (("dev", dev), ("seow", lambda w: not dev(w))):
    q = [r for r in R2 if sel(r["w"])]
    if not q: continue
    by = {}
    for r in q: by.setdefault(setname(r["w"]), []).append(r)
    bs = []
    for _ in range(2000):
        bq = [x for s in by for x in [by[s][i] for i in rng.integers(0, len(by[s]), len(by[s]))]]; bs.append(gerr(bq, "sim_BEST") - gerr(bq, "sim_GD"))
    out["behavior"][part] = dict(best=gerr(q, "sim_BEST"), GD=gerr(q, "sim_GD"), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])
bins = ((0, .5), (.5, 1), (1, 2), (2, 3), (3, 5), (5, 1e9)); out["mechanism"] = {}
for part, sel in (("dev", dev), ("seow", lambda w: not dev(w))):
    q = [r for r in R2 if sel(r["w"])]
    if not q: continue
    z = np.concatenate([r["z"] for r in q]); out["mechanism"][part] = {}
    for key in ("dll_vs_GD", "dll_vs_N21"):
        g = 2*np.concatenate([r[key] for r in q])
        out["mechanism"][part][key] = {f"{lo}-{hi if hi < 1e9 else '+'}": round(float(g[(z >= lo) & (z < hi)].sum()), 1) for lo, hi in bins}
dm = out["dBIC_vs_GD"][best]; bar = 2
C = dict(S1=dm["all"] <= -bar*len(R), S2=dm["dev"] <= bar*nd and dm["seow"] <= bar*ns, S3=all(b["ci"][0] <= 0 for b in out["behavior"].values()))
out["criteria"] = C; out["screen_pass" if PHASE == "screen" else "confirmed"] = bool(all(C.values()))
json.dump(out, open(f"{HERE}/summary114_{tag}.json", "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
