"""Writes FROZEN133.txt: SHA-256 of every R133 file, the data ledger and the full import chain (paths relative to bc/). Run once, after the prereg is final."""
import hashlib, os, sys
B = "/home/apollo/biological computing/r110run/bc"
FILES = ["d93/swap93.py", "r104/rbo104.py", "r104/rbos104.py", "r106/swap106.py", "r110/graded110.py", "r112/n21.py", "r113/told113.py", "r115/harm115.py",
         "r24/dsc.py", "r25/fit25.py", "r26d/fit26d.py", "r28/fit28.py", "r30/group30.json", "r31/data31.py", "r35/fit35.py", "r35/group35.json", "r36/fit36.py",
         "r54/m1w.py", "r62/noiseN.py", "r69/foucault_load.py", "r72/circ72.py", "r73/small73.py", "r77/white77.py", "r80/pass80.py", "r84/data84.py", "r84/m1sh.py",
         "r95/swap95.py", "r99/swap99.py", "fm24/fm24_133.py", "fm24/LEDGER_fm24.json",
         "r133/hare6_133.py", "r133/run133.py", "r133/analyze133.py", "r133/check133.py", "r133/PREREG133.md"]
if os.path.exists(f"{B}/r133/FROZEN133.txt"): sys.exit("FROZEN133.txt already exists - not overwriting")
with open(f"{B}/r133/FROZEN133.txt", "w") as f:
    f.write("# R133 frozen code (SHA-256, path relative to bc/). run133.py B refuses to run if any hash differs.\n")
    for p in FILES: f.write(f"{hashlib.sha256(open(f'{B}/{p}', 'rb').read()).hexdigest()}  {p}\n")
print(f"FROZEN133.txt written ({len(FILES)} files)")
