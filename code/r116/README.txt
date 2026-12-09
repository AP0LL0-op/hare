R116 sealed test (see PREREG.md). Runs ONCE on half B.
cd ~/"biological computing/r110run/bc/r116"
OMP_NUM_THREADS=1 ~/"biological computing/.venv/bin/python" run116.py B
~/"biological computing/.venv/bin/python" analyze116.py B
Half A pipeline check was already run in the cloud (results116_A.json, summary116_A.json).
