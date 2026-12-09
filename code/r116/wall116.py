"""R116 loader: Wall & Cooper, 'Changing contexts in predictive inference' (OSF fsxh5). Helicopter task, positions scaled by the authors to 0-300
(linear screen), 8 blocks x 50 trials: 4 'meanShift' blocks (change-points, hazard about .12) and 4 'outlier' blocks (random walk + oddballs),
outcome SD = 20 (scaled). Per block: d = parcel_x - cart_x (outcome minus bucket), y = next bucket - current bucket.
Context: meanShift -> 'CP', outlier -> 'OB'. Constants follow the development convention for 0-300 linear screens (U = 1/300, z0 = 1.5).
Half B is verified against LEDGER_wall.json before parsing."""
import sys, os, csv, io, json, hashlib, numpy as np
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/r116"
sys.path.insert(0, f"{B}/r84"); import data84 as D
W = D.W; L = json.load(open(f"{HERE}/data/LEDGER_wall.json"))
def load(half):
    f = f"{HERE}/data/" + ("halfA.csv" if half == "A" else "halfB_sealed.csv"); raw = open(f, "rb").read()
    if half == "B":
        if hashlib.sha256(raw).hexdigest() != L["half_B_file_sha256"]: sys.exit("HASH MISMATCH (half B) - abort")
        print("half B file hash verified against the ledger", flush=True)
    rows = list(csv.DictReader(io.StringIO(raw.decode()))); by = {}
    for r in rows: by.setdefault(r["subject"], []).append(r)
    P = []
    for sid in sorted(by, key=lambda s: int(s)):
        R = by[sid]; seq = []
        for blk in sorted({int(r["block"]) for r in R}):
            Bk = sorted([r for r in R if int(r["block"]) == blk], key=lambda r: int(r["newTrlNum"]))
            o = np.array([float(r["parcel_x"]) for r in Bk]); b = np.array([float(r["cart_x"]) for r in Bk]); sd = np.array([float(r["sd"]) for r in Bk])
            ctx = "CP" if Bk[0]["blockType"] == "meanShift" else "OB"
            if len(Bk) >= 10: seq.append(dict(ctx=ctx, d=o[:-1] - b[:-1], y=b[1:] - b[:-1], sig=sd[:-1], H=float("nan")))
        x = dict(id=f"wall_{sid}", seq=seq, U=1/300., z0=1.5, rng=300.); p = W.add_dists(x, W.F6.flatten_b(x, False), False)
        p["w"] = "wall" + half; P.append(p)
    return P
if __name__ == "__main__":   # structure check on half A only
    P = load("A"); n = [len(p["d"]) for p in P]
    print(len(P), "people (half A); trials per person", min(n), "-", max(n), "; exact-zero share", round(float(np.mean(np.concatenate([p["y"] for p in P]) == 0)), 3),
          "; OB share", round(float(np.mean(np.concatenate([np.array(p["ctx"]) == "OB" for p in P]))), 3))
