# 186 · Independent audit of Doc 185: what holds, what regressed, what is still wrong

**23 December 2026 IST · ApexOptions · Claude's audit of ChatGPT's Doc 185 pass, and of Claude's own Doc 184 pass**

Read with [Doc 183](183_INDEPENDENT_REVIEW_OF_DOC182_AND_HANDOVER_TO_CLAUDE_23DEC.md), [Doc 184](184_RESPONSE_TO_DOC183_FINDINGS_FIXES_AND_EVIDENCE_23DEC.md) and [Doc 185](185_INDEPENDENT_AUDIT_OF_DOC184_FIXES_AND_HANDOVER_TO_CLAUDE_23DEC.md).

## 1. For the owner, in plain words

**This was an audit. No trading code, page code or test was changed.** The only things added are this document and a folder of evidence scripts, [research/audit186](../research/audit186). No replay, no tape, no parity run, no engine, no gateway, no browser, no commit.

**Live record first.** Nothing in Docs 182 to 186 has been seen in a live session. None of it changes an order, a quantity, capital or a rule. Nothing here is evidence of more profit, more trades or fewer losers. The live record stands where it stood.

**Verdict on ChatGPT's Doc 185.**

1. **Its arithmetic is right.** Every rupee figure in its worked example re-derives from the engine's own code: account loss ₹1,576.25, rule gain ₹5,850, open loss ₹1,205.09, the ₹7,426.25 difference and its three parts.
2. **Most of its code corrections are real.** Its criticisms of my Doc 184 work are largely correct, and some were worse than it said (section 7).
3. **It changed no trading behaviour.** Four separate checks found no new field that feeds a rule, a size, an order or capital.
4. **Its tests pass, and so does the whole suite, which it did not run.** I ran it: 1,531 passed, none failed.
5. **It introduced four defects of its own** and overstated nine claims (sections 3 and 5).

**What can still mislead you on the screen tomorrow.** These are the items that matter most to a person watching the page:

| # | What you would see | Truth | Whose |
|---|---|---|---|
| 1 | Open account line in green, "+₹2,695", one tick before a loss of ₹1,576.25 is booked | The open position is valued at the last traded price, not at what the full quantity can be sold for | Mine (184), kept by 185 |
| 2 | Status tag "IN PROFIT (+23.7%)" or "POSITIVE", "Open gain" | That is the rule price. The account line beside it can be negative | Older code; 185 said it was fixed, only one of two tags was |
| 3 | "profit lock from +0%" on every Pullback-plan trade | There is no profit lock on those trades | Mine (182, 184); 185 missed it |
| 4 | Voice card: "I sold at 103.00 (+6.2 %)", and "+2.1 % now" while holding | The account sold near 98.83 and lost ₹1,576.25; while holding it was at −1.16 % | Older sentences; I called the card done in 184 after fixing only its day line; 185 missed it |
| 5 | "Exit decision: no reading · publication break" on a quiet contract | The page did have a reading 0.2 s before the decision | ChatGPT (185), a regression |
| 6 | After a mid-day code fix and restart: earlier trades' entry grades gone, "Observer launches 1" | The evidence journal for the day was thrown away | ChatGPT (185) |
| 7 | "Flatten by 15:00" as the only clock on a premium-plan trade | A 30-minute holding limit fires first | Mine (184); publisher omission is older |
| 8 | Forecast Lab: "the account fills at the last price" | False since 23 Dec. The account buys through the asks and sells through the bids | Older text; both passes edited around it |
| 9 | Two score rows (AVWAP and stocks) jump together by 21 to 24 points of 100 within 5 seconds of a 20-point index move | It is one move read twice, not two confirmations | Older design; stock scale mine (182) |

**Counts.** 46 findings: 0 critical, 0 high, 15 medium, 25 low, 6 notes. By author: 15 from ChatGPT's 185 pass, 11 mine (182 or 184), 10 older code, 10 shared, not attributable or design notes. Nine of ChatGPT's statements are overstated (section 8).

**Nothing is fixed.** Doc 185 section 9 asked for a read-only challenge and you asked for findings. Each finding has a narrow correction, and 8 of them were tried on scratch copies with the existing tests still passing. They are ready to apply if you say so.

## 2. What was done and how to reproduce it

| Step | Result |
|---|---|
| Read Docs 183, 184, 185 in full | Done |
| Fingerprints of all 21 files in 185 §8 | All match "Revised". Docs 183 and 184 hashes match |
| Files changed after my last pass (03:22) that 185 does not list | None |
| Line endings (`app.js`, `index.html`, `commentary.js`, `engine_main.py`) | CRLF intact, no mixed endings |
| Full Python suite, own port 8960, 03:59–04:07 | **1,531 passed, 0 failed**, 8 skipped, 2 expected failures, 2 unexpected passes, 498 s |
| All 26 `tests/*.cjs`, each exit code checked | All 0 |
| Nine `research/design157/live_*.cjs` | All 0. `live_ui.cjs` fails: Playwright is not installed (as before) |
| `node --check` on every static script, `py_compile` on the three edited Python files | Clean |
| Four independent audits (money; timing and journal; book comparison and paragraph; scoring) | 40 findings, sections 3.1 to 3.4 |
| Two follow-up runs through the real engine code and the real page modules (voice card, publisher, session boundary; one price shock across six factors) | 6 more findings, 2 earlier ones confirmed by run, section 3.5 |
| Lead re-run of the key counterexamples | All reproduce (output quoted below) |

My last run before 185 was 1,518 passed. The 13 more are ChatGPT's new Python tests plus timing tests that pass or fail with machine load. I checked: the one extra expected failure is a wall-clock budget test (`test_c5_cmt_basket`), which failed only while four auditors were loading the machine.

**Reproduce.** From `D:\ApexOptions`, each script reads the working tree and writes nothing:

```powershell
node research/audit186/A/probe_hud.cjs
```

```powershell
node research/audit186/B/e5.cjs
```

```powershell
node research/audit186/B/e2.cjs
```

```powershell
node research/audit186/C/para.cjs
```

```powershell
py -3.13 -B research/audit186/D/clockback.py
```

