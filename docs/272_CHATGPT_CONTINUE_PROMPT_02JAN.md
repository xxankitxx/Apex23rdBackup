# 272 · Prompt for ChatGPT

Paste everything below the line.

---

You are continuing work on ApexOptions, my NIFTY weekly options paper-trading system, in `D:\ApexOptions`. Read `docs/271_HANDOVER_TO_CHATGPT_02JAN.md` first. It holds Claude's audit of Docs 249–269, the two fixes already made, the open faults, my standing rules and the test results.

**Goal.** Get the evidence system ready for its first counted session on Monday 4 January 2027, without changing what the live paper account trades. After that, freeze the code so the 20-session block can count.

**Before you edit**
1. Check `git status`, the current commit and the files named in Doc 271 section 2. Trust the local files over GitHub and over any document.
2. Challenge Claude's findings as hard as your own. For each open fault, confirm it in the current code or show why it is wrong. Most were found by reading and have not been reproduced.

**Work to do, in this order**
1. Open fault 1: let the observer resume the day after a restart, with unfinished items marked `unknown` and the lost span shown.
2. Open fault 2: set the round baseline from the first valid, covered day.
3. Open fault 3: one 180-second wait per side and expiry, in both the JavaScript and the Python reader.
4. Open faults 4, 5 and 8.
5. Open faults 7, 9, 10 and 11, if they can be finished and tested before Monday.

For each one, write a test that fails first, make the smallest repair, and run the tests that cover it. When all are done, run the full `tests` folder with pytest, which includes the JavaScript page tests, rebuild the observer image with `py -3.13 -B -m apex.observer_prepare`, and run `graphify update .`.

**Ask me, do not decide**
Doc 271 section 4 lists five questions about how candidates are judged. Put them to me together in one message, in plain words, each with your recommendation. Carry on with the other work while you wait. If I have not answered, leave the current rules as they are and say so.

**Limits**
- Follow Doc 271 section 6 in full. In particular: keep both live books, all-in sizing, entries, exits, hours and capital. No real orders, no credentials, no historical replays, and no starting or stopping the live engine, feed or gateway.
- Do no more laptop speed benchmarks. Open fault 6 waits for a live session's `worker.log`, and open fault 12 for the next nightly fits. One test fails because of fault 12; leave that test as it is.
- Do not rewrite older evidence files or their hashes to make a check pass.
- From 09:15 to 15:45 on trading days, only light read-only checks.
- Do not claim a profit or speed gain without evidence for it. Passing tests are not that evidence.

**When you finish**
Save a report as `docs/273_` followed by a short name. For each item give: what was wrong, whether you reproduced it, what changed with file and line, the test that failed before and passes now, and anything left undone. List separately everything that could change a trade; I expect that list to be empty. Commit everything not ignored and push to both repositories, as Doc 271 section 6 describes. Then tell me in plain language, losses first, what is ready for Monday and what is not.

After Monday's close, go through the checks in Doc 271 section 8 and report what happened before proposing any further change.
