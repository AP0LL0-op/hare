#!/usr/bin/env python3
"""Compare a rerun sealed-test result with the published one (NaN-aware; ignores run-time fields).

Usage: python3 tools/compare_results.py RERUN.json PUBLISHED.json
"""
import json, math, sys

IGNORE = {"sec", "sec_per_person"}


def diffs(x, y, path=""):
    out = []
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted(set(x) | set(y)):
            if k in IGNORE:
                continue
            if k not in x or k not in y:
                out.append(f"{path}.{k}: missing on one side")
            else:
                out += diffs(x[k], y[k], f"{path}.{k}")
    elif isinstance(x, list) and isinstance(y, list):
        if len(x) != len(y):
            return [f"{path}: length {len(x)} vs {len(y)}"]
        for i, (u, v) in enumerate(zip(x, y)):
            out += diffs(u, v, f"{path}[{i}]")
    elif isinstance(x, float) and isinstance(y, float) and math.isnan(x) and math.isnan(y):
        pass
    elif x != y:
        out.append(f"{path}: {x!r} vs {y!r}")
    return out


import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pseudo import pseudo_json  # published results use hashed participant IDs

a, b = pseudo_json(json.load(open(sys.argv[1]))), pseudo_json(json.load(open(sys.argv[2])))
if b.get("per_person") == "withheld":
    print("published per-person results are withheld; comparing the summary only")
    a, b = {"summary": a["summary"]}, {"summary": b["summary"]}
d = diffs(a, b)
print("verdict (rerun / published):", a["summary"].get("verdict"), "/", b["summary"].get("verdict"))
print("IDENTICAL" if not d else f"{len(d)} DIFFERENCES")
for line in d[:20]:
    print("  ", line)
sys.exit(0 if not d else 1)