Other scripts are named in each finding. Observer cases run as `node obs.cjs o2.js` from `research/audit186/B`. Python money cases: `py -3.13 -B -m pytest -p tests.conftest research/audit186/A/test_a_money.py -q -p no:cacheprovider` with `APEX_PORT` set to a free port.

**A limit that affects attribution.** ChatGPT did not archive the files it received. Only `insight-model.js` (hash 77a6aaf62ab1) and `tests/challenge171.cjs` survive as received copies; they are in [research/audit186/ref](../research/audit186/ref) and `B/model_received_184.js`. For other files, "whose change" rests on Doc 185's own description, code comments and my session history. Where I could not tell, the table says so.

## 3. Findings

Severity: **M** medium, **L** low, **N** note. "Tried" means the correction was applied to a scratch copy and the existing tests still passed. IDs keep the auditor letter so they match the script names.

### 3.1 Money (183 C-02; 185 §3; §9 item 1)

| ID | Sev | Whose | Where | Counterexample → shown / should be | Correction | Test that fails first |
|---|---|---|---|---|---|---|
| A1 | M | Mine (184), reworked and kept by 185 | `app.js` `livePos` ~1498–1525, `own = ltp*qty − debit` | Worked example one tick before its close: last print 103, bids 99/98.5. Shows `Account +₹2,695` green, Equity ₹1,02,695. Next frame books −₹1,576.25. Gap ₹4,271.16 = 4,062.50 bid depth + 208.66 sale charge; only the charge is disclosed | Mark a true-fill position at the published bid when fresh, else keep the last price and add "valued at the last price, not the bid" | `probe_hud.cjs` A2 |
| A2 | M | Older; 185 claims fixed | `app.js` `getClientLiveStatus` 797–843 | Source 97, account paid 102, last 101.5: tag `POSITIVE (+4.6%)`, "Open gain +4.6%", beside `Account −₹556` | Prefix "RULE · " and say "Rule-price gain" when the position is a true fill, or compute from the account debit | A1 |
| A3 | L–M | Mine (184 judgment call), disclosed by 185 | `app.js` 1506–1516 | Last 99: band green, big figure `+₹1,950`, tag `RULE GAIN ▲`, account −₹1,205 in small text | Owner's choice: colour the band by the account mark when known | A3 |
| A4 | M | Older sentences; my 184 pass fixed only `_day` and called the card done | `engine/voice.py` 866, 975, 651, 560 | Worked close: "I sold at 103.00 (+6.2 %)". Held: "+x % now" on rule entry. "My floor is above my entry: this trade can no longer lose much" tests the rule entry 97, not the 100.17 paid | Write "Rule exit 103.00 (+6.2 % at rule prices). Account −₹1,576.25 after charges"; test PROTECTED against `fill_entry` | **Confirmed by run through the real `Voice.view`**, section 3.5 (`E/test_e1_voice.py`) |
| A5 | L–M | Older text; 184 edited the same sentence | `app.js` 3114 and 3169 | "The account fills at the last price, which saves about one spread" | Replace on a true-fill day with "buys through the asks, sells through the bids, and pays charges" | A5 |
| A6 | L | ChatGPT (185) | `paper._account_totals` ~272; `engine_main.account_basis` ~475; `close_trade` `buy_fee or 0.0` | Delete `buy_fee` from an open position: basis says `net_order_book`, not estimated; after close net is −1,508.66 (overstated by 67.59), `incomplete 0`, `reconciled True`. Contradicts 185's "missing fees as unknown" | Add a finite `buy_fee` check to both | `test_a_money.py::test_02` with basis `net_unverified`, `incomplete 1` |
| A7 | L | Not attributable | `app.js` `renderBookRows` ~2128 | Account cash unknown: bar shows `₹5,850` in the gain colour, tagged "rule prices · cash unknown" | Show "—", no colour | A4 |
| A8 | L | Older speaker; 185 made the browser neutral | `engine_main.py` ~3237 | True-fill net exactly 0: engine speaker plays "loss", browser plays neutral. Also `tests/ideas184_accounts.cjs:326` still expects `'loss'` for net ≤ 0 on engine rows, contradicting its own line 311 | Skip or neutral sound at zero; fix the test line | A6 |
| A9 | L | Mine (184 `exitCue`) | `app.js` ~2354 | A RECOVERY adjustment of +₹900 flashes "SOLD IN PROFIT" with the win sound; totals treat it as neither | Return "unknown" for RECOVERY rows | A7 |
| A10 | M | ChatGPT's test; the crash is older | `test_ideas185_account_integrity.py:27` | A closed row missing `pnl_rs`: `Book.stats()` raises, `publish()` calls it unguarded, so the dashboard stops updating for every book. The test asserts "unverified", a state the owner can never see | State the consequence; make `_stats_totals` tolerant only if the owner wants it | `test_04`. **Confirmed through the real `Engine.publish` and `tick`**, section 3.5 |

**Confirmed in this slice** (`test_a_money.py`, 20 passed; `probe_page.cjs`): the worked example to the paisa; the decomposition; the ₹1,512.64 reference projection being a different sum; every closed surface showing −₹1,576.25 as a loss; a true zero neutral everywhere but the speaker; missing, NaN, infinite, string and boolean money all giving "unknown" (except A6); the two disagreement counters and their exclusions; cache invalidation on a rewritten close; legacy statistics keys equal to the old formula; CSV columns unchanged.

**One older policy fact, by arithmetic only.** The late take's "+3 %" is measured from the rule entry. With rule entry 97 and paid 100.17, a take at bid 99.91 books about −₹526 under the label "take: +3 %". This is the same family as your "Keep as is" decision, so I only record it.

### 3.2 Event chronology and the journal (183 C-01, C-03; 185 §4; §9 items 2, 3)

**The Pressure timing reconstruction is correct.** Traced in `summit_policy.py` 282–313: signal S is set when the opposing turn fires; `exit_trigger_t = S + 1`; `pressure_delay = round(sale − S, 4)`; the sale time is the same step. The page recovers S exactly as `trigger − 1` and uses the delay only as a consistency check (worst residual 0.00005 s, inside tolerance). A Pressure exit that waits 4.9 s for a fill is handled. `e1.cjs`, 11 cases.

