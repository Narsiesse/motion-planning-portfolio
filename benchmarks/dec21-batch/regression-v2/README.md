# Regression suite Dec 21 (3050)
One command re-runs 26 graded cases in isolated folders and checks
each observed prediction/checker status against its registered
expectation in cases.json. Lap print per case. Independent checker
recounts matches by re-reading every case result JSON.
Expected-miss cases are deliberate: the miss stands, and the suite
fails if it silently flips. Pure stdlib; cpp-astar case compiles its
bundled C++ if a compiler is present, as in the Dec-20 suite.

v2 fix (Dec 21 seat finding): v1 seat run matched 25/26; rule36-writeup
exited 1 with no JSON. Cause: WRITEUP.md contains non-ASCII arrows/dashes
and the script opened it with the Windows default cp1252 encoding.
Fix: explicit encoding="utf-8" in the rule36 script, PYTHONUTF8=1 for
child cases in the runner/RUN.cmd, UTF-8 result reads/writes. Bars,
cases, and expectations unchanged.
