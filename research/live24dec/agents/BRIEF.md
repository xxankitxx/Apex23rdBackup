# Rules for every agent, 24 Dec 2026 evening. Read fully first.
The owner is not technical and runs a PAPER-trading system for NIFTY weekly options (D:/ApexOptions). They are tired of losses and of vague or wrong claims. Your report is read by them and by outside critics.
LIMITS
- Read-only on all code, data and docs. Write ONLY your own report research/live24dec/agents/NN.md and helper scripts in research/live24dec/agents/NN_work/. No fixes, no commit, no git changes.
- Never open, list or print D:/ApexOptions/secrets, credentials, tokens or .env files. No broker calls (only agent 08 may). No package installs. No replay (run_apex.py replay, scripts/replay*, full-engine runs), no full test suite.
- Do not start or stop the engine or any other program. Do not touch other projects.
- One Python process at a time, `py -3.13 -B`, `nice -n 15`, about one minute a script, memory under 1.5 GB (stream the gz tapes, never load them whole). If you import apex set your own APEX_PORT = 9500 + 10 x your number.
- From 16:28 the nightly job runs: read data/nightly_status.json; while it runs do reading only, no heavy script.
- Use graphify first for code questions: `graphify def NAME`, `graphify callers NAME`, `graphify query "..."`; then read only those lines.
METHOD
- Write the rule or question down before you see any result. Say how many things you tried. Losing counts first, then profit, always net of charges when it is there.
- Say how many trades and days back each number. Under 30 trades is a lead, not proof. Do not claim what you did not measure; say what you could not check.
- Compare entry rules with random entries on the same option/side/hold where you can.
- Use only facts known at entry. Leave out the 26 test-book trades held through the power cut (12:33:28 to 12:50:33) and the feed drop 14:48:06 to 14:50:31 where they matter.
FACTS ALREADY ESTABLISHED (check, do not repeat the work)
- Live account "conductor" = apex_edge ("Pullback") first, spot_orb45 ("Opening range") second, no refusals, all-in, Rs 1,00,000 a day. Shadows: conductor_y23, _pf (profit floor), _p4 (four books), _pp (premium plan), _pl (new, from the next session).
- Today, net: +20,810, +13,338, -13,464, -2,054. Live 1,18,631; pf 1,00,216; p4 1,12,059; pp 1,27,364; c20_9y alone 85,668.
- docs/189 (mistakes note), docs/187 (23 Dec), docs/186 (audit), docs/129 and 120 (loss studies), research/live24dec, research/live23dec (fast two-year bench in N). Two years earlier the pair lost: 867 of 1,455 trades, -0.12 % a trade.
- Data: data/paper/2026-12-24.json (books' trades), data/paper/conductor*_2026-12-24.jsonl, data/ticks/2026-12-24.jsonl.gz (to 12:33:28) and .p2.jsonl.gz (from 12:50:33), data/recovered/2026-12-24, data/logs/*.log, data/logs/perf_2026-12-24.jsonl. Today's page evidence file: look under data/ for the 24 Dec insight/evidence jsonl.
- The laptop clock ran about 1.9 s slow after 12:50 and the page hid the scores when the delay read below -1 s; fixed this evening (limit -5 s).
REPORT (NN.md, under 90 lines): 1) one-line answer in plain words; 2) what was measured and the numbers; 3) cause with file:line; 4) what to do, marked "bug fix", "display change" or "TRADING RULE (owner decides)"; 5) what is unsure or not checked.
Your final message back: at most 12 lines with the main findings and the numbers that support them.