| ID | Sev | Whose | Where | Counterexample → shown / should be | Correction | Test |
|---|---|---|---|---|---|---|
| B1 | M | **ChatGPT (185), regression** | `insight-model.js` `stage()` ~583, `decide()` ~529 | Readings at 102, 103, 103.5; publication at 104 carries a stale mark and a pending exit since 103.7. 184: `reading@103.5 age 0.2`. 185: `GAP (publication break before decision)`. This is Doc 183's own acceptance case with a stale mark added, and a pending exit exists precisely because the contract is quiet | Store the time the stream can vouch for on the cut, not a yes/no flag; treat only later events as behind it. **Tried:** S1 reads 103.5, a stale mark before the decision is still a gap, five suites still pass | `e5.cjs` S1 |
| B2 | L | ChatGPT (185) | `interrupt()` ~465, `settle()` ~555 | Sale 104.6, a flat publication at 105 proves continuity, closed row arrives at 125: close becomes a false gap. The note says "publication break" when the cause was a stale mark | Same patch as B1. **Tried** | `e5.cjs` S3 |
| B3 | M | ChatGPT's validation (mine in 184 was weaker) | `mergeStages`/`reconciles()` ~738 | The new consistency check runs only if the record carries a `split`. Delete `split`: net +85 graded "Poorly supported" is accepted; net −85 graded "Well supported" is accepted; such a record replaces an honest gap; `bidQty 999999`, `qty 1`, `clock 99:99:99` accepted. "Schema 185" is written but nothing reads it | Reject split-less stage records (journals are same-day), or at least require the grade to be possible for the net and coverage. **Tried** (minimal form). Validate `qty`, `bidQty`, `source`, `eligible_t` | `e2.cjs` B1, B2, D, F; `o2.js` G2 |
| B4 | M | ChatGPT (185) | `session_evidence.cjs` 68–72 | A held trade with a fill stage, then a source change and observer restart. Before: launches 1, seconds 3, stage `fill`. After: launches 1, seconds 1, stage `first` (lag 40.1), gaps and skips reset to 0. ChatGPT's own new test asserts this wipe as intended | On a build mismatch drop only the analysis; keep journal and health; count build changes | `o2.js` G1 |
| B5 | L | ChatGPT (185 retry) | `session_evidence.cjs` ~159 | Closed row arrives on the last live second with the append denied, three terminal publications follow: the detail log never gets the decision and close | An "owed" flag so a terminal publication still retries. **Tried**, 19/19 | `o3.js` T1 |
| B6 | L | ChatGPT (185) | `mergeStages` ~771 | A recorded pending decision at 102.5, closed with trigger 104.3: after reload the decision is silently dropped, no gap marker. I found no engine path that produces it | Keep it, marked superseded | `e2.cjs` A |
| B7 | L | ChatGPT (185) | `signalTime` fallback | A Pressure row without a coherent delay records the eligibility time as an exact decision, reading 0.8 s after the real signal. Only rows from an engine not restarted with the new field | Label "earliest eligible quote", `exact:false` | `e1.cjs` 4, 5 |
| B8 | N | ChatGPT (185) | `reset()` with no reason | Zeroes the new clock watermark. Not owner-visible: the only caller also changes the key | — | `e4.cjs` W4 |

**Observer persistence, by run** (`o1.js`, `o3.js`): failed append then success retries with the original sequence; a failed rename then a same-second retry does not double-count; a duplicate sequence is dropped; a crash between append and replace leaves a reading and a gap for the same trade in the log (185 admits duplication; a listener must prefer the reading). A second entry at the same strike is not confused with the first: identity is key, entry time, source and trigger time.

**Disk cap.** Measured on an empty fixture: 3,006 bytes per held second, 2,104 flat. Break-even for 128 MiB over a session is 5,965 bytes a second. Live rows carry fuller records; my estimate is 6.5–7.5 KB per held second. **Suspected, not measured:** the cap is reachable only if a position is held for about 80 % of the session. ChatGPT's additions are about 100 bytes a row.

### 3.3 Book comparison and the LIVE paragraph (183 H-01, H-02, H-03; 185 §5; §9 items 4, 5)

| ID | Sev | Whose | Where | Counterexample → shown / should be | Correction | Test |
|---|---|---|---|---|---|---|
| C1 | M | **Mine** (182 and 184); 185 missed it | `insight-model.js` `context()` line 185 | The real publisher sends `lock_pct: 0.0` for a premium-plan trade. Paragraph: "premium stop −10% · premium target +20% · **profit lock from +0%** · flatten by 15:00". `paper._premium_lock_exit` returns nothing when the lock is 0. My own test fixture omitted the field the publisher always sends | `if(valid(p.lock_pct) && p.lock_pct>0)`. **Tried**, six test files pass | `para.cjs`, `publish_shape.py` |
| C2 | M | Mine (wording); publisher omission older | `context()` ~187; `engine_main.py` ~3916 | Premium plan held 1,799 s: no exit. 1,800 s: `TIME (max hold 30 min)`. Paragraph says only "flatten by 15:00". Also absent: Leader's 15-minute stall check, the expiry-day +60 % target, Opening range's −10 % hard stop | Publish a display-only holding limit, or end the list with "other exits of this plan are not published". The first touches an engine file | `maxhold.py` |
| C3 | L | ChatGPT (doc overstated) | `insight-model.js` 168, 180 | "A crossed stop is described as past the stop": true for point stops only. Council stop ₹88, last 86 prints "stop ₹88" | Correct the sentence; a code change needs the stop basis, which is not published | `misc.cjs` |
| C4 | L | ChatGPT (185 guard) | `context()` line 158 | A pending exit whose time fails the new check vanishes from the paragraph while the band on the same page says "exit pending". Needs a malformed publication | Keep the statement, drop only the clock. **Tried** | `misc.cjs`, `fix.cjs` |
| C5 | L | Older publisher | `engine_main.py` flatten fallback | For the first second of every Leader or Breakout trade the paragraph says "flatten by 15:00"; the Council's forced flat is 15:20 | Publish no time until rules exist | `publish_shape.py` |
| C6 | N | — | — | Council values cannot leak into a plan override: confirmed on every shape tried | — | `misc.cjs` |
| C7 | L | ChatGPT's classifier; producer older | `peerView`; `alignment._peer` | (a) Only the account's expiry is checked; a member on next week's contract looks identical. (b) A member already committed to exit reads as a normal position. (c) The roster is hard-coded twice and fixed at five: add a sixth book and the strip says "unavailable". (d) **c20_9y is not in this strip**; a `c20_9y` row is silently ignored. Your standing rule is c20_9y alone beside the account in any system report. The strip shows Leader, which is `ts_c20_9y`, its exit twin | Publish member expiry; one roster table; an explicit c20_9y line if you want the rule to apply here | `roster.cjs` (30 hand-derived cases, all match), `producer.py` |
| C8 | L | ChatGPT (185) | strip in `app.js` | 9,216 old-against-new comparisons: 620 now "unavailable", all from the added expiry rejection (intended, harmless today); 302 differ only in a hover tooltip, which now shows the expected book instead of the one actually reported. No normal-case change. Cost +1 to 4 µs a publication | Carry the reported instance into the tooltip | `diff.cjs`, `strip2.cjs` |
| C9 | M | Both | paragraph | Held, Leader: 439 characters in 182, 591 after 184, 658 after 185 (123 words). With an exit pending: 732. Whole block 1,021–1,095 characters. You asked for dials and badges, not paragraphs. It still lists stop and trail after the exit is committed, and says "Leader holds 975" for the account's own quantity | Move controller, pending and peer counts to badges; keep sentences in the journal | `para.cjs` |
| C10 | L | Fix ChatGPT; underlying rule mine | `session-panel.js` `choose` | ChatGPT's counterexample and fix confirmed; six attacks failed to defeat it. The stricter check adds zero extra discards. But my 184 rule itself discards the tab's detail whenever either side misses a publication: 1 % missed gives detail kept only 32.5 % of the time on my constructed stream | Measure live before changing; count "detail missing" seconds per selection | `chooser.cjs`, `rate.cjs` (synthetic) |
| C11 | N | — | tests | 185 is right that "eight non-ATM" is four off-centre strikes a side. All six non-ATM members of your eight are inside that set. The different-history path is tested on one strike only | Extend to all ten | `chooser.cjs` E2 |

