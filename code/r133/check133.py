"""R133 environment check before opening split B: the PC's split-A results must reproduce the cloud split-A results (same code, same data)."""
import json, sys
H = "/home/apollo/biological computing/r110run/bc/r133"
a = {r["id"]: r for r in json.load(open(f"{H}/results133_A.json"))["R"]}; b = {r["id"]: r for r in json.load(open(f"{H}/results133_A_cloud.json"))["R"]}
if set(a) != set(b): sys.exit("people differ - abort")
worst = max(abs(a[i][m]["bic"] - b[i][m]["bic"]) for i in a for m in ("GD", "H6", "H6SU", "MISH", "RBOSB"))
n21 = max(abs(a[i]["N21B"]["bic"] - b[i]["N21B"]["bic"]) for i in a)
print(f"split A reproduced: max BIC difference HARE/RBO-S {worst:.2e}, N21 {n21:.2e} (N21 uses a numerical optimizer; reported only)")
if worst > 1e-6: sys.exit("PC does not reproduce the cloud split-A fits - abort, do not open split B")
print("OK to open split B")
