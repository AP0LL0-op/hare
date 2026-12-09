"""Foucault & Meyniel 2024 (ada-learn v1.0, Zenodo 11180859): download + 3-way split ON ARRIVAL.
Looks at FILE NAMES ONLY. No data file is parsed. Prints counts and names only.

- Subjects are identified by 'sub-<id>' in paths and stratified by study folder (main vs pilot, etc.).
- Seeded shuffle -> A (open, build/check), B (sealed, prereg test), C (sealed reserve).
- B and C member files are copied byte-for-byte into sealed zips and SHA-256 hashed per file + per zip.
- Files with no subject ID that look like data (could pool all subjects) are sealed separately, not opened.
- The raw download is deleted after the split (re-downloadable from Zenodo; md5 recorded).
"""
import hashlib, json, os, re, sys, urllib.request, zipfile, random, time
from collections import defaultdict

SEED = 20261209
REC = "11180859"
MD5 = "ec4e4806fc76166916e9633c4ad0300d"
OUT = os.environ.get("FM24_OUT") or os.path.expanduser("~/biological computing/r110run/bc/fm24")
DATA_EXT = {".csv", ".tsv", ".json", ".npy", ".npz", ".pkl", ".pickle", ".mat", ".h5", ".hdf5", ".txt", ".feather", ".parquet", ".xlsx"}
SUB = re.compile(r"(?:^|/)([a-z-]+)_subject-([0-9a-f]+)_")   # <study>_subject-<prolific id>_run-...
OPEN_META = ("data/group_defs/", "task-parameters.csv")       # group lists + task settings: no behavior; opened (disclosed)
PRIORITY = ["ada-pos-prob", "ada-prob-pos", "ada-pos", "ada-prob"]  # stratum = first study a person appears in, in this order

os.makedirs(OUT, exist_ok=True)
raw = os.path.join(OUT, "raw_ada-learn-v1.0.zip")
LED = os.path.join(OUT, "LEDGER_fm24.json")
prior = None
if os.path.exists(LED):
    prior = json.load(open(LED))
    if any(prior["ids"][s] for s in "ABC"): sys.exit("A real split already exists. Refusing to re-split.")
    os.rename(LED, os.path.join(OUT, "LEDGER_fm24_attempt1_nomatch.json"))   # attempt 1: no subject matched, all data sealed unopened
    for s_ in ("B", "C", "shared_sealed"):
        p_ = os.path.join(OUT, f"sealed_{s_}.zip")
        if os.path.exists(p_): os.remove(p_)

# 1. download via the Zenodo API (gets the exact file link)
if not os.path.exists(raw):
    meta = json.load(urllib.request.urlopen(f"https://zenodo.org/api/records/{REC}"))
    url = meta["files"][0]["links"]["self"]
    print("Downloading", url)
    urllib.request.urlretrieve(url, raw)
md5 = hashlib.md5(open(raw, "rb").read()).hexdigest()
assert md5 == MD5 or os.environ.get("FM24_TEST"), f"md5 mismatch: {md5}"
print("md5 OK")

# 2. names only
Z = zipfile.ZipFile(raw)
names = [n for n in Z.namelist() if not n.endswith("/")]
assert not any(n.startswith("/") or ".." in n.split("/") for n in names), "unsafe path in zip"
files_of = defaultdict(list); studies_of = defaultdict(set)
shared_open, shared_sealed = [], []
for n in names:
    m = SUB.search(n)
    if m:
        files_of[m.group(2)].append(n); studies_of[m.group(2)].add(m.group(1))
    elif any(k in n for k in OPEN_META):
        shared_open.append(n)
    elif os.path.splitext(n)[1].lower() in DATA_EXT and "/data" in "/" + n.lower():
        shared_sealed.append(n)   # possible pooled data: keep sealed
    else:
        shared_open.append(n)     # code, docs, task files

# 3. stratified seeded split
unk = {st for v in studies_of.values() for st in v} - set(PRIORITY)
assert not unk, f"unknown study prefixes: {unk}"
by_study = defaultdict(list)
for sid, sts in studies_of.items(): by_study[min(sts, key=PRIORITY.index)].append(sid)
subj = {(st, sid): files_of[sid] for st, ids in by_study.items() for sid in ids}
assign = {}
rng = random.Random(SEED)
for study in sorted(by_study):
    ids = sorted(set(by_study[study])); rng.shuffle(ids)
    k = len(ids)
    for i, sid in enumerate(ids):
        assign[(study, sid)] = "ABC"[min(2, i * 3 // k)]

# 4. write A open, B/C sealed
sha = lambda b: hashlib.sha256(b).hexdigest()
ledger = dict(attempt1="no subject matched (sub- pattern); all data went to the sealed shared zip unopened; only file names were inspected" if prior else None, open_meta=list(OPEN_META), dataset="Foucault & Meyniel 2024, ada-learn v1.0", zenodo=REC, md5=md5, seed=SEED,
              created=time.strftime("%Y-%m-%d %H:%M:%S"), rule="one person = all their files (Prolific ID); stratum = first study in PRIORITY order; sorted IDs shuffled with random.Random(seed); thirds A/B/C",
              ids={"A": [], "B": [], "C": []}, files={"B": {}, "C": {}, "shared_sealed": {}}, zips={})
adir = os.path.join(OUT, "A")
for n in shared_open:
    p = os.path.join(adir, n); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(Z.read(n))
zips = {s: zipfile.ZipFile(os.path.join(OUT, f"sealed_{s}.zip"), "w", zipfile.ZIP_DEFLATED) for s in ("B", "C", "shared_sealed")}
for key in sorted(subj):
    s = assign[key]; ledger["ids"][s].append("/".join(key))
    for n in subj[key]:
        b = Z.read(n)
        if s == "A":
            p = os.path.join(adir, n); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(b)
        else:
            zips[s].writestr(n, b); ledger["files"][s][n] = sha(b)
for n in shared_sealed:
    b = Z.read(n); zips["shared_sealed"].writestr(n, b); ledger["files"]["shared_sealed"][n] = sha(b)
for s, z in zips.items():
    z.close(); ledger["zips"][s] = sha(open(os.path.join(OUT, f"sealed_{s}.zip"), "rb").read())
Z.close()
json.dump(ledger, open(os.path.join(OUT, "LEDGER_fm24.json"), "w"), indent=1)
os.remove(raw)

# 5. report: counts + names only
print("\nPeople per stratum and split:")
for study in sorted(by_study):
    c = {s: sum(1 for (st, i), v in assign.items() if st == study and v == s) for s in "ABC"}
    print(f"  {study or '(root)'}: A={c['A']} B={c['B']} C={c['C']}")
print(f"Shared open files: {len(shared_open)}  | shared SEALED (pooled-data suspects): {len(shared_sealed)}")
for n in shared_sealed: print("   sealed:", n)
print("Ledger:", os.path.join(OUT, "LEDGER_fm24.json"), "| zip hashes:", {k: v[:12] for k, v in ledger["zips"].items()})