**Confirmed:** the fractional-second clock fix (104.1 reported at 104.9 was shown a second early); one classifier feeding strip and paragraph; the strip says "unavailable" when the model file is missing or throws. **No test in the repository covers that last claim.**

### 3.4 Scoring integrity (183 C-04, H-04 to H-07; 185 §4, §5; §9 items 5, 6)

**No credit from an invalid or future bar was found.** Forged 5-minute, 15-minute, look-count and run fields on real producer records are all refused (`cons.cjs`). The OI table reconciled on 1,208 readings from my own generator with zero mismatches (`oi.cjs`). Volume conservation held on 14,994 intervals: attributed + shared + unattributed = interval volume every time (`vol.cjs`). The verdict function had zero violations on 175,616 grid cases (`verdict.cjs`).

| ID | Sev | Whose | Where | Counterexample → shown / should be | Correction | Test |
|---|---|---|---|---|---|---|
| D1 | M | Not 185's; mine or older | `option_swings.py` `remember` ~543, `update` ~584 | 66 clean minutes; one sample arrives with a clock one second earlier. The 10:21 record becomes `run 2, chart false`, 2 bars kept, instead of `run 29`, 66 bars. One backward wall-clock step erases every contract's candles for the day; no chart setup can confirm for 21 minutes | Treat a small backward step in the same session as a repeated look. **Tried** | `clockback.py` |
| D2 | M | Mine (184 "deliberate strictness") | `_Day.stages`; `insight-levels.js` `setup` ~730 | A whole 15-minute candle under its line, a valid 5-minute bounce and 1-minute follow-through; one 6-second silence on the opposing leg **after** its candle closed. Result: no confirmation. By your words this is a valid setup | Publish the last whole candle of the previous run and accept it if it closed before the bounce began. Your choice | `prod.py` `sellgap_1021` |
| D3 | M | Older rule, narrowed by 184; stated by neither document | `insight-model.js:391`; `fit` 995, 1022 | `aligned_1021` and `aligned_1025` confirm; `aligned_1026` is pending again. **"Well supported" or "Poorly supported" can appear only during the five minutes after a chart-confirmed setup on the selected strike's own pair.** At all other times the grade is "Mixed" or "Insufficient", whatever the other five factors say | None in code; your call. At least say it on the page | `cons.cjs` |
| D4 | L | Mine (predates 185) | `insight-levels.js:639` | At each minute rollover, until the observer's first packet of the new minute, four points go uncovered and any confirmation drops. A score between 75 and 79 blanks briefly | Accept a packet one minute behind for the first four seconds. **Tried**, forged bounce still refused, 14 checks pass | `cons_grace.cjs` |
| D5 | L | ChatGPT's new test | `tests/ideas184_levels.cjs` 64–75 | Removing one validation at a time from a scratch copy: the test catches 4 of 23 removals. Several survivors are redundant guards, but "15-minute candle off grid", "15-minute looks", "bounce still held" and "prices still in setup" each rest on one untested condition | Three added cases | `mut/mutate.cjs` |
| D6 | N | Design | — | The first candle of the day is lost if the sampler's first look is at 09:15:01. A bounce off today's line can confirm (broader than your rule). The whole candle range must be under the line, not only the close (stricter). 45 of 60 looks a minute still confirms, so thin candles are not over-refused | — | `prod.py` |
| D7 | L | Mine (184) | `pairOf` 794–799 | "No setup" gives quality 0.767; "setup forming" gives 0.5. A forming setup lowers coverage and can remove a score just above 75 | Cover the point with zero while pending stays true. Undisclosed side effect either way | `cons.cjs` |
| D8 | L–M | Mine (184 net-first rule), accepted by 185 | `insight-flows.js` `qualify` ~531 | Confirmed call writing +10,000 at one strike, call longs leaving −10,000 at the next, premium and IV down on both. Both bearish for calls. Result: counted 0, "Balanced change". The rule fixed 183's false direction but also zeroes cases where evidence separates the legs | Apply the raw-net cap only to the half-weight (unknown) part. Changes scores: your decision | `oi3.cjs` A |
| D9 | L | Older; 185 imprecise | `chain` line 71, 79, 91; `feed_breeze.chain_wait_s` | The 200-second pairing rule is dead: the older poll is dropped first at 135 s. One missed poll empties the OI row for about two and a half minutes. Real cadence is at least **97.2 s, not 90** (500 calls a day), so "fading" shows every cycle. Arithmetic from config, not observed | Align the two limits | `oi3.cjs` |
| D10 | L | Mine (rule); ChatGPT's argument | `story` ~788 | The strong covering statement is unreachable on the live cadence: confirmed, with a larger margin than 185 states. The only way to reach it is a hung REST call that compresses receipt stamps, which would be a **false** positive. By reading only | Bound on request time, which is not published | — |
| D11 | N | — | `bookEvents` | In 2 of 14,994 intervals the eight-event cap dropped an event whose volume stays in the budget line. Cosmetic. 185's counters reproduce exactly: 362 shared, 611 aggression, 180 absorption, 3,998 intervals | — | `vol.cjs` |

