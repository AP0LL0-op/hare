#!/usr/bin/env python3
"""One-time pass (run Dec 7, 2026): replace platform IDs in results, ledgers and non-frozen JSON with hashed IDs.

Ledgers are rewritten at the text level so that tools/setup_run.py can restore their exact original bytes from the
raw data (the Seow ledger in code/r105 is a frozen file; its original hash is re-checked after restoration).
"""
import glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from pseudo import pseudo_json, pseudo_text  # noqa: E402

structural = sorted(glob.glob(os.path.join(REPO, "results", "*.json"))) + [os.path.join(REPO, "code", "r108", "screen108.json")]
textual = [os.path.join(REPO, "ledgers", "LEDGER_seow.json"), os.path.join(REPO, "ledgers", "LEDGER_foucault_exp2.json"),
           os.path.join(REPO, "code", "r105", "LEDGER_seow.json")]

for f in structural:
    s = open(f).read(); d = json.loads(s); p = pseudo_json(d)
    if p != d:
        json.dump(p, open(f, "w")); print("structural:", os.path.relpath(f, REPO))
for f in textual:
    s = open(f).read(); t = pseudo_text(s)
    if t != s:
        open(f, "w").write(t); print("text:", os.path.relpath(f, REPO))

# Participant IDs inside raw-data file paths listed in BUNDLE_SHA256SUMS (hashes are left unchanged).
import re  # noqa: E402
from pseudo import tok  # noqa: E402
f = os.path.join(REPO, "BUNDLE_SHA256SUMS")
lines = []
for line in open(f).read().split("\n"):
    if "  " in line:
        h, p = line.split("  ", 1)
        line = h + "  " + re.sub(r"(?<![0-9a-f])([0-9a-f]{24})(?![0-9a-f])", lambda m: tok(m.group(1)), p)
    lines.append(line)
open(f, "w").write("\n".join(lines))
