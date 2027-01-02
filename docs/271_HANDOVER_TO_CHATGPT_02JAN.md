# 271 · Handover to ChatGPT, 2 January 2027

Claude audited Docs 249–269 as [Doc 270](270_CLAUDE_AUDIT_PROMPT_01_02JAN.md) asked. The result was given to the owner in chat, so this document carries it in full. Two of the faults found are now fixed. The prompt to continue from is [Doc 272](272_CHATGPT_CONTINUE_PROMPT_02JAN.md).

## 1 · Where things stand

- The trading engine has not changed since commit `19acc0ff` (1 January). `apex/engine`, `apex/quant`, `apex/predict`, `config.py`, `greeks.py` and `engine_main.py` match it. The one hashed rule file that changed is `apex/conductor/rounds.py`.
- Nothing written since 1 January has run in a live session. The next session is Monday 4 January 2027.
- The live paper account still runs Pullback first and Opening range second. The owner has said to keep both: "Do not drop anything."
- No profit gain has been shown by any change in Docs 249–269, including the two fixes below.
- Live record of the pair: 13 losses in 26 trades over six days, +₹52,295.84. Without its best three trades it is −₹12,560.04. On 471 earlier sessions it made no profit after costs.

## 2 · Fixed after the audit

### 2.1 Observer stopped while still starting

- **Fault:** the 256 KB pipe added in Docs 258–269 is larger than one live update (about 143 KB). The first update was accepted before Node had read anything. `_write_limit()` then dropped from 45 to 8 seconds, so the second update could get a slow-starting worker stopped. Ten real starts on 28 and 30 December took 9.6 to 37.6 seconds.
- **Fix:** [evidence_recorder.py](../apex/evidence_recorder.py) now counts `accepted_bytes`. The 8-second limit applies only after more bytes have gone in than `PIPE_BYTES` can hold, which proves the worker has read. A worker that never reads is still stopped at 45 seconds.
- **Test:** `tests/test_start_limit271.py`. It includes a real child process that reads late, with both limits shortened. All three cases failed before the fix and pass now.
- **Tests adjusted:** `test_send263.py`, `test171_ipc.py`, `test_ops169.py` and `test_mend_python_25dec.py` set `sent` by hand to mean "the worker has read". They now set `accepted_bytes` too. Their expected limits are unchanged.
- **Not proven:** the stop was never seen in a live session. It was found by reading the code and the start times.

### 2.2 Entry trial cancelled by the normal close

- **Fault:** at 15:30 the phase changes from `CTS` to `CAS-ENTRY`. [entry253.js](../apex/static/entry253.js) recorded that as `fbBreak`, and `evolution_studies.py` would then mark the whole 30-signal trial "Inconclusive".
- **Fix:** moving into `CAS-ENTRY`, `CAS-MATCH` or `POST` on a healthy, unbroken feed now ends the study's day without a break. Anything still open is recorded as `unknown`, never given a price.
- **Still recorded as a break:** a lost update, a pause over 4.5 seconds, a changed stream or a dead feed at that moment, and any loss of feed during trading hours.
- **Tests:** seven end-of-day cases in `tests/entry253.cjs`, and the auction step added to `tests/session253.cjs`.
- **Left as it was:** a real gap after 15:30 still raises `finish.broken` in `studies253.js`, which makes the day unclean. Whether it should is an owner decision (section 4).

### 2.3 Line endings in app.js

`apex/static/app.js` had been saved with LF endings at 00:46 on 2 January. Two existing tests require CRLF and were failing: `test_live187_panel.py` and `test_ui_layout.py`. The endings are restored and the text is identical. Doc 269's 589 passes came from part of the suite, so they did not show this.

### 2.4 Test list corrected

- `tests/test_page_scripts.py` runs every `.cjs` file in `tests`. It was also running 52 benchmark and comparison tools from Docs 258–269, which stop at once without their arguments. They are now named in `NEEDS_ARGUMENTS` and are run by hand, as their documents describe. Add any new tool of that kind to the list.
- Five browser tests are skipped, with a reason, when `playwright` cannot be found. Set `NODE_PATH` and `UI_CHROME` as in Doc 232 to run them.
- `tests/sample240.cjs` expected 6 or 12 calls to `required`. The 2 January speed work no longer uses that function, so the count is 0. Old and new code give the same outputs on all 100 samples. The test now treats 6 and 12 as the most allowed.

### 2.5 Effects to know about

- The observer build is now `94f923bb`, and its prepared start-up image was rebuilt and checked. Any further edit to the observer's files makes that image out of date. Rebuild it with `py -3.13 -B -m apex.observer_prepare`.
- The study method ID changed with `entry253.js`. No trial had started, so no progress was lost.
- `research/audits/verify269.py` and the Doc 269 manifests describe the code before these fixes. A source mismatch on `entry253.js`, `evidence_recorder.py`, `app.js` or the changed tests is expected. Do not rewrite the old evidence to make it match.

Test results for the final code are in section 7.