**E-01 confirmed.** The file hash matches. Six means 1.8445, 7.4338, 26.4435, 4.8915, 0.0146, 6.8763; total 47.5042; maximum 65.1952; full bids 138 of 283; all six numeric on 16; none at 75.

### 3.5 Follow-up runs: real engine code, session boundary, one price shock

These closed the three gaps I first left "by reading only". Scripts are in `research/audit186/E` and `research/audit186/F`.

**Voice card (A4), run through the real `Voice.view` on the worked trade** (`E/test_e1_voice.py`, 2 passed):

- One second after the close, live path: `line[0]: I sold at 103.00 (+6.2 %) at 10:00:00`. It stays for 120 seconds. No "after charges", "account", 98.83 or 100.17 anywhere in the headline or lines. The only account figure is the day footer (0 won, 1 lost, −₹1,576.25), so one card says both.
- Holding at bid 99: `I hold 15 lots … +2.1 % now`. The account, sold at that bid before sale charges, is −₹1,205.09, which is −1.16 %.
- PROTECTED level with a floor at 98: the pill "HOLD · PROTECTED" is published. A sale at that floor leaves the account −₹2,180.09 before sale charges. The sentence "this trade can no longer lose much" appears on the non-live path; the live path strips the sentence but keeps the pill.

**Damaged closed row (A10), run through the real `Engine.publish` and `tick`** (`E/test_e2_publish.py`, 11 passed):

- A closed row missing `pnl_rs` or `pnl_pts` makes `Book.stats()` raise. `publish` builds one whole state and writes it last, so **no frame goes out for any book**, the live account included. 20 ticks gave 20 failures, 0 frames, 20 full tracebacks in the log, with no throttle.
- It does not heal. A restart on the same file never publishes a first frame.
- **Two effects beyond display.** The periodic warm save sits in the same `try` after `publish`, so it never runs (measured). By reading only: a failed tick adds a 0.5-second sleep, so the loop that checks exits would run at roughly 1.6 steps a second instead of about 10.
- The precondition is unlikely: `close_trade` is the only producer of closed rows, so the damage must come from the books file or a hand edit.
- Correction (shown as a monkeypatch, not applied): sum only readable rows and publish the count of unreadable ones; give the warm save its own `try`; do not charge the sleep for a failed publish.

**Sale on the session boundary** (`E/e3.cjs`, 18 cases). Every case a consistent engine can produce is right: a sale exactly on the last second, a closed row arriving only on the terminal publication, the 15:25 expiry cut-off while the session runs on, re-sent terminal publications written once.

| ID | Sev | Whose | Counterexample | Correction |
|---|---|---|---|---|
| E3 | L | ChatGPT (185 `interrupt()`) | Sale at 200.2, first paused publication at 200.5, closed row one publication later: written as "publication break before sale" although the sale preceded the pause. Needs a publisher that lags its own closed row. The fix proposed for B1 does not change it | Record the publication time of the cut; treat it as a break only if the sale is later |

Notes from the same run: after a day roll before the closed row is seen, no stage record exists for that trade (acceptable). `reset('session')` loses the held readings; a later sale with no new reading is written as "no held reading" although readings 0.7 s before the sale existed. Not established: whether a registry reload can move the active expiry mid-session, which would wipe the day's stage journal from the page.

**One price shock across the six factors** (`F/shock.cjs`, `F/extra.cjs`; constructed fixture, real page modules). A clean 3-second move in futures, spot, premiums and stocks together, same quote sizes, same volume, OI unchanged:

| Shock | AVWAP /15 | Stocks /20 | Queue /30 | OI /12 | S/R /15 | Sellers /8 | Total at +30 s | Lowest coverage (before 96.5) |
|---|---|---|---|---|---|---|---|---|
| +20 | +8.5 | +12.6 | 0.0 | 0.0 | +1.4 | 0.0 | **+22.6** | 87.6 |
| +50 | +11.0 | +12.6 | 0.0 | 0.0 | +0.7 | 0.0 | **+24.4** | 82.0 |
| +100 | +11.0 | +12.6 | 0.0 | 0.0 | +0.3 | 0.0 | **+24.0** | 66.1, no score for 8 s |
| −20 | +8.0 | +11.4 | 0.0 | 0.0 | +1.5 | 0.0 | **+20.8** | 87.7 |
| −50 | +11.0 | +11.4 | 0.0 | 0.0 | +0.7 | 0.0 | **+23.1** | 82.4 |
| −100 | +11.0 | +11.4 | 0.0 | 0.0 | +0.4 | 0.0 | **+22.7** | 77.0 |

"Points moved" counts movement in the shock's direction. Peak 29.5; from an adverse AVWAP start, 40.3.

| ID | Sev | Whose | Finding | Correction |
|---|---|---|---|---|
| F1 | M | Older design; stock scale mine (182) | One index move scores 11 AVWAP points and 12.6 stock points. Inside AVWAP, the futures leg and eight option legs are nine charts of one underlying; the test banner "eight independent contracts" is not independence of information | Display only: a badge on both rows when they read the same move. Weights and budgets are your decision |
| F2 | M | Older | The shock itself removes coverage: a 100-point move blanks the score for 8 seconds (ATM roll leaves no 10-second baseline; wing IV unavailable for 60 s after a 50-point move; a broken level halves S/R quality). The call reading is hit harder by an up move | Say "ATM moved, queue history restarts for 10 s" instead of the generic reason |
| F3 | L | Mine (182 stock scale) | Quiet stocks saturate on a 12.5-point index move; a move straddling the minute boundary scores in two windows (17.6 against 12.6). The row is most sensitive exactly when the market has been quiet | A weight choice; show the cap in use |
| F4 | L | Older | Futures +50 with premiums held still reads +6 of 6 seller-pressure points; the reverse reads −6. Needs a 60-second mismatch; a 2–5 s lag gave 0 | None proposed |
| F5 | N | Older | AVWAP has no band around a line: up to 3 points of flicker while price sits on one | — |

