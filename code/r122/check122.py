"""R122 environment check before opening half B: the PC's half-A results must reproduce the cloud half-A results (same code, same data)."""
import json, sys
H = "/home/apollo/biological computing/r110run/bc/r122"
a = {r["id"]: r for r in json.load(open(f"{H}/results122_A.json"))["R"]}; b = {r["id"]: r for r in json.load(open(f"{H}/results122_A_cloud.json"))["R"]}
if set(a) != set(b): sys.exit("people differ - abort")
worst = max(abs(a[i][m]["bic"] - b[i][m]["bic"]) for i in a for m in ("GD", "EN", "MISH", "RBOS"))
n21 = max(abs(a[i]["N21"]["bic"] - b[i]["N21"]["bic"]) for i in a)
print(f"half A reproduced: max BIC difference HARE/RBO-S {worst:.2e}, N21 {n21:.2e}")
if worst > 1e-6: sys.exit("PC does not reproduce the cloud half-A fits - abort, do not open half B")
print("OK to open half B")
