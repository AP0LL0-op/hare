"""R133 loader: Foucault & Meyniel 2024 (Open Mind), ada-learn v1.0. Magnitude task ('ada-pos', snowball / hidden-person task) only.
Linear 0-1 screen, rescaled x300 to the development 0-300 convention (outcome SD 10/300 -> 10; U = 1/300, z0 = 1.5).
Sessions of 75 outcomes, change-points with p_c = .1 (minimum run 3), hidden mean in [.1, .9]. The slider starts each session at 0.5.
Main study: 6 magnitude sessions per person; pilot: 10. Session 0 (training, not paid) is real behavior and is kept, as the authors keep it.
estimate[t] = slider position recorded when outcome t+1 lands, i.e. after seeing outcome t. Prediction before outcome t = estimate[t-1]
(estimate[-1] = 0.5). So per session: b = [0.5] + estimate; d = outcome - b[:-1]; y = b[1:] - b[:-1] (75 moves; the last move is known here).
flatten_b drops each block's first trial, as for every block-structured set.
Information parity (manifest, R133): participants were not told the noise level or the change rate (told only that the person
'doesn't always throw straight' and moves 'from time to time without you being informed'). Single context ('CP'). H = nan (not given).
sig = recorded sequenceStd x 300 (= 10); models run blind use it only for scoring parity checks, never as an input.
Between-session feedback (true hidden positions shown after each session) is not given to any model (equal treatment; logged limitation).
Half B / C members are read from the sealed zips and verified against LEDGER_fm24.json before parsing."""
import sys, os, io, csv, json, hashlib, zipfile, numpy as np
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/fm24"
sys.path.insert(0, f"{B}/r84"); import data84 as D
W = D.W; L = json.load(open(f"{HERE}/LEDGER_fm24.json")); csv.field_size_limit(10**9)
ROOT = "cedricfoucault-ada-learn-da1fce7/data/"; SCALE = 300.
def _members(split):
    """(name, bytes) for every subject file of a split. Sealed splits are hash-checked first."""
    if split == "A":
        for n in sorted(os.listdir(f"{HERE}/A/{ROOT}")):
            if "_subject-" in n: yield n, open(f"{HERE}/A/{ROOT}{n}", "rb").read()
        return
    Z = zipfile.ZipFile(f"{HERE}/sealed_{split}.zip"); exp = L["files"][split]
    assert hashlib.sha256(open(f"{HERE}/sealed_{split}.zip", "rb").read()).hexdigest() == L["zips"][split], f"ZIP HASH MISMATCH {split} - abort"
    for n in sorted(exp):
        b = Z.read(n)
        if hashlib.sha256(b).hexdigest() != exp[n]: sys.exit(f"HASH MISMATCH {split}/{n} - abort")
    print(f"split {split}: zip + {len(exp)} file hashes verified against the ledger", flush=True)
    for n in sorted(exp): yield os.path.basename(n), Z.read(n)
def _pos_sessions(raw):
    row = next(csv.DictReader(io.StringIO(raw.decode())))
    Dt = json.loads(row["studyRunData"])
    arrs = Dt["taskSessionDataArrays"] if Dt.get("nTasks", 1) > 1 else [Dt["taskSessionDataArray"]]
    for S in arrs:
        if S[0]["taskName"] == "ada-pos": return S
    return None
def load(split):
    by = {}                                           # one person = all their files (Prolific ID)
    for name, raw in _members(split):
        sid = name.split("_subject-")[1].split("_")[0]; S = _pos_sessions(raw)
        if S is not None: by.setdefault(sid, []).append((name.split("_subject-")[0], name, S))
    P = []
    for sid in sorted(by):
        # fixed rules (logged): magnitude data in two studies -> main study only; two runs of the same study (one person in A repeated
        # the main study) -> earliest run only (run ids are time-ordered ObjectIds; the later run follows prior exposure to the task)
        study, _, S = min(by[sid], key=lambda t: (["ada-pos-prob", "ada-prob-pos", "ada-pos"].index(t[0]), t[1]))
        seq = []
        for s in sorted(S, key=lambda s: s["taskSessionIdx"]):
            o = np.array(s["outcome"], float)*SCALE; e = np.array(s["estimate"], float)*SCALE
            b = np.concatenate([[0.5*SCALE], e]); sd = np.full(len(o), float(s["sequenceStd"])*SCALE)
            if len(o) >= 10: seq.append(dict(ctx="CP", d=o - b[:-1], y=b[1:] - b[:-1], sig=sd, H=float("nan")))
        x = dict(id=f"fm24_{sid[:8]}", seq=seq, U=1/300., z0=1.5, rng=300.); p = W.add_dists(x, W.F6.flatten_b(x, False), False)
        p["w"] = "fm24" + split; p["study"] = study; P.append(p)
    return P
if __name__ == "__main__":   # structure check on half A only
    P = load("A"); n = [len(p["d"]) for p in P]; y = np.concatenate([p["y"] for p in P]); d = np.concatenate([p["d"] for p in P])
    print(len(P), "people with magnitude data (split A); by study", {s: sum(p["study"] == s for p in P) for s in sorted({p["study"] for p in P})})
    print("trials/person", min(n), "-", max(n), "; exact-zero share", round(float(np.mean(y == 0)), 3), "; |d| median", round(float(np.median(np.abs(d))), 2),
          "; y/d median (d!=0)", round(float(np.median(y[d != 0]/d[d != 0])), 2), "; sig values", sorted(set(np.round(np.concatenate([p["sig"] for p in P]), 2))))
