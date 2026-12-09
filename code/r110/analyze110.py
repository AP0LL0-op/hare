"""R110 analysis against the pre-registered criteria (PREREG.md). Usage: python3 analyze110.py screen|confirm"""
import sys, os, json, numpy as np
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/r110"
PHASE = sys.argv[1] if len(sys.argv) > 1 else "screen"; tag = PHASE + ("_smoke" if os.environ.get("SMOKE") else "")
X = json.load(open(f"{HERE}/results110_{tag}.json")); R, R2, best = X["R"], X["R2"], X["best"]
# stored fits: Mish (integrity check) and the fair Bayesian RBO-S (reference)
mish0 = {(r["w"], r["id"]): r["AS2"]["bic"] for r in json.load(open(f"{B}/ref/results99.json"))}
rbos = {(r["w"], r["id"]): r["rbo"]["bic"] for r in json.load(open(f"{B}/ref/results104b.json"))}
for h in "AB":
    for r in json.load(open(f"{B}/ref/seal105_{h}.json"))["R"]: mish0[("seow"+h, r["id"])] = r["MiShL"]["bic"]; rbos[("seow"+h, r["id"])] = r["RBOS"]["bic"]
out = dict(phase=PHASE, best=best, n=len(R))
dev = lambda w: not w.startswith("seow")
out["integrity_max_abs_diff_mish_vs_stored"] = float(max(abs(r["MISH"]["bic"] - mish0[(r["w"], r["id"])]) for r in R))
variants = [v for v in R[0] if v not in ("w", "id", "MISH")]
out["dBIC_vs_mish"] = {v: dict(all=sum(r[v]["bic"] - r["MISH"]["bic"] for r in R), dev=sum(r[v]["bic"] - r["MISH"]["bic"] for r in R if dev(r["w"])),
                              seow=sum(r[v]["bic"] - r["MISH"]["bic"] for r in R if not dev(r["w"]))) for v in variants}
out["dBIC_vs_rbos"] = {v: dict(dev=sum(r[v]["bic"] - rbos[(r["w"], r["id"])] for r in R if dev(r["w"])), seow=sum(r[v]["bic"] - rbos[(r["w"], r["id"])] for r in R if not dev(r["w"]))) for v in variants}
nd = sum(dev(r["w"]) for r in R); ns = len(R) - nd; out["n_dev"], out["n_seow"] = nd, ns
out["share_better_than_mish"] = {v: float(np.mean([r[v]["bic"] < r["MISH"]["bic"] for r in R])) for v in variants}
# behavior: set-averaged group profile error (first 12 cells, x100); Seow halves pooled as one set
def setname(w): return "seow" if w.startswith("seow") else w
def gerr(rs, key):
    sets = sorted({setname(r["w"]) for r in rs}); e = []
    for s in sets:
        q = [r for r in rs if setname(r["w"]) == s]
        e.append(np.nanmean(np.abs(np.nanmean([r[key] for r in q], 0) - np.nanmean([r["h"] for r in q], 0))[:12])*100)
    return float(np.mean(e))
rng = np.random.default_rng(110); out["behavior"] = {}
for part, sel in (("dev", dev), ("seow", lambda w: not dev(w))):
    q = [r for r in R2 if sel(r["w"])]
    if not q: continue
    by = {}
    for r in q: by.setdefault(setname(r["w"]), []).append(r)
    bs = []
    for _ in range(2000):
        bq = [x for s in by for x in [by[s][i] for i in rng.integers(0, len(by[s]), len(by[s]))]]
        bs.append(gerr(bq, "sim_BEST") - gerr(bq, "sim_MISH"))
    out["behavior"][part] = dict(best=gerr(q, "sim_BEST"), mish=gerr(q, "sim_MISH"), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])
# mechanism check (reported): where the best variant gains over Mish, by surprise size |d|/scale (2 x log-lik, + = variant better)
bins = ((0, .5), (.5, 1), (1, 2), (2, 3), (3, 5), (5, 1e9)); out["mechanism"] = {}
for part, sel in (("dev", dev), ("seow", lambda w: not dev(w))):
    q = [r for r in R2 if sel(r["w"])]
    if not q: continue
    g = 2*np.concatenate([r["dll"] for r in q]); z = np.concatenate([r["z"] for r in q])
    out["mechanism"][part] = {f"{lo}-{hi if hi < 1e9 else '+'}": round(float(g[(z >= lo) & (z < hi)].sum()), 1) for lo, hi in bins}
# criteria
v = best; dm, dr, bar = out["dBIC_vs_mish"][v], out["dBIC_vs_rbos"][v], 2
C = dict(S1=dm["all"] <= -bar*len(R), S2=dm["dev"] <= bar*nd and dm["seow"] <= bar*ns, S3=dr["dev"] < 0 and dr["seow"] < 0,
         S4=all(b["ci"][0] <= 0 for b in out["behavior"].values()))
out["criteria"] = C; out["integrity_ok"] = out["integrity_max_abs_diff_mish_vs_stored"] < 1e-6
key = "screen_pass" if PHASE == "screen" else "confirmed"
out[key] = bool(all(C.values()) and out["integrity_ok"])
json.dump(out, open(f"{HERE}/summary110_{tag}.json", "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
