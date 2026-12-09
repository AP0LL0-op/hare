"""R111 loaders for the two fresh, sealed datasets. Every raw file is checked against LEDGER_fresh.json (hashes taken at download) before parsing.
McGuire et al. 2014 (OpenNeuro ds003772): helicopter change-point task, 0-300 screen (linear), 4 runs x 120 trials, noise SD 10 or 25.
Vaghi et al. 2017 (Cambridge repository): Vortex predictive-inference task, 360 positions (circular), 4 blocks x 75 trials, SD 12, hazard .125;
  25 healthy controls (HC) + 24 OCD patients (OC)."""
import sys, os, io, csv, json, hashlib, zipfile, numpy as np
B = "/home/apollo/biological computing/r111run/bc"; HERE = f"{B}/r111"
sys.path.insert(0, f"{B}/r84"); import data84 as D
W = D.W; L = json.load(open(f"{HERE}/LEDGER_fresh.json"))
def sha(b): return hashlib.sha256(b).hexdigest()
def wrap(z): return (np.asarray(z, float) + 180.) % 360. - 180.
def load_mcguire():
    z = zipfile.ZipFile(f"{HERE}/data/mcguire2014_events.zip"); led = L["mcguire2014"]["files"]
    names = sorted(n for n in z.namelist() if n.endswith("_events.tsv"))
    if len(names) != sum(k.endswith("_events.tsv") for k in led): sys.exit("McGuire: file count differs from ledger - abort")
    by = {}
    for nm in names:
        b = z.read(nm)
        if sha(b) != led[nm]: sys.exit(f"McGuire: HASH MISMATCH {nm} - abort")
        by.setdefault(nm.split("/")[0], []).append((nm, b))
    P = []
    for sid in sorted(by):
        seq = []
        for nm, b in sorted(by[sid]):
            R = list(csv.DictReader(io.StringIO(b.decode()), delimiter="\t"))
            o = np.array([float(r["current outcome"]) for r in R]); pr = np.array([float(r["current prediction"]) for r in R]); sd = float(R[0]["outcome noise"])
            if len(o) >= 10: seq.append(dict(ctx="CP", d=o[:-1] - pr[:-1], y=pr[1:] - pr[:-1], sig=sd, H=float("nan")))
        x = dict(id=sid, seq=seq, U=1/300., z0=1.5, rng=300.); p = W.add_dists(x, W.F6.flatten_b(x, False), False); p["w"] = "mcguire"; P.append(p)
    return P
def load_vaghi():
    f = f"{HERE}/data/vaghi2017/Vortex_ocd_fulldata.mat"
    if sha(open(f, "rb").read()) != L["vaghi2017"]["sha256"]: sys.exit("Vaghi: HASH MISMATCH - abort")
    import scipy.io as sio
    m = sio.loadmat(f, squeeze_me=True, struct_as_record=False); d, s, pt = m["data"], m["stim"], m["participant"]
    deg = 360./float(np.unique(s.nPositions)[0]); P = []
    for k, sub in enumerate(np.unique(d.sub)):
        seq = []
        for blk in (1, 2, 3, 4):
            i = np.where((d.sub == sub) & (d.block == blk))[0]; i = i[np.argsort(d.trial[i])]
            o = s.samples[i].astype(float)*deg; b = d.bucketPosition[i].astype(float)*deg
            if len(i) >= 10: seq.append(dict(ctx="CP", d=wrap(o[:-1] - b[:-1]), y=wrap(b[1:] - b[:-1]), sig=float(s.std[i][0]), H=.125))
        grp = int(np.unique(d.group[d.sub == sub])[0])
        x = dict(id=f"vaghi_{int(sub)}", seq=seq, U=1/360., z0=1., rng=360.); p = W.add_dists(x, W.F6.flatten_b(x, True), True)
        p["w"] = "vaghi"; p["group"] = grp; P.append(p)
    return P
if __name__ == "__main__":   # pipeline check: structure only (counts), no behavior summaries and no model fits
    for nm, fn in (("McGuire 2014", load_mcguire), ("Vaghi 2017", load_vaghi)):
        P = fn(); n = [len(p["d"]) for p in P]
        ok = all(np.all(np.isfinite(p["d"])) and np.all(np.isfinite(p["y"])) for p in P)
        print(f"{nm}: {len(P)} people, usable trials per person {min(n)}-{max(n)}, all finite: {ok}" + (f", groups {sorted(set(p['group'] for p in P))}" if "group" in P[0] else ""))