**With open interest changing too** (`F/oi_shock.cjs`, output in `F/out_oi.txt`). Same +50 shock, call OI stepping 2 % at each 90-second poll afterwards: the OI row moved +1.2 points when call OI fell and −1.2 when it rose; with put OI rising as well, +2.4. With no price shock at all, the same OI change gave the same +1.2. So the OI row responds to OI and not to the price move: it is separate information, and it did not add a second count of the shock.

**What this shows.** Queue, OI and seller pressure did not move at all on a clean shock, so the earlier read-only claim that five of six rows respond to price was true of their inputs but not of their response. A clean shock alone never produced a directional grade in any run. With a chart-confirmed setup already standing and the order book leaning with the move, "Well supported" appeared for 8 to 9 seconds. A fixture says nothing about how often this happens live.

## 4. Doc 185 section 9, item by item

| # | Challenge | Answer |
|---|---|---|
| 1 | Trace the three money figures; find a path that reverts to source money; true zero, missing balance, stale quote, adjustment, rewritten close | Figures correct. Paths that still revert or mislead: A1, A2, A3, A4, A5, A7. True zero neutral except the speaker (A8). Missing fee silent in the engine (A6). Adjustment flashed as a win (A9). Rewritten close recomputes correctly |
| 2 | Prove or disprove the timing reconstruction; superseded exit, late publication, changed reason, stream break, session boundary | Proved exact. Late publication and stream break over-cut (B1, B2). Superseded decision dropped on reload (B6). Missing delay mislabels (B7). A closed row more than 900 s late leaves neither close nor gap. Session-boundary sale: correct in every consistent case, one mislabel (E3) |
| 3 | Failed append, failed rename, same-second retry, duplicate sequence, generation change, old schema, restart, disk cap, hard reset; stale or malformed alternate; second entry at the same strike | Retry works except on the last second (B5). Old schema and split-less records bypass validation (B3). Build change wipes the journal (B4). Malformed alternate survives (B3). Same-strike re-entry is not confused. Cap: section 3.2 |
| 4 | Hand-derived roster; aliases, missing members, expiry roll, opposing positions, stale mark, module failure; paragraph against the actual manager | 30 of 30 hand-derived cases match on strip and paragraph. Member expiry not checked (C7a). Module failure gives "unavailable" but is untested. Paragraph against the manager: C1, C2, C5 |
| 5 | Identical totals with different evidence; future follow-through, chart gap, shifted ATM, missing prior session, sparse looks; credit from an invalid bar | Chooser fix holds against six attacks. No credit from an invalid bar. Over-strictness instead: D2. Minute-rollover blink: D4 |
| 6 | OI netting, labels, poll timing, signed rates, volume conservation; double credit; observation versus inference | Formula and labels confirmed. No double credit from the tracker. Net-first loses information (D8). Dead 200 s rule and 97 s cadence (D9). One price shock: 21 to 24 of 100 points, from AVWAP and stocks only (F1) |
| 7 | Changed tests made easier? Extra work on a frequent path | Section 5 and section 6 |
| 8 | Finding table with severity, file, counterexample, consequence, correction, failing test, unverified | Section 3 |

## 5. Existing tests ChatGPT changed

| File | Change | Verdict |
|---|---|---|
| `challenge171.cjs` | Diffed against the received file: one environment variable, five new tests | No existing assertion changed |
| `ideas184_model.cjs` | Pause fixtures now advance their timestamps | **Justified.** My fixture reused earlier times after a pause; it passed only because a pause hid a clock reversal, the very defect being fixed |
| `ideas184_model.cjs` | Peer fuzz now feeds one classifier to two renderers | Weaker protection, stated honestly by 185. Confirmed by mutation: the fuzz loop caught 0 of 14 deliberate classifier faults; hand-written assertions caught 11 |
| `ideas184_model.cjs`, `ideas182_model.cjs` | Inputs made internally consistent | **Justified.** My old inputs set a net of −1 while keeping positive factors, so my tests in effect proved an inconsistent record was accepted |
| `dashboard_169.cjs` | Peer test now loads the model | Justified, but it removed the only "strip without model" coverage and added none for "model missing" |
| `ideas184_accounts.cjs` 188 | "quote 0.1 s old" → "packet age 0.1 s, quote age unverified" | More cautious, not easier |
| `ideas184_accounts.cjs` 311 | Zero expects neutral | Justified; leaves line 326 contradicting it (A8) |
| `ideas184_accounts.cjs` 344 | Expectation now copies the page's own rounding expression | **Easier.** Effect at most ₹1 at an exact 50 paise. Author not attributable |
| `test_ideas184_accounts.py` 254 | A whole-file text check narrowed to one function | Narrower, harmless |
| `ideas184_flows.cjs` | Runner now throws on failure; four assertions added | Stricter |
| `ideas184_levels.cjs` | New check added | Weak discriminating power (D5); nothing loosened |
| New `test_ideas185…` gateway-build test | Asserts the journal wipe | Locks in B4 |
| New "missing `pnl_rs`" test | Asserts "unverified" | Describes a state the dashboard never reaches (A10) |

**No changed expectation hides a wrong money figure or a wrong score.**

## 6. Performance: measured, and suspected

The machine was loaded by four audits, so absolute figures are order of magnitude only.

