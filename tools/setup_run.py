#!/usr/bin/env python3
"""Make a runnable copy of the Mish code without touching the frozen originals.

The analysis code hard-codes the root /home/claude/bc (and two sealed-test paths). Those files are
hashed in code/r104/FROZEN.txt and code/r105/FROZEN.txt, so they stay byte-identical in code/.
This script copies code/ to RUN_DIR, rewrites the paths in the copy only, and links the raw data
into the folder names the loaders expect.

Usage:
    python3 tools/setup_run.py --raw data/raw --out run
    cd run && python3 build_data.py        # builds P7.pkl and P8.pkl from the raw files
"""
import argparse, csv, hashlib, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

# raw/<name> (top-level README layout) -> folder name the loaders read, relative to RUN_DIR
RAW_LINKS = {
    "nassar2021": "nassar21_untrusted",          # expects x/Brain2021Code/realSubjects/Normal Controls/
    "nassar_bruckner_2019": "nbf_untrusted",     # expects x/cannonBehavData_forDryad/ADL_*.mat
    "loosen": "loosen_untrusted",                # expects pt1.csv, t2.csv
    "bruckner": "bruckner_untrusted/repo",       # expects al_data/
    "foucault_exp1": "foucault_untrusted/repo/data",  # expects change-point-env/
    "foucault_exp2": "fou2_untrusted/repo/data",      # expects random-walk-env/
}


def restore_ledgers(raw, out):
    """The repo stores ledgers with hashed participant IDs (tools/pseudo.py). The sealed-test scripts need the original
    IDs, so rebuild the exact original ledgers from the IDs in the raw data, and re-check the frozen Seow ledger's hash."""
    sys.path.insert(0, HERE)
    from pseudo import restore_text
    ids = set()
    fou2 = os.path.join(raw, "foucault_exp2", "random-walk-env")
    if os.path.isdir(fou2):
        ids |= set(os.listdir(fou2))
    for f in ("halfA.csv", "halfB_sealed.csv"):
        p = os.path.join(raw, "seow_gillan_2020", f)
        if os.path.exists(p):
            ids |= {r["id"] for r in csv.DictReader(open(p, newline=""))}
    src = os.path.join(REPO, "ledgers", "LEDGER_foucault_exp2.json")
    open(os.path.join(out, "LEDGER_foucault_exp2.json"), "w").write(restore_text(open(src).read(), ids))
    led = os.path.join(out, "r105", "LEDGER_seow.json")
    text = restore_text(open(led).read(), ids)
    open(led, "w").write(text)
    want = [l.split()[0] for l in open(os.path.join(REPO, "code", "r105", "FROZEN.txt")) if l.strip().endswith("r105/LEDGER_seow.json")][0]
    got = hashlib.sha256(open(led, "rb").read()).hexdigest()
    print("restored r105/LEDGER_seow.json:", "matches frozen hash" if got == want else "DOES NOT match frozen hash (Seow raw data missing?)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True, help="folder holding the raw datasets (see data/README.md)")
    ap.add_argument("--out", required=True, help="new run folder to create")
    a = ap.parse_args()
    raw, out = os.path.abspath(a.raw), os.path.abspath(a.out)
    if os.path.exists(out):
        sys.exit(f"{out} already exists; choose a new folder")

    shutil.copytree(os.path.join(REPO, "code"), out)
    restore_ledgers(raw, out)
    reps = [
        ("/home/claude/r76_untrusted/r76/LEDGER.json", os.path.join(out, "LEDGER_foucault_exp2.json")),
        ("/home/claude/fou2_untrusted", os.path.join(out, "fou2_untrusted")),
        ("/home/claude/bc", out),
    ]
    n = 0
    for root, _, files in os.walk(out):
        for f in files:
            if not f.endswith(".py"):
                continue
            p = os.path.join(root, f)
            s = open(p, encoding="utf-8").read()
            t = s
            for old, new in reps:
                t = t.replace(old, new)
            if t != s:
                open(p, "w", encoding="utf-8").write(t)
                n += 1
    print(f"rewrote paths in {n} files under {out}")

    for name, target in RAW_LINKS.items():
        src = os.path.join(raw, name)
        if not os.path.isdir(src):
            print(f"  missing raw/{name} (skipped)")
            continue
        dst = os.path.join(out, target)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        os.symlink(src, dst)
        print(f"  linked raw/{name} -> {target}")

    seow = os.path.join(raw, "seow_gillan_2020")
    for f in ("halfA.csv", "halfB_sealed.csv"):
        if os.path.exists(os.path.join(seow, f)):
            os.symlink(os.path.join(seow, f), os.path.join(out, "r105", f))
            print(f"  linked seow_gillan_2020/{f} -> r105/{f}")

    shutil.copy(os.path.join(HERE, "build_data.py"), os.path.join(out, "build_data.py"))
    print("done. next: cd", out, "&& python3 build_data.py")


if __name__ == "__main__":
    main()