## 3 · Open faults, in the order to fix them

"Read" means found by reading the code. "Run" means reproduced.

| # | Grade | Where | Fault | Basis |
|---|---|---|---|---|
| 1 | High | `session_evidence.cjs`, `open254` (line 506) | Any observer restart after 09:15 loses the day for Evolution | Read |
| 2 | Medium | `evolution_round.py`, lines 459–460 | The round's rule version is set before the day is checked as usable | Read, and seen in `latest.json` |
| 3 | Medium | `learning254.js`, line 460 | The 180-second wait is per contract, so one move can count once per strike | Read |
| 4 | Medium | `count_leads.py`, lines 68 and 76 | If any of the first 30 trades has no price, the lead says "NOT SETTLED YET" for ever | Read |
| 5 | Medium, suspected | `session_evidence.cjs`, lines 19–20 | The new file identity check has no fallback; on another PC the snapshot might never save | Read |
| 6 | Medium | Direct 5 Hz stream | Slower in all four sequential pairs, cause unknown | Recalculated |
| 7 | Low | `insight-research.js`, `tickExit` | The fast path accepts 3 s, the card 6 s, so the label can flicker to LAST BID | Read |
| 8 | Low | `accounts254.js`, line 94 | Rounds before comparing with cash, so a fundable buy can be refused | Run |
| 9 | Low | `tests/*269.cjs` | Without a control folder, `books269`, `flow269`, `research269` and `stocks269` pass without comparing old and new code; `levels269` cannot run | Run |
| 10 | Low | `verify269.py` | Raw timing files are not sealed by a hash | Read |
| 11 | Low | `supplement268.py`, `method()` | The method fingerprint leaves out `session_evidence.cjs` | Read |
| 12 | Low, display only | `data/learning/premium_prob.json` | In one band the live panel's "falls 10%" chance reads 31.7% when 27.5% happened (1,592 cases) | Run: one test fails |

**1. Restart loses the day**
- This rule, with the 3-minute gap rule, would reject 4 of the 6 recorded days. If four days in six were clean, the chance of 15 clean days in 20 is about 30%.
- Repair: write a `resumed` record, mark open items interrupted, carry each account's saved cash forward and show the lost span.
- Test: restart mid-session with one open item. The day must continue, the item must be `unknown`, and no fill may be invented.
- Whether such a day counts as clean is the owner's decision.

**2. Round baseline**
- On 29 December the day was rejected for a 631.5-second gap, yet it fixed the baseline. The next days were then rejected for "different rules".
- `interrupted_after` in `rounds.py` repairs Round 1 only.
- Repair: take the baseline from the first day on which the lead account is valid and covered.
- Test: day 1 has rules A and a gap; days 2–20 have rules B. Expect 19 eligible days.

**3. Repeated strikes**
- Doc 257 says several strikes cannot multiply one decision. They can, a few seconds apart.
- Repair: one wait per side and expiry, in both `learning254.js` and the reader at `evolution_learning.py:225`.
- Test: four strikes qualifying five seconds apart give one idea.

**4. Leads that never settle**
- This is Claude's own code from 1 January, later edited by Codex.
- Repair: when the first 30 are full but some have no price, say "INCONCLUSIVE: cohort full, k missing".

**6. The speed result to keep open**
- P99 (the slowest 1%) at 5 Hz went from 11.25 to 16.29 ms and from 13.35 to 19.70 ms. All four matched pairs were slower; combined, 12.06 to 19.08 ms.
- It vanished when old and new ran side by side (14.54 to 13.23 ms). Drift in the laptop's speed is possible but not proven.

**8. Cash boundary**
- With ₹13,061.97 and an offer of ₹100.25, 130 units cost ₹13,061.970281. The real paper account buys 65, correctly.
- `accounts254.js:94` rounds first, believes 130 would fit, and buys nothing. `tests/books269.cjs:62` expects that wrong result.
- Repair: use the same unrounded rule as `affordable`, and correct the test. Real account trades are not affected.

**12. Chance of a 10% fall**
- `tests/test_revprob_7dec.py` allows a 4-point error and this band is 4.17 points out. The file was refitted on 1 January; the fitting code has not changed since `19acc0ff`. The other 11 bands with enough cases pass.
- It overstates the risk slightly on the screen and does not affect any trade.
- Do not loosen the test or tune the model to pass it. See whether it persists after the next nightly fits.

## 4 · Decisions only the owner can make

Do not choose these silently. Put them to the owner in plain words, with a recommendation.

1. **Does observer delay count against a candidate?** `_harm` in `challenge254.py` (called at line 613) checks accounts B, C and D against both real account A and its delayed copy A0. If the delay misses one of A's +20% winners, all three fail. At about 13 such winners a block and a 10% miss rate, that happens about 75% of the time. Claude's recommendation: compare harm with A0, and net profit with A.
2. **Is the 8-date full-depth gate reachable?** If a rule changes a full-depth trade on 27% of days, the chance of 8 dates in 20 is about 15%. Claude's recommendation: show the expected count beside the gate, and do not loosen it after results are seen.
3. **Does one interruption void a day or the whole 30-signal trial?** Today it voids the whole trial. The same question covers a gap after 15:30.
4. **How are trades with no price treated?** This affects open fault 4.
5. **Do the ten per-book trials need a luck test?** In a rough simulation with no real edge, about 18% of runs had at least one of the ten books pass two blocks.