| Path | How often | Measured | Verdict |
|---|---|---|---|
| Recompute account totals, 25 closes | Once per closed trade per book (cache hit otherwise; `close_trade` and reload both give cacheable rows) | +25 to +190 µs against my reconstruction of the 184 helper | 185's "+42 µs" is the right size; not confirmable to the microsecond |
| `Voice._day` (mine, 184) | About once a second, **uncached**; 185 does not mention it | about 0.15 ms a second at 25 closes | Negligible; should use the cache |
| Account basis for four accounts plus statistics | Every publication | 50–70 µs | Negligible against a 7.9 ms publication |
| `next()` on the page and observer | Every publication | 184: 73 µs median held; 185: 69 µs | **No measurable change** |
| Merge of a full 32-trade journal | About once a second on the tab | 0.82 ms → 1.67 ms | Measured regression; 0.17 % of a second |
| Book strip | Every publication | 13.3 → 14.4 µs | Negligible |
| Basis payload | Every publication | 452 bytes (matches 185); 466 at 25 closes (185 says 461) | — |

**Not measured by anyone:** engine step time under live load, the 150-option workload, lost ticks, the browser, the observer's whole line handler. Doc 183's latency question stays open.

## 7. My own Doc 184 work: where ChatGPT was right, and where it was worse than it said

1. **My stage journal accepted every altered restored record.** All ten of ChatGPT's mutation tests fail against my received file for the stated reason; 22 of its 23 integrity tests fail on my code.
2. **My code showed stages from the future after any clock reversal,** not only after an interruption. `reset('clock')` did not clear stages at all. Doc 185 understates this.
3. **My "tested copy" of the peer classifier was a second implementation.** One classifier is the right design.
4. **My 2-second fill threshold was compared after rounding,** so 2.0004 s counted as a fill.
5. **My chart check let a 10:25 bounce confirm in a 10:21 publication.** Confirmed by mutation.
6. **I called surfaces done that were not:** the voice card (A4), the Lab sentence (A5).
7. **I wrote "profit lock from +0%" twice** (182 and 184) and my test fixture hid it by leaving out a field the engine always sends (C1). This is the integration failure Doc 183 warned about.
8. **My reading history is memory-only.** After an observer restart or a tab reload the decision becomes a gap even though the previous worker logged a reading 0.3 s before it.
9. **I never bumped the build label** although the journal format changed. That is the root of B3.
10. **My 5-second event-age limit has no measured basis** and overlaps the 4.5-second silence rule.
11. **My over-strict choices cost real setups and scores:** D2, D4, D7, D8, and the chooser discarding detail on any missed publication (C10).
12. **My Doc 184 opening line** "thirteen in full and one in part" named no partial row. Doc 185's criticism stands.

## 8. Where Doc 185 overstates

1. "Missing or invalid purchase price or fee leaves … unavailable": true on the page, false for the engine's basis and closed totals (A6).
2. The "IN PROFIT" tag fixed: one of two tags (A2).
3. The open-trade example uses a last price equal to the best bid, which hides A1.
4. "Independent verdict on the other surfaces" misses A4 and A5.
5. "Check totals and grade using the same verdict function": only when the record volunteers a split (B3).
6. "Evidence rows now distinguish … schema 185": written, never read.
7. "A different known gateway build prevents reuse of its saved aggregate": it also discards the journal and counters (B4), and does nothing when either build is unknown.
8. "A crossed stop is described as past the stop": point stops only (C3). "It checks … active expiry": the account's only (C7a).
9. "90-second chain cadence": at least 97.2 s (D9). "Real producer plus consumer": stages are real, prices and lines are hand-set.

Also: "the 128 peer checks" are mostly score and identity checks; about 21 touch the strip and none asserts a member's direction.

## 9. Trading behaviour

**None of ChatGPT's changes alters an order, a size, capital or a rule input.** `summit.loss` and the conductor history still read rule-price profit, as you decided on 23 December. `pressure_delay` and `buy_fee` are published only; no decision code reads them. Summit, policy, conductor, order pricing, feed decoder, configuration and launcher are outside the edited set.

One older fault is not display only: a damaged closed row stops the engine's warm saves and, by reading, slows its step loop (section 3.5). It needs a damaged books file to occur.

Two proposed corrections would touch an engine file for display only (C2, C5). Three would change scores (D2, D7, D8). None is applied. The frozen rules are untouched.

## 10. Not done, and why

Every item here needs you, the live market, or something that does not exist.

| Item | Needs |
|---|---|
| Applying any of the 46 corrections | Your word. This was an audit |
| Any reading on a live page; the seven panels with real data; latency and lost ticks | A live session |
| How often B1, B4, D1, D4 occur live; real evidence-log row sizes | A live session's log |
| Exact received-against-revised diffs for 19 of 21 files | Archives ChatGPT did not keep |
| The engine's own step loop (`_run_loop`) under a damaged row; the voice card for a position opened through the engine's own managed entry | The engine running, which is not permitted |
| Parity, replay, tapes, engine start, commit | Not permitted |
| Doc 183's eight owner questions (blank tab at 14:20:09, four identical systems, profit given back, Advanced Entry, quiet account, meaning of probability, learning recovery, latency) | Live records. Still open, as 185 §7 says |

## 11. Source identity

