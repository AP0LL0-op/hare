import json, numpy as np
Z = np.load("shrink108_tables.npz"); SC = json.load(open("screen108.json"))["screen"]; K = len(SC); MODELS = ("Mish", "M1Sh", "RBOS")
res = {}; per = {}
for m in MODELS:
    T = [Z[f"{m}_{k}"].astype(np.float64) for k in range(K)]; shp = T[0].shape[1:]
    np_idx = {(k, f): np.unravel_index(np.argmax(T[k][f]), shp) for k in range(K) for f in (0, 1)}
    test_np = np.zeros(K); test_sh = np.zeros(K)
    for k in range(K):
        for f in (0, 1):
            test_np[k] += T[k][1 - f][np_idx[(k, f)]]
            lp = np.zeros(shp)
            for dmn, size in enumerate(shp):
                cnt = np.ones(size)
                for j in range(K):
                    if j != k: cnt[np_idx[(j, f)][dmn]] += 1
                sh_ = [1]*len(shp); sh_[dmn] = size; lp = lp + np.log(cnt/cnt.sum()).reshape(sh_)
            idx = np.unravel_index(np.argmax(T[k][f] + lp), shp); test_sh[k] += T[k][1 - f][idx]
    per[m] = dict(np=test_np, sh=test_sh)
rng = np.random.default_rng(1081)
def ci(x):
    b = [x[rng.integers(0, K, K)].sum() for _ in range(2000)]; return [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]
for m in MODELS:
    d = per[m]["sh"] - per[m]["np"]; res[f"shrink_gain_{m}"] = dict(total=float(d.sum()), ci=ci(d), share=float(np.mean(d > 0)))
for mode in ("np", "sh"):
    for o in ("RBOS", "M1Sh"):
        d = per["Mish"][mode] - per[o][mode]; res[f"Mish_vs_{o}_{mode}"] = dict(total=float(d.sum()), ci=ci(d), share=float(np.mean(d > 0)))
json.dump(res, open("summary108_shrink.json", "w"), indent=1)
for k, v in res.items(): print(f"{k:24s} held-out log-lik {v['total']:+9.1f}  CI [{v['ci'][0]:+.1f}, {v['ci'][1]:+.1f}]  people {v['share']:.0%}")
