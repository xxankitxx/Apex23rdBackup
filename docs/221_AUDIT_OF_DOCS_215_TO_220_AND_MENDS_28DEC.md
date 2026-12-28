# 221 · Audit of docs 215 to 220 and the mends · 28 December 2026, evening

Written by Claude for the owner. It covers everything ChatGPT changed between the morning push (ApexOptionsLatest `37892c9b`) and the end of Monday 28 December: about 5,300 lines in 55 files. No replay was run. Nothing was committed or pushed. The engine, feed and gateway were not started or restarted.

## 1. What is not proven, first

1. **Tomorrow is the first live session for three things.** The new Shadow 24 sender and worker (today's engine started at 08:13, before those files were rewritten, so it ran the old sender all day), the S/R extremes paper book, and the S/R rank tables on the observer's side. Each passed its tests; none has been seen live.
2. **Today was the slowest engine session of the last nine.** Middle pass time 66 ms against 34 ms on 23 and 24 December; 3,368 passes took over 300 ms. The comparison's sender accounts for about a twentieth of the difference. The rest is other load on the laptop in the slow stretches (the processor was 91 % busy with 25 jobs queued, against 58 % and 1 on 24 December). Which program caused it cannot be told from the records. It was also the first day of the raised thread level and of the comparison's worker.
3. **The session observer was restarted about 11 times** by the gateway after blocked writes. Same cause: an overloaded machine.
4. **`tests/live_ui219.cjs` cannot run here.** It needs Playwright, which is not installed. I did not install it.
5. **The page was not looked at in a browser with live data.** Tonight's page mends are proven by the page tests only. One change to the card's layout (empty lines keep their place) was not measured on a screen.
6. **Shadow 24 and the raised thread level are ON for live starts.** My morning mend made both opt-in. At about 08:12 ChatGPT changed the launcher to switch both on, with the note "Owner requested both on 28 Dec after Doc 214". I have left that as the owner's choice. `APEX_SHADOW24=0` and `APEX_THREAD_BOOST=0` still switch them off.

## 2. What ChatGPT left failing

The full suite on ChatGPT's code, before any mend: 6 of 267 Python test files and 5 of 73 page tests failed. Docs 219 and 220 do not say so.

| Test | Why it failed | What was done |
|---|---|---|
| `test_install`, `test_ops169` | the launcher now requires `sr-paper.js`; the tests' lists were old | lists updated |
| `test_header_atm` | pinned a line of page code that was rewritten | pin updated to the new line |
| `test_v2_upgrades_26nov` | the instrument reload now calls the header strip's writer, which the test's cut-out of the page did not have | test given the writer |
| `test_sidewatch_16dec` | a timing limit missed under load | passes alone |
| `giveback_195` (3 cases) | the test's hook into the page no longer matched; after a sale the sold trade's best and giveback were no longer shown anywhere | hook fixed; best and giveback now stand on the receipt line |
| `mend_25dec` (7), `mend_page_25dec` (2) | the card now returns to the market at once after a sale (the owner's request, docs/218 UI-02), and "SELLS AT" became "TRIGGER" | tests brought in line; the sold trade's per cent, which had vanished, now stands in the LAST TRADE box |
| `mend_score2_25dec` (1) | the new S/R section had the same name as an older card in the Panels list | section renamed "Support & resistance · ranked scores" |
| `live_ui219` | needs Playwright | not run |

## 3. Faults found and mended

**The page**

| # | Fault | Mend |
|---|---|---|
| 1 | A correction of the laptop clock of more than about a second froze the page: 0 of 600 frames drawn. | The page now recognises a steady offset within 3 seconds and carries on (570 of 600 drawn). |
| 2 | A reload of the instrument list blanked the header's strike and expiry. | They stay. |
| 3 | The held trade's big money figure went to a dash every six seconds (606 times in today's 63 minutes held), because bids over 3 seconds old were refused while healthy bids are 3 to 5 seconds old. | Limit is 6 seconds; the tenths-of-a-second counter beside it is gone. |
| 4 | The figure could be green from bids 2.5 seconds old while the trade was losing. | It is never more than the price now would leave after the charge of selling. |
| 5 | A price two minutes old was no longer marked OLD in the money box. | Marked again. |
| 6 | "All gains gone" was shown for a best that never paid its costs. | Nothing is shown for such a trade. |
| 7 | The win chance blinked to "unavailable" for half a second at the 60th second, and whenever the quote was over 4 seconds old. | Both removed. |
| 8 | The card changed height each time a reading passed 3 seconds of age. | Empty lines keep their place. Not measured on a screen. |
| 9 | An 11 px badge; a raw book code in the ledger; "Engine snapshot". | 12 px; full book name; "Last known". |
| 10 | Today's page was edited by hand. The page generator would have wiped all of it on the next build. | The eight changes are in `research/ui30/build/B6_work/mk.py`; the generated page equals the installed one byte for byte. |
| 11 | `quotes.css` and `trade-history.css` were not in the launcher's list of required files. | Added. |

**S/R rank tables**

| # | Fault | Mend |
|---|---|---|
| 12 | All ten ranks in doc 220 were start-up readings: taken within 80 seconds of an observer start, on 1 to 19 % of the evidence. | A reading on under a fifth of the evidence is not ranked. Today's ranks would have been +49.21 to +45.29 and −43.86 to −43.22. |
| 13 | An open tab kept old ranks if the observer lost its own. | The tab follows the observer. |
| 14 | Ranks from an observer that had stopped were shown as current. | Marked "Observer · last update HH:MM:SS" after 5 seconds. |
| 15 | The header flipped between two sources on a tie. | One source. |

**S/R extremes paper book**

| # | Fault | Mend |
|---|---|---|
| 16 | With the book on, the close added a row to the day's record and replaced the closing analysis. | Restored; the book's end stands in its own journal. |
| 17 | Until five scores stood on a side, any reading armed a watch and could buy, even +0.02. | Nothing arms until five stand, and then only a reading that beats at least one of them. |
| 18 | Only the first warning of the day was shown. | The newest three distinct warnings. |
| 19 | A failed write at the close was not shown. | It is carried to the next write. |
| 20 | No way to leave the book out; a bad setting could stop the whole observer. | `APEX_SR_PAPER_ON=0` leaves it out; a bad setting is ignored. |

**Shadow 24**

| # | Fault | Mend |
|---|---|---|
| 21 | A fault in the hand-off dropped the comparison silently; its page went on saying "Tracking". | The worker is told. Rules check after the edit: ALL MATCH. |
| 22 | One locked read of a small file ended the worker for the day. | A locked read is not a new session. |

Sound as found: the commentary and voice changes, the engine's two extra fields on closed trades, the gateway's clock answer, the ledger arithmetic, the paper book's isolation and accounting (to the paisa; it cannot reach the engine, orders or the account's data), the score rules (unchanged since the morning), and the comparison's sender (bytes identical to the frozen sender over 4,896 encodes).