Git HEAD `c9887234`, branch `reach-card-28nov`, nothing committed. Application files as fingerprinted in Doc 185 §8 "Revised", unchanged by this audit. Added by this audit: this document and `research/audit186/` (six auditors' scripts in folders A to F, their saved output, and four earlier reference copies under `ref/`). Three bytecode caches under `apex` were rewritten at 04:00 by a process that was not mine.

**Bottom line.** ChatGPT's arithmetic is sound and its pass made the journal harder to fool. It also broke Doc 183's own acceptance case under a stale mark, made a restart forget the day, and left its new validation optional. My passes left a false profit lock, an optimistic open figure and a voice card that still speaks in rule prices. Nobody has yet seen any of this with a live market.

## 12. Corrections applied on the owner's word (23 December, 07:54–08:10 IST)

After reading sections 1 to 11 the owner said "Apply display fixes" and then "Make this code production ready now". Sections 1 to 11 describe the code as audited; this section records what changed afterwards. Pre-change copies of every edited file are in `research/audit186/ref/pre186/`.

**Result.** Full Python suite on the corrected code: **1,563 passed, 0 failed**, 8 skipped, 1 expected failure, 3 unexpected passes, 305 s. All 29 `tests/*.cjs` and nine research checks exit 0 (`live_ui.cjs` still needs Playwright). After two last small edits, the 153 tests that touch them and every Node file were run again and pass. Line endings intact (`app.js` 3,202 lines, `engine_main.py` 4,260, both CRLF). No new static file, so the gateway and launcher lists are unchanged. Trading-rule files untouched (`summit.py`, `summit_policy.py` last changed 22 December; `conductor.py`, `config.py`, `truefill.py`, the feed decoder and launcher not edited), so parity was not rerun and no replay was run. **The engine was not started and nothing is committed. None of this has been seen live.**

| Finding | Applied | Where | Test |
|---|---|---|---|
| A1 | Open account line and day line now end "· at last price". The published position carries no bid, so the arithmetic is unchanged and the valuation is stated | `app.js` `livePos` | `tests/ideas186_accounts.cjs` |
| A2 | On a true fill the status tag reads "RULE · IN PROFIT …" and the message "Rule-price gain/loss" | `app.js` `getClientLiveStatus` | same |
| A4 | Voice card: "Rule exit 103.00 (+6.2 % at rule prices) … Account −₹1,576.25 after charges"; while holding "+2.1 % on the rule entry now · account −1.2 % at the top bid before charges"; PROTECTED judged against the price paid | `engine/voice.py` | `tests/test_ideas186_engine.py` |
| A5 | Lab: "The account buys through the asks, sells through the bids and pays charges" on a true-fill account | `app.js` | `ideas186_accounts.cjs` |
| A6 | A missing buy charge counts as incomplete and gives "unverified" | `paper._account_totals`, `engine_main.account_basis` | `test_ideas186_engine.py` |
| A7 | Comparison bar shows "—" with no colour when account cash is unknown | `app.js` `renderBookRows` | `ideas186_accounts.cjs` |
| A8 | No loss sound on a true-fill exit of exactly zero; the contradictory test line corrected | `engine_main.py`; `tests/ideas184_accounts.cjs` | `test_ideas186_engine.py` |
| A9 | A recovery adjustment no longer flashes as a win or loss | `app.js` `exitCue` | `ideas186_accounts.cjs` |
| A10 | A damaged closed row no longer stops the dashboard: unreadable rows are left out of the sums and counted (`unreadable: n`, only when above zero; a healthy book's row is byte-identical) | `paper._stats_totals`, `_variant_part` | `test_ideas186_engine.py` (six frames through the real `tick`) |
| B1, B2, E3 | The break marker is now a time with a cause. The Doc 183 acceptance case with a stale mark reads 103.5 again; a late closed row keeps its reading; notes say "stale mark" when that is the cause | `insight-model.js` | `tests/ideas186_model.cjs` |
| B3 | A record without a split must still have a possible grade; clock, sizes, source and eligibility time validated | `insight-model.js` `mergeStages` | same |
| B4 | A build change drops only the saved analysis; journal, counters and launch count survive; `buildChanges` counted | `session_evidence.cjs` | `tests/challenge171.cjs` |
| B5 | A stage whose write failed on the last live second is retried on a terminal publication; the flag clears on a new day or a full log | `session_evidence.cjs` | `challenge171.cjs` |
| B6, B7 | A superseded decision is kept and marked; a Pressure row without a coherent delay is labelled "pressure eligibility", not exact | `insight-model.js` | `ideas186_model.cjs` |
| C1 | "profit lock from +0%" removed | `insight-model.js` `context()` | same |
| C2 | The publisher sends the holding limit for premium- and structure-plan trades (display copy only); the paragraph prints "30 min holding limit" | `engine_main.py`, `insight-model.js` | both new test files |
| C4 | A pending exit with an unverifiable time still says "an exit is pending (time not verified)" | `insight-model.js` | `ideas186_model.cjs` |
| C5 | A Council trade without rules no longer publishes a guessed 15:00 | `engine_main.py` | `test_ideas186_engine.py` |
| C8 | The strip tooltip shows the book actually reported | `insight-model.js`, `app.js` | both |
| D1 | A backward clock step of up to 5 s no longer wipes the day's candles | `option_swings.py` | `tests/test_ideas186_swings.py` |
| D4 | The four pair points no longer blank for the first seconds of each minute | `insight-levels.js` | `tests/ideas186_levels.cjs` |
| D5 | Five discriminating chart cases added; they kill the mutants the old test let through | — | `ideas186_levels.cjs` |
| F2 | Queue reason says "ATM moved; queue history … restarts for 10 s" (text only; values identical on 1,200 frames) | `insight-flows.js` | same |

**Existing assertions changed, each on purpose.** `ideas184_accounts.cjs` lines 270 and 272 (the new "· at last price" label) and 326 (zero is neutral; a recovery is unknown). `challenge171.cjs`: the gateway-build test now asserts that analysis is not reused **and** that the journal and launch count survive, where it used to assert the wipe. `test_ideas185_account_integrity.py`, the missing-`pnl_rs` case: it asserted "no account row" because statistics used to raise; it now asserts the net is still shown, the rule total is unknown and one row is unreadable.

**Fail-before evidence.** Against the archived files: 6 of 7 new page checks fail, 12 of 13 new model checks, both changed observer tests, the D1 and D4 cases. **Not shown failing before:** the 28 new engine tests in `test_ideas186_engine.py` were not run against the archived Python files.

**Independent review of the changed lines** (read-only, after the fixes): no defect that had to be fixed before the open; nothing reads the new keys for a decision; the live position is not mutated; a healthy book's statistics are unchanged; this morning's saved journal loads under the stricter checks. Its two small points were applied (the observer flag above; a shorter label). One is left: after a mid-session restart, a restored superseded decision can occupy the slot the confirmed decision would take. No engine path was found that produces it.

**Still open, by decision or by nature.**

| Item | Why |
|---|---|
| A3 band colour; C9 paragraph into badges; F1 shared-move badge | Layout and design choices for the owner |
| D2, D7, D8, D9, F3 | They change scores or the owner's setup rule |
| C7 member expiry, single roster, a c20_9y line in the strip | Needs a producer change and the owner's view on the strip |
| The floor-armed status tags and the engine's own first-paint status text (`trade_conviction.py`) still say "Open gain" until the page overwrites it | Not in the approved file set |
| The page does not yet show `unreadable` | Needs a small panel change |
| Everything in section 10 that needs a live session | Live market |
