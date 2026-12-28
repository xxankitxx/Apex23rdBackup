# Common brief: APPLY display fixes from docs/186 (owner approved "Apply display fixes", 23 Dec 07:54 IST)

Project D:\ApexOptions, a PAPER-trading options system. Read docs/186_INDEPENDENT_AUDIT_OF_DOC185_CHANGES_COUNTEREXAMPLES_AND_CORRECTIONS_23DEC.md sections 3.x for the findings named in your task (IDs like A1, B1); the counterexample scripts are in research/audit186/<letter>/, and pre-change copies of the files are in research/audit186/ref/pre186/.

## Hard rules
- DEADLINE: the market opens at 09:15 IST and the owner will start the engine. Finish and report within 20 minutes of starting. Do the items in the order given; if you are running out of time, STOP at a clean point, leave every file syntactically valid with its tests passing, and report exactly what you did not do. A half-done item must be reverted, not left in.
- Edit ONLY the files listed as yours. Other workers are editing other files at the same moment. Never touch a file not on your list (if you believe you must, do not; report it).
- DISPLAY ONLY. Nothing you change may alter an order, quantity, capital, an entry or exit decision, a rule input, a score weight or budget. If a fix would, skip it and say so.
- No replay, tape, parity script, engine, gateway, feed or browser. Never open the secrets folder. No git state changes. No `graphify update` (the lead runs it).
- `apex/static/app.js`, `apex/static/index.html`, `apex/static/commentary.js`, `apex/engine_main.py` use CRLF line endings: preserve them exactly (edit with a script that reads/writes with newline='' and replaces exact strings, or the Edit tool; verify afterwards that the count of b'\r\n' equals the count of b'\n').
- Python: `py -3.13 -B`, tests as `APEX_PORT=<your port> PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 py -3.13 -B -m pytest <files> -q -p no:cacheprovider`. Node tests: `node tests/<file>.cjs </dev/null`. Do NOT run the whole pytest suite (the lead does). Run only the tests covering your files, and `node --check` on every JS file you touch.
- Every fix gets a test that fails on the pre-change file (prove it once against research/audit186/ref/pre186/<file> or by temporarily reasoning from the audit script) and passes now. Put new tests in the new test file named in your task; change an existing assertion only where your task says so, and list each one changed with the reason.
- Keep wording short: the owner wants glanceable panels, not longer paragraphs. Do not add new panels or change layout.
- Comments in code: one short line saying why, tagged "docs/186 <ID>".

## Final message (to the lead)
Per item: done / not done; file and function changed; the test that covers it; any existing assertion you changed and why; anything that behaves differently for the owner; anything you are unsure of. Then the exact test commands you ran and their results. No padding.
