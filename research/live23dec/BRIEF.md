# Common brief for the 23 Dec evening build (read fully before touching anything)

Project: D:\ApexOptions, a PAPER-trading NIFTY weekly-options engine (Python 3.13, `py -3.13`) with a browser dashboard (plain JS in apex/static, no build step) and a Node observer (apex/session_evidence.cjs). The owner is not technical, judges by live profit and trade count, and has told me to own the system and improve it. The engine is NOT running now (market closed); it will be started tomorrow at about 08:15 by the owner. Nothing you do may stop it starting.

Read first: docs/187_LIVE_NOTES_23DEC.md (today's notes), research/live23dec/BUILD_MAP.md (verified code map with file:line — re-check lines before editing), research/live23dec/findings.md and WALKFORWARD.md (why).

## Rules that bind every worker
- Touch ONLY the files your task names. Other workers are editing other files at the same time. If you need a change in a file you do not own, do not make it: describe it exactly in your report.
- Pre-change copies of the main files are in research/live23dec/pre/ (path with / replaced by __). Do not edit them.
- CLAUDE.md: use the code graph before grep (`graphify def NAME`, `graphify callers NAME`, `graphify outline FILE`, `graphify query "..."`); read raw files only at the lines they point to. Do not run `graphify update` (I will).
- Never open, print or modify anything under secrets/. No git commands that change state (no add/commit/stash/checkout/reset). Do not start the engine, the gateway, a replay, fastlab or any long job. Do not install packages.
- Tests: pytest with its own port and the conftest fence, e.g. `APEX_PORT=89xx PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 py -3.13 -B -m pytest tests/<files> -q -p no:cacheprovider` (use the port given in your task). Run ONLY the test files that cover your change, never the whole suite (I run it once at the end). Node tests: `node tests/<name>.cjs </dev/null`.
- Line endings: apex/static/app.js, apex/static/index.html, apex/static/commentary.js and apex/engine_main.py are CRLF and must stay CRLF on every line (check `b.count(b'\r\n') == b.count(b'\n')` after editing). Everything else keeps what it has.
- Atomic file writes in Python use apex/fsutil.replace (Windows locks).
- The owner trades ALL-IN, one position at a time. Never add position sizing, partial exits or a second simultaneous position. No time-of-day wall on the live account.
- Old days must replay exactly as before: every behaviour change is gated by a date constant in apex/config.py (pattern: SUMMIT_FROM, SUMMIT_LEVEL_ALL_FROM) with the value "2026-12-24", so a run of any earlier day is unchanged.
- No extra cost on the engine's hot path (the step runs ~600 times a minute): O(1) per step, nothing per step that allocates large objects, file writes at most once a minute per account.
- A new static file must be added to `apex/gateway.py` `_LIVE_RE` (if served from static/live) and `run_apex.DASHBOARD_ASSETS`; tell me rather than editing files you do not own.
- Dashboard wording: glanceable — badges, dials, one short line. No paragraphs at the top of the screen. Plain words, no jargon. Rupee figures after charges are "account"; rule-price figures say "rule".
- Every new behaviour gets a test that fails on the pre-change file and passes after; a new account or book also gets a WHOLE-ENGINE test on the rig (tests/test_wp2.py `Rig`; see tests/test_newbooks_engine_17dec.py). If an existing assertion must change, change only that assertion and list it with the reason.
- Think through an engine restart mid-session for any new state (it must come back the same or safely empty), and a first start on 24 Dec with files saved by today's code.
- Report honestly. Say what you did not do or could not verify. Do not claim something works unless a command you ran shows it.

## Report format (under 600 words)
What you changed (file, function), what the owner will see differently, tests added and their results (exact commands and counts), existing assertions changed (with reason), changes you need in files you do not own, anything unverified, anything you are unsure of.
