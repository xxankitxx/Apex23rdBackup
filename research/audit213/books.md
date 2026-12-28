# Audit 213 - books and accounts (key "books") - 28 Dec 2026, 03:05-03:47 IST. FINAL.

Proof scripts and outputs: research/audit213/books/ . I wrote nothing outside that folder, except parity.py's own
two output files (the run the task ordered). Every process I started has ended.

## Findings, worst first

F1 (A: owner's rule broken; no wrong trade shown). "Shadow 24" is ON by default in today's live engine.
- apex/engine_main.py:4386 `os.environ.get("APEX_SHADOW24", "1") != "0"`: a second process is started
  (live_bridge.py:306) and after EVERY live step the engine's own thread packs and copies about 205 KB to it
  (engine_main.py:4255-4257). A new switch, born ON. docs/211 line 7 announces it; the owner was not asked.
- Rules: "no extra work in the engine's step", "switches that were OFF stay OFF".
- Measured (prove_hook_readonly.py, 3000 sends, machine about half busy): middle 0.54 ms, 99th 1.41, worst 3.88 ms.
  ChatGPT's own records (docs/213): worst 15.6-17.0 ms before its last change, 3.8 ms after.
  The loop's sleep absorbs it unless the step itself took over about 95 ms.
  The companion (worker_cost.py, all books flat): 2.8-3.5 ms a step = about 4 % of one processor, 228 MB of memory.
- It cannot change a book or account by rule: the handoff only reads (proved below). Only by time.
- Smallest fix, default OFF (three lines), plus removing the page link (F4):
  engine_main.py:4386  `os.environ.get("APEX_SHADOW24", "1") != "0"` -> `os.environ.get("APEX_SHADOW24") == "1"`
  run_apex.py:1054     `os.environ.get("APEX_SHADOW24", "1") == "0"` -> `os.environ.get("APEX_SHADOW24") != "1"`
  gateway.py:238       `os.environ.get("APEX_SHADOW24") == "0"`     -> `os.environ.get("APEX_SHADOW24") != "1"`
  (ChatGPT's check_bridge.py line 20 must then add APEX_SHADOW24="1".) No edit at all: set APEX_SHADOW24=0 before
  the launch; the launcher does not treat it as a live override.

F2 (B). With the comparison on, it can be dropped for the whole day at the start. No retry.
- live_bridge.py:330: dropped if the companion's first heartbeat is more than 12 s after its start.
- The REAL companion started 5 times tonight (worker_start.py, worker_start2.py), laptop on mains, 53-91 % busy with
  other audit jobs: first heartbeat after 25.3, 20.1, 26.5, 10.1, 10.7 s. Three of five over 12 s. With all 16
  processors busy it never started in 90 s (it runs at below-normal priority). Its imports alone: 9.4-13.4 s.
- Owner then sees "SHADOW 24 stopped comparing: Worker heartbeat missing" in the engine log and "Today's comparison
  is unavailable" on the page. Trading is not touched. Whether 09:00 trips it depends on how long the engine's own
  first step takes; not measurable here.
- Fix: F1. If kept on, line 330 needs a longer first allowance AND the 160-step buffer (16 s) must not fill meanwhile.

F3 (B). docs/211 calls the 24 variants "improved" (title, lines 7, 27, 33). They are fitted to hindsight: the 24
  survivors of 1,026 tries (171 books x 6 rules: 96 no candidate, 50 failed the later days, 24 kept, 1 unpriced) on
  45 taped days already studied. docs/210 line 9: 0 of 24 made money in both periods; 22 of 24 lost in the later one.
  Fix: "improved" -> "filtered" in docs/211.

F4 (C). Generated page files edited by hand. Running the generator into my folder and comparing
  (books/tmp/gen_index.html) shows apex/static/index.html differs in 2 places: line 329, the link
  "Compare 24 after costs" to /shadow-24; lines 144-145, a rewritten long paragraph. style.css:287-288
  (.shadow24-link) is not in css.py either. The next generation drops all three. Fix: remove the link with F1, or
  put it in mk.py and css.py. (Lines 144-145: screen auditor.)

F5 (C). Each comparison session leaves data/shadow24*/state/<session>/ (copies of bench.json 115 KB and
  expiry_switch.json 8 KB, empty folders); live_worker.py never removes it; data/shadow24* is not in .gitignore, so
  the owner's commit rule would commit it all. Fix: one .gitignore line `data/shadow24*/state/`.
  NOTE FOR THE COORDINATOR: data/shadow24_9488/ in the REAL data folder (13 sessions, 7.8 MB at 03:44, growing) is
  made by another auditor's job (research/audit213/worker/drive.py, port 9488). It trips the pytest data fence of
  any test running meanwhile (it did for my fade test). Delete it when that job ends.

F6 (C). research/audits/doc210/display.py:171 `.kicker{font-size:11px` : text under 12 px on the /shadow-24 page.
  Fix: `font-size:11px` -> `font-size:12px`.

F7 (C). research/loss30/agents/09_work/check26.py and check26.txt (26 Dec 10:34): the .txt is empty and rules.csv
  was not touched (25 Dec 05:14), so the run never finished. Leftover, read by nothing.

## Rules check (parity): ALL MATCH
`py -3.13 research/summit16dec/parity.py`, APEX_PORT=9482, once, 03:06-03:07 IST. Last lines verbatim:
```
volatility readings compared: 307 largest difference 0.000493 | one side missing: 0 | rules skipped for want of a reading: {'quiet_start': 3}
ALL MATCH 39 s
```
conductor_summit MATCH (48 lost / 197 trades), conductor_alpha MATCH (88 lost / 245). Full text: books/parity_run.out.
The 2 files modified since Saturday are parity.py's OWN OUTPUTS, parity.json (26 Dec 10:39:10) and ranges/ranges.json
(26 Dec 10:38:53). parity.py and its inputs research/best15dec/{akit,bkit,rebuild3,summit}.py equal git HEAD (empty
diff); summit38.json (the reference trades, untracked) is dated 15 Dec 20:13. parity.json before and after my run
differs only in "secs" (25 -> 39); ranges.json is byte-identical. The check means what it meant before.
Old limit, not ChatGPT's: it covers the Summit and Alpha rule sets, not the live pair.

## Answers to the questions
1. The two books: only `json.load(open(...))` -> `with open(...) as stream: json.load(stream)` in `_prior()`
   (c20_8x.py:38-39) and `day_sigma()` (fade.py:37-38). +4 -2 lines. Closes a file; no rule, no number.
   The "isolated shadow book changes" of docs/210 are not in these files: they are 24 private paper variants in
   research/audits/doc210/, run in the companion process.
2. Isolated: yes by rule. Nothing ChatGPT changed can alter a signal, pool row, refusal or fill of the live pair or
   of conductor_y23 / pf / p4 / pp / pl. By time only: F1.
3. Hindsight: production books, no (none changed after the replays). The 24 variants, YES (F3). The early-period
   figures also come from a research copy with backdated switches (docs/203 line 9; c20_9x gate "2026-11-21" ->
   "2026-10-17" in data/replay/batch/doc20x/code only). Production c20_9x.py equals git HEAD.
4. Nightly counters and scorecard: still right; code and inputs unchanged; both counters run.
5. New today against 24 Dec: (a) the four live fixes, on from today by the owner's word; (b) conductor_pl, the
   "pair, not late" shadow account (owner 24 Dec, "Build the shadow"), first session; (c) ChatGPT's 24 private
   variants and 24 controls in the companion process, paper only, not asked for (F1); (d) thread priority +2 for the
   engine loop and feed reader (host_perf.py; opt-out APEX_THREAD_BOOST=0): launcher auditor.

## Checked and sound (each with a run)
- prove_books_same.py: both files identical to HEAD outside the two functions (syntax trees equal); the two functions
  answer as HEAD's on all 47 days of day_levels.json and 5 odd inputs, and on an unreadable file. "SAME BOOKS".
- The code the weekend replays ran (data/replay/batch/doc205/code/apex, 26 Dec 13:36) against today's apex: the only
  .py files that differ are c20_8x, fade (file handle), c20_9x (backdated in the copy only), engine_main,
  feed_breeze, gateway, host_perf. paper.py, conductor.py, config.py, council/__init__.py, summit*.py: identical.
- engine_main.py against that copy: only the Shadow 24 lines (889-895, 1359, 2925, 4215, 4253-4260) and main().
- prove_hook_readonly.py: 170 real books and 16 real pool accounts fingerprinted before and after each send, in
  flat, pending, owned, holding and closed states: "engine things changed by the send: none". "READ-ONLY: yes".
- fault_names.py: every name given to Engine._safe/_fault is text, so the new `name.startswith` cannot raise.
- e2e_worker.py: the REAL companion, fed 60 frames, wrote 3 files, all under the root it was given; nothing in
  data/paper, learning, logs, conductor or the project's top folder. Private accounts write no journals (log_dir="").
- live_pair.py: today's code builds the live account as PairConductor, pool ['apex_edge', 'spot_orb45'] in that
  order, no refusal rules, Rs 1,00,000, paper only. Shadows y23, pf, p4, pp, pl and the three trials as before.
- new_books.py: today's registry = the 24 Dec record + conductor_pl. None of the 24 profiles is a pair source.
- Shared data: no file under data/ (outside replay, ticks, shadow24_9488) is newer than Sat 10:20. state.json,
  bench.json, day_levels.json, instruments.json: 24 Dec. apex/rules/pool.json: 2 Dec.
- research/shadow30/track.py and research/loss30/count_checks.py: unchanged since 25 Dec, both run (0 counted from
  28 Dec; track.py reads 23-24 Dec correctly). apex/conductor/scorecard.py unchanged since 25 Dec.
- Tests, port 9482: tests/test_pair_24dec.py 34 passed; tests/test_fade_14nov.py 13 passed (its one teardown error is
  the fence seeing the other auditor's data/shadow24_9488 files); ChatGPT's test_live_session 14, test_isolated 10,
  test_rules 7, test_policy_parity 1 passed; check_evidence reconciles 24 + 5 rows.
- Both Pythons (py -3.13 and .venv) load the bridge; the switch reads ON when unset.

## Not checked
- A live session with the comparison on: handoff time and companion load at the open, controls at real fills.
- Whether thread priority +2 (engine, feed reader) and the feed_breeze.py read-loop wrapper change fills.
- ChatGPT's verify, check_bridge, check_page, benchmark and the other doc210 tests: not run.
- The figures of docs/205-209: not reproduced (no replay allowed).
- The companion's write retry (live_worker.py:32-42, 6 tries of 15 ms) against a file lock: not provoked.
- The four live fixes themselves (built 24-25 Dec, not ChatGPT's): only that they switch on today.
