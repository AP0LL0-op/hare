R112 — Nassar 2021 model: validation + development comparison (see PREREG.md). Lives inside the R110 package (uses its data and GD fits).

cd ~/"biological computing/r110run/bc/r112"
~/"biological computing/.venv/bin/python" run112.py
~/"biological computing/.venv/bin/python" analyze112.py

Cloud smoke test (4 development people) ran end to end in 30 s on 2 cores.
eqtest/ = the check that our Python port matches the authors' original MATLAB code (run in Octave): max difference 6.2e-15.
