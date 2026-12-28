# Common brief, second round (23 Dec, evening). Read fully first.

First read research/live23dec/BRIEF.md: ALL its rules bind you too (file ownership, never open secrets/, no git state change, no engine/gateway/live start, no installs, CRLF files, date gating, atomic writes, all-in one position, plain dashboard wording, honest reports). Background: docs/187_LIVE_NOTES_23DEC.md (sections E and F: what was built tonight).

State: the first build is finished and passed the whole suite (1,615 passed). A copy of that tested state is research/live23dec/tested_1730/state.tgz (tar of apex, tests, docs, run_apex.py): extract to your own scratch folder if you need a "before" version. The owner starts the engine at 08:15 tomorrow for a real paper session, so the bar for a change is: clearly better, small, tested, and unable to stop the start. An improvement you are unsure of is a line in your report, not an edit. "Nothing here is worth changing" is a good result.

More rules for this round
- Twelve workers run at once on one laptop whose processor may be clamped to a quarter speed. Run ONE process at a time, prefer small samples, stream big files, no busy loops. No replay, no fastlab run, no engine tape run, no full test suite. Timings taken now are noisy: compare before/after interleaved in the same run.
- Tests: use the APEX_PORT given in your task. Scratch: C:\Users\Ankit Madhogaria\AppData\Local\Temp\claude\s\656832260553\scratchpad\<your task letter>\ . Research output only in research/live23dec/<your task letter>/.
- A simulated 24 Dec session (made-up prices, launcher-style environment, new accounts on) is running on port 8795: http://127.0.0.1:8795/ , http://127.0.0.1:8795/api/state ; its files are in the newest data/sim/20261223-* folder. READ ONLY and gently; do not stop it, do not start another. It loads Python as of about 17:40, but serves static files from disk. Made-up prices prove plumbing, never profit.
- Do not write under data/ except where your task says so.
- Do not start sub-agents.
- Trading behaviour (what is bought, when, when it is sold, on any account) must not change tonight, with no exception. Research that suggests a change goes in the report with its evidence, counts of losing days first, how many alternatives you tried, and how it does on days not used to choose it. The owner has been burned by hindsight results; most past searches here ended in "nothing holds". Say so when that is the answer. The first live account's record is 9 Nov to 23 Dec 2026, about 30 sessions: small.
- Exit rules were studied tonight on real paths (research/live23dec/exits/EXITS.md) and none holds: do not repeat it.
- Finish and report by 21:15 IST (check `date`). If you run out of time, leave your files in a working, tested state.

Report, under 450 words: what you changed (file, function) and what the owner will notice; evidence with exact commands and counts; what you decided NOT to change and why; needs in files you do not own; anything unverified.
