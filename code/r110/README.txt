R110 — graded learning rate (see PREREG.md). Folder: ~/biological computing/r110run/bc/r110

1) Screen (284 people):
   cd ~/biological\ computing/r110run/bc/r110
   ../../../.venv/bin/python run110.py screen
   ../../../.venv/bin/python analyze110.py screen
2) Only if analyze prints "screen_pass": true:
   ../../../.venv/bin/python run110.py confirm
   ../../../.venv/bin/python analyze110.py confirm
Optional quick check first: SMOKE=1 ../../../.venv/bin/python run110.py screen  (4 people, ~10 s)
Cloud smoke test: Mish refit reproduced stored BIC exactly; the graded code with a constant rate equals Mish to 4e-15.
Send me summary110_screen.json (and results110_screen.json) when done.