Questions 1, 2, 3 and 5 are best settled before the first counted session. Changing them after results are visible weakens the test.

## 5 · What the audit confirmed

- **Doc 268 arithmetic:** P99 30.9602 to 34.5609 ms is exact (rank 2,198 of 2,220). Randomly swapping the labels gives a gap that large about 60% of the time, so it does not show slower code.
- **Other timing gains and losses:** the Doc 269 figures match the raw files. No alternating group differs from noise. Identical code compared with itself moved from 35.73 to 42.64 ms.
- **The six latest files:** generated inputs gave the same results before and after, apart from the declared handling of malformed input.
- **LIVE card:** no way was found for it to carry over the previous trade, show a partial sale as full, or be overwritten by older data.
- **Doc 256 items fixed, by reading:** D3, D5, D6, D7, D8, D13–D17, D19–D22.
- **Doc 256 items partly fixed:** D1, D2, D4, D9, D10, D11, D12, D18. None was withdrawn.
- **Claims 1–18 in Docs 249–251:** 1–10 and 13–15 correct, except that lot and price differences in 3 were not rechecked; 10 and 14 described real faults, now repaired in code but not rerun. 16 is unproven. 17's totals are correct. 11, 12 and 18 were not checked.

**The speed tests do not represent a live session.** On 1 January in market hours, on the older build, 66.5% of updates took at least 40 ms, 7.5% took at least 200 ms and the worst took 4.9 seconds. Test medians were 2 to 8 ms. The figures are in the observer's `worker.log`. More laptop benchmarks will not answer the live question.

## 6 · Rules that bind any further work

**Trading**
- Keep both live books, all-in sizing, current entries, exits, hours and capital. Change what the live account trades only on the owner's word.
- No time-of-day barriers, no position sizing, and no automatic promotion of a research rule.
- The owner's first priority is the least number of losses, then steady daily profit. Report losing counts first and lead with the live record.

**Running things**
- Never place real orders, type credentials or open the `secrets` folder.
- Do not start, stop or restart the live engine, feed or gateway.
- No historical replays without the owner's yes. No heavy jobs from 09:15 to 15:45 on trading days.
- Use `py -3.13`. Give each test run its own `APEX_PORT`, and keep the `conftest.py` fence.
- Never advise unplugging the laptop's charger.

**Code**
- From 4 January a block needs 20 sessions on one rule version. Edits to the observer's study files or to the trading mark can end a block. Make necessary fixes before the first session, then freeze.
- Any change to the files hashed into the trading mark flags the day. These are `config.py`, `engine_main.py`, `greeks.py`, `rounds.py`, `register.json`, `pool.json`, `params.json`, `reenter_v1.json`, and every Python file in `engine`, `quant` and `predict`.
- After touching `summit.py`, `paper.py`, `conductor.py` or `engine_main.py`, the parity check must say ALL MATCH.
- `app.js` and `index.html` keep CRLF endings.
- Run `graphify update .` after code changes.

**Git**
- Work is committed on `reach-card-28nov` and pushed to both repositories. Commit everything that is not ignored, including the `secrets` folder, without opening it.
- Run `py -3.13 research/audit213/final/big_files.py pack` before `git add -A`.

## 7 · Test results for this code

Run on 2 January, after the fixes. **One test fails: open fault 12.**

| What was run | Result |
|---|---|
| Full Python suite, in three parts | One failure left after the repairs in section 2: `test_revprob_7dec.py` |
| Page tests (187 `.cjs` files), browser tests included | All pass |
| The Python tests that cover the two main fixes (302) | All pass |
| Observer image | Rebuilt for build `94f923bb` and checked |

- The full suite first showed 61 failures. Two came from the line endings, 52 from tools run as tests, five from the missing browser package, one from the stale count and one is fault 12.
- The repaired tests were rerun on their own. The whole suite was not run a second time from start to finish.
- No historical replay was run, and nothing was tested in a live session.

## 8 · Check on Monday 4 January

After the close, in this order:

1. `worker.log`: how many observer starts, how long each took, and any "stopped accepting input" line.
2. `data/evidence/decisions-2027-01-04.jsonl`: no `fbBreak` at 15:30, and a `finish` row at the end.
3. `data/evidence/evolution-2027-01-04.jsonl`: it exists and ends with `finish`.
4. Share of updates over 20, 40 and 200 ms, set beside the 1 January figures above.
5. The nightly `leads_1jan` step ran, and the opportunity recorder wrote results.

If the new pipe causes trouble, the rollback is the original default pipe with the same 45 and 8 second limits.
