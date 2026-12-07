#!/usr/bin/env python3
"""Hold back per-person results for datasets whose authors have not yet agreed to sharing derived fits.

Held (Dec 7, 2026; permission requested): Nassar et al. 2021 controls ("controls"), Loosen, Seow & Hauser 2024
sessions 1-2 ("pt1", "t2"), and Seow & Gillan 2020 ("seow..."). Group-level summaries stay public.

Full originals are moved to withheld/ (git-ignored). To release a dataset later, remove it from HELD,
copy the originals back from withheld/, and re-run this script.
"""
import glob, json, os, shutil

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HELD = ("controls", "pt1", "t2")
NOTE = "Per-person results for Nassar 2021, Loosen 2024 and Seow & Gillan 2020 are withheld pending the authors' permission."


def held(w):
    return isinstance(w, str) and (w in HELD or w.startswith("seow"))


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items()}
    if isinstance(x, list):
        return [strip(v) for v in x if not (isinstance(v, dict) and held(v.get("w")))]
    return x


os.makedirs(os.path.join(REPO, "withheld"), exist_ok=True)
for f in sorted(glob.glob(os.path.join(REPO, "results", "*.json"))):
    name = os.path.basename(f)
    d = json.load(open(f))
    if name.startswith("seal105_"):
        new = {"summary": d["summary"], "per_person": "withheld", "note": NOTE}
    else:
        new = strip(d)
    if new != d:
        keep = os.path.join(REPO, "withheld", name)
        if not os.path.exists(keep):
            shutil.copy(f, keep)
        if isinstance(new, dict):
            new.setdefault("note", NOTE)
        json.dump(new, open(f, "w"))
        print("withheld per-person rows:", name)