## 4. Found and not changed: the owner's decisions

1. **One burst fills several rank slots.** A few seconds of one move can take three of the five places. A rule is needed (for example one place per minute).
2. **The paper book leaves a position it could not sell out of the day's balance.**
3. **One damaged line in the paper book's journal switches it off for the day.** Safe, but it loses the day.
4. **The paper book borrows the Pullback book's stop, target and holding time.** Doc 220 does not say whether that was meant.
5. **The card jumps about 140 px at every buy and sale**, because four boxes exist only while a trade is held. Either they stay in every state or the jump stays.
6. **The first screen holds 255 words against 96 this morning**; the header is 131 px against 77; the nine tiles now start below the first screen on this laptop. The S/R section between them is the owner's own request.
7. **Wording still in developer language:** "Awaiting contract", "Engine samples", "Browser observations", the four-sentence "Observed premium" note, the raw engine reason under Details, "Awaiting observer".
8. **A restart of the engine after about 412 closed shadow trades cannot restart the comparison** (the hand-off's slot is too small). Not reachable on a normal day; left alone the night before its first live run.
9. Small and left: the S/R day high/low compares unrounded with rounded values; "Gaps recorded" stays lit all day; the print-peak figure mixes exchange time with the laptop clock (display only).
10. Still open from before: Saturday's three score changes and the grade word's holding rule.

## 5. Proof

| Check | Result |
|---|---|
| Full Python suite, 8 parts, after the last mend | 265 of 266 files passed, 2,576 checks; the one failure is the Playwright page test |
| Every page test | 73 of 74 passed; the one failure is `live_ui219.cjs` (Playwright not installed) |
| Shadow 24's own tests | 93 passed; `check_bridge` and `check_priority` exit 0 |
| Rules check (`research/summit16dec/parity.py`) after the engine edit | ALL MATCH |
| New test for tonight's mends (`tests/mends_28dec_evening.cjs`) | 5 passed |
| Generated page against the installed page | identical |
| Line endings and syntax of every edited file | kept; clean |
| Nightly jobs of 28 December | ok |

## 6. Files changed tonight

Page: `apex/static/app.js`, `live-card.js`, `live-card.css`, `quotes.css`, `index.html`, `sr-history.js`, `sr-paper.js`, `insights.js`. Observer and launcher: `apex/session_evidence.cjs`, `apex/evidence_recorder.py`, `run_apex.py`. Engine: `apex/engine_main.py` (four lines in the comparison's error path). Comparison: `research/audits/doc210/live_worker.py`. Generator: `research/ui30/build/B6_work/mk.py`. Tests: 13 updated, 1 new.

Checkers' proof scripts are in the session's scratch folder and are not part of the repository.

## 7. Added later the same evening, on the owner's word

**The live account's record in three lines, above the card.** Last session, the running record since 24 December, and whether it is proven yet. It reads the nightly scorecard through a new gateway answer (`/api/record`); the engine is not asked. Files: `apex/static/record-strip.js`, a block in `quotes.css`, `apex/gateway.py`, the page generator, `run_apex.py`'s list of required files. Tests: `tests/record_strip_28dec.cjs`, `tests/test_record_strip_28dec.py`. It appears after the next gateway start; it has not been seen on a screen.

**Committed and pushed.** ApexOptionsLatest and the backup repository (main and reach-card-28nov) hold everything, with four files left out of the backup because GitHub refuses files over 100 MB: `graphify-out/graph.json` (the new build), `graphify-out/2026-12-26/graph.json`, `graphify-out/2026-12-28/graph.json` and `data/evidence/2026-12-28.jsonl`.
