import json, sys, numpy as np
X = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "results108_b1.json")); R = X["R"]; n = len(R); bar = 2*n
full = sum(-2*r["full"][0] + 5*np.log(r["n"]) for r in R)
def g(rows, key):
    out = []
    for grp in sorted({r["w"] for r in rows}):
        rs = [r for r in rows if r["w"] == grp]; nc = 24 if grp in ("controls", "2019") else 12
        out.append(np.nanmean(np.abs(np.nanmean([r["own"][key] for r in rs], 0) - np.nanmean([r["h"] for r in rs], 0))[:nc])*100)
    return float(np.mean(out))
rng = np.random.default_rng(108); res = {}
for dial in ("f", "lapse", "c"):
    v = X["shared"][dial]; sh = sum(-2*r["tbl"][dial][v][0] + 4*np.log(r["n"]) for r in R); d = sh - full
    share = float(np.mean([(-2*r["tbl"][dial][v][0] + 4*np.log(r["n"])) <= (-2*r["full"][0] + 5*np.log(r["n"])) for r in R])); bs = []
    for _ in range(1000):
        idx = rng.integers(0, n, n); B = [R[j] for j in idx]; bs.append(g(B, dial) - g(B, "full"))
    ci = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]; beh = g(R, dial) - g(R, "full")
    verdict = "SHARE IT (go to 90% check)" if d <= 0 and ci[0] <= 0 else "borderline (shrinkage candidate)" if d <= bar else "keep per-person"
    res[dial] = dict(shared_value=v, dBIC=float(d), per_person=float(d/n), share_fine=share, beh=beh, beh_ci=ci, verdict=verdict)
    print(f"{dial:6s} shared={v:5s} dBIC {d:+8.0f} ({d/n:+.1f}/person) | {share:.0%} of people fine with shared | behavior {beh:+.2f} [{ci[0]:+.2f},{ci[1]:+.2f}] -> {verdict}")
json.dump(res, open("summary108_b1.json", "w"), indent=1)
