# 225 · Independent audit of Document 223 (continuous improvement and Progress dashboard)

**28 December 2026 · by Claude, for the owner and for Codex · read-only audit of the working tree on top of 228e5e8a**

**Verdict: Codex built an honest and careful reporting layer, not a system that improves ApexOptions.** Its sums are right. But its pass rule is so strict that Round 1 will almost certainly end with no result, and it can now lose the nightly scorecard.

How this was done: twelve specialist reviewers working from Document 224's brief, all read-only, then spot-checks of their key findings in the code. No test, replay or application was run. Nothing was corrected. One side effect: the code-graph tool's own hook left twelve small cache marker files under `graphify-out/cache`. No code, data, test or existing document was touched.

Some of the faults below are in Claude's own Document 222 work and are marked "(mine)".

## A. Executive verdict

| Question | Verdict | Why |
|---|---|---|
| Reliable reporting system? | Mostly yes | Every money figure reproduces from the original journals. Several labels mislead. |
| Reliable experimental measurement? | No | A challenger with no advantage passes about 1 time in 8. At the same time the rule needs 20 flawless days, so in practice nobody can pass. |
| Genuine continuous improvement? | No | Nothing generates a hypothesis, remembers a rejected one, spots a book getting worse, or checks whether a fix worked. |
| Production ready? | No | Two regressions can lose the nightly scorecard. The new code has never run on a real session. |
| Credible foundation for profit? | Partly | The cash reconciliation and the whole-position bid path are worth keeping. Nothing here changes a trade, so nothing here can raise profit yet. |

**Timing.** Round 1's baseline is taken at the 29 December launch. Under Codex's rule, any later correction to about 143 files, including Codex's own review code, removes every later day and no challenger can pass. The journals stay intact either way, so the plain Document 222 count can always be rebuilt from them.

## B. Claim verification ledger

| # | Document 223 claim | Independent finding | Verdict |
|---|---|---|---|
| 1 | 24 Dec +₹18,631.08; 28 Dec +₹13,870.18; sum ₹32,501.26 | Recomputed from trades and closing cash | Verified |
| 2 | Rule +21,196.50, fills −6,168.50, charges −1,157.82 | Exact. But ₹5,356 of the fill difference is two buys booked about 3 % above the last print | Verified, cause unreported |
| 3 | Largest booked fall 25,160.99 (28 Dec), 15,517.66 (24 Dec) | Exact | Verified |
| 4 | Sampled fall 30,629.34 from 2,698 bid marks | Exact. A lower bound: 29 % of held readings had no whole-position bid. The 24 Dec figure (38,551.59) is left out | Verified, incomplete |
| 5 | Closing giveback 2,162.10 | Exact | Verified |
| 6 | Full depth 0 of 4 and 1 of 4; 5 of 8 legs on a best quote, all four buys | Exact. Pair buys are estimates by construction, so this recurs daily | Verified |
| 7 | Four trade nets and peak bids | All exact | Verified |
| 8 | First losing put "briefly had a positive bid" (+583.89) | Lasted 8 seconds, 0.54 % of premium paid | Verified, immaterial |
| 9 | Second put: best bid already −2,681.76 | True, but about 95 % of that is the buy price, not the market | Misleading |
| 10 | Call "surrendered" 12,034.34 | Arithmetic right. It is the built-in cost of the 10 % trail, and the exit followed the rule | Misleading as a finding |
| 11 | Win chance 52.2 % and 58.6 %; error 0.254 against 0.269 | Each book's past win rate (36 of 69, 17 of 29 in `apex/engine/summit_odds_pair.json`), the same for every trade. A coin toss scores 0.250, so 0.254 is worse than a coin | Misleading |
| 12 | Five-minute forecasts: 6,844 samples, error 0.240 | Counts exact. Shown with no reference; the day's base rate scores 0.246 | Verified, uninterpretable as shown |
| 13 | Evidence at purchase 0 of 4; bid size missing 4 of 4; "co-occurrence does not establish the cause" | One page rule causes both. It will read 0 of N every day | Incorrect on cause |
| 14 | 2,193 of 3,824 held readings graded; exit evidence 3 of 4 | Exact. 1,422 of the misses are one cause: the held strike moved over 100 points from the money. The fourth exit fell in an observer restart | Verified, causes unreported |
| 15 | 134 other-account fills, 63 groups, 35 up, 28 down | Count exact. 67 of the 134 are two trades copied by 33 to 34 accounts. Grouped by direction and five minutes the net is +₹829 | Misleading |
| 16 | All four triggers filled; zero blocks; 308 minutes flat | True by definition. 45 of those minutes sit behind a 14:45 entry cut-off; Opening range was finished for the day by 10:19 | Misleading |
| 17 | Shadow 24: 1 better, 17 equal, 5 worse, 1 excluded | Exact. All 17 "equal" traded identically, so the change did nothing that day. The 24 books are about 10 distinct trade paths | Misleading as a tally |
| 18 | `spot_dc12_t12_first` +4,020.97; `p05_adaptive` excluded on 94 updates | Exact. The gain is one refused trade | Verified |
| 19 | 3,400 of 194,165 engine cycles over 300 ms; peak 1,068.3 ms; 4,250 gaps; 137 age rejections | All exact | Verified |
| 20 | 12 Shadow 24 outages | The file says 12; the feed log shows 6 silences | Partially verified |
| 21 | No new engine, feed, shared-memory or subscription code | Confirmed: no engine file is in the change | Verified |
| 22 | Stamp before 09:14; review after 15:45; 120-second limit | Confirmed in code | Verified |
| 23 | "The existing scorecard can still be saved on a first failure" | True for an error, false for a timeout or kill | Partially verified |
| 24 | Bounded dashboard endpoint, no websocket | Confirmed | Verified |
| 25 | "Five independent alternatives" | `conductor_p4` and `conductor_fd` were identical to the paisa on 24 Dec; `conductor_pl` equalled live on 28 Dec | Incorrect |
| 26 | `conductor_pf` is a "+3 % floor after +10 %" | Measured from the rule price, not the price paid; its "floor" sale booked −₹293.56 | Misleading (also in Doc 222) |
| 27 | A changed version blocks "the affected comparison" | It blocks every comparison for the rest of the round | Incorrect |
| 28 | Next tests reports "what needs testing next" | A fixed list of five items, plus two triggered by simple counts | Misleading |
| 29 | 97 tests and 24 subtests; 98 page tests | Counts match the files. No saved output exists | Counts verified, passes unverified |
| 30 | 66 browser layouts | The script does loop them. It needs Playwright, which is not in the repository | Unverified |
| 31 | End-to-end run took 5.60 seconds | Not reproducible read-only. A reviewer's read of the evidence file alone took 32 seconds on a loaded machine | Unverified |
| 32 | "No settled S/R paper journal on the 28th" | The S/R book was written after the close and never ran | Verified, understated |
| 33 | Round 1 runs 29 Dec to 25 Jan; next date 27 Jan | Correct | Verified |
| 34 | Does not take credit for Document 222's work | Correct; it says so | Verified |
| 35 | `latest.json` 27,374 bytes and its SHA-256 | Recomputed, matches | Verified |

## C. Document 222 gap closure

| Open point in Document 222 | Status |
|---|---|
| Partly recorded session not marked | Resolved, replaced by a new problem: one gap voids the day for every challenger |
| Largest fall within a day | Partial: booked for all accounts, sampled for the live account only |
| Full depth against best quote | Resolved as a report; still not a test |
| Mark covers settings, not code | Resolved, replaced by a new problem: the hash is far too broad and has no re-baseline |
| Only Round 1 registered | Partial: the same five now repeat automatically |
| Three ideas waiting for Round 2 | Unresolved: status text only |
| Big-winner retention | Partial: reported, not tested |
| Strip not seen on a screen | Unresolved |
| Twenty sessions cannot prove an edge | Unresolved by nature; acknowledged |

### The twelve-step improvement cycle

| Step | Does the code do it? |
|---|---|
| 1 Observe | Yes, through existing writers; nothing new is recorded |
| 2 Measure | Yes; the strongest part (`evolution_accounts._account`) |
| 3 Identify deficiencies | Reports only; no thresholds or alerts |
| 4 Root causes | No |
| 5 Generate hypotheses | No; `evolution.py:85-112` is a fixed list |
| 6 Prioritise | No; fixed order |
| 7 Construct challengers | No; a manual edit of `rounds.ROUNDS` |
| 8 Evaluate fairly | In design yes; in practice blocked by C-01 |
| 9 Reject harmful changes | Passive; the same five re-run for ever |
| 10 Preserve improvements | No; nothing measures a change after adoption |
| 11 Institutional memory | One verdict line per closed round; no ledger of rejected ideas |
| 12 Discover new weaknesses | No |

## D. Defect register

Each row gives the place, the evidence and consequence, the smallest correction, a regression test, and confidence.

### Critical

| ID | Where | Evidence and consequence | Correction | Test | Conf. |
|---|---|---|---|---|---|
| C-01 | `evolution_round.py:75-104, 164-178, 203-205`; `evolution.py:382-385` | A pass needs 20 of 20 flawless days: launch before 09:14, stop after 15:45, no 3-minute journal gap, and 143 files byte-identical to day one. The hash includes the review code and the launcher. `core.autocrlf` is true and the hashed files are LF, so a git operation can change the mark with no logic change. A missed day can never be filled in. Round 1 will end "incomplete" whatever the challengers do. | Hash only files that decide trades, with normalised line endings. Let the owner record a re-baseline. Allow a late publication for a day that has none. Declare a minimum number of matched days in advance. | Edit `evolution.py` between day 3 and 4: days stay eligible. CRLF copy gives the same mark. Publish days 1 and 3, then 2: accepted. | High |
| C-02 | `scorecard.py:640-650, 913-927`; `run_apex.py:683-688` | The ordinary nightly scorecard now depends on the new code. It is saved after the review, inside the same 120-second limit, and an early stop writes nothing. Before this change it was always written. The record strip then goes stale with no visible cause (the child's error text is discarded). | Save the ordinary scorecard first. Guard the review lookup in `build`. Run the plain scorecard on an early stop. Print the child's error text. | Make the review raise or time out: the scorecard file still exists. | High |

### High

| ID | Where | Evidence and consequence | Correction | Test | Conf. |
|---|---|---|---|---|---|
| H-01 | `rounds.py:137-143` (mine); `evolution_round.py:61-67` | The six tests have no error control. One no-edge challenger passes 12 to 15 % of the time; one of five passes in 25 to 47 % of rounds. A ₹0.22 lead can pass. A −₹30,000 day against −₹9,000 can pass. Rounds repeat for ever with no confirmation. | Sign-flip probability beside the tests; a pass means "candidate" until a fresh round confirms it; minimum sizes; a worst-day guard. | The counterexample vectors in Appendix 1 must fail. | High |
| H-02 | `rounds.py:141-143`; `evolution_round.py:202` | Best-quote estimates count as money in all six tests. The 0.25 % stress is display only and applied to the challenger alone, so an identical challenger shows a negative figure. | Stress both sides; mark a pass "execution unverified" with the estimated share. | Identical challenger gives a stressed difference of zero. | High |
| H-03 | `apex/engine/truefill.py:88-100` (existed before Codex) | A best-quote buy can take an ask about 3 % above the last print. It cost ₹5,356 on two entries on 28 Dec; on 24 Dec the same effect helped by ₹1,323. The review does not flag it. Ask-side size is not recorded anywhere. | Measurement first: record quote age, ask size and the gap to the print; flag such legs. | A leg with ask 3 % over the print is flagged. | Medium |
| H-04 | `evolution_accounts.py:80-91, 115-120` | During a feed blackout the account still writes a line every minute, and the review counts it as coverage. A day with the feed dead for hours is "eligible" with real-looking zeros. | Do not count blackout lines; report blackout minutes. | A journal with 30 blackout lines fails coverage. | High |
| H-05 | `evolution_round.py:78-84, 100-102`; `evolution.py:389` | Trade-deciding inputs are outside the hash: `apex/predict`, `apex/greeks.py`, `APEX_POOL_FILE`, `APEX_POOL_ASOF`, daily fit files. An edit made after 09:14 and reverted before close is never seen. A flagged day can be replaced by a clean rerun. | Add those inputs; stamp every live start; never upgrade a flagged day. | The mark changes when `APEX_POOL_FILE` is set. | High |
| H-06 | `evolution_round.py:63-69` | A Round 2 registered a day off the exact boundary is silently ignored or raises "Overlapping registered rounds" and crashes the nightly scorecard. | Validate the register at launch. | Successor on a holiday gives a warning, not a crash. | High |
| H-07 | `insight-flows.js:372-376`; `session_evidence.cjs:741-742`; `insight-model.js:890-891`; `evolution.py:108-112` | The grade at purchase is impossible by construction: the depth reading (1.25 to 1.58 s old) always predates the fill. Codex reports it as an open question and will raise it every night. Separately, a held strike over 100 points from the money loses its grade (1,422 readings on the day's best trade). | Use the reading taken just before the trigger as the entry grade. Always publish the held contract's quote. | A fixture with depth 1 second older than the fill yields an entry grade. | High |
| H-08 | `evolution_evidence.py:182-193`; `evolution.py:199-208` | Score usefulness is a win count by sign, only on trades already taken, capped at 20 sessions. That needs about 100 sessions to say anything and is biased by selection. 21,928 readings a day go unused. | Measure every reading against the same contract's bid 5 and 15 minutes later, per score, with the overlap between scores. | A synthetic day with a known relation is recovered. | High |
| H-09 | `evolution_evidence.py:341-346`; `evolution.py:193-198` | A book's past win rate is labelled "win chance" and "forecast" and given an error score with no coin-toss line. | Label it "book's record"; always print the 0.250 reference; withhold the score for constants. | Constant inputs produce no calibration figure. | High |
| H-10 | `evolution_accounts.py:468-489` | Shadow 24 "equal" hides that the change altered no trade. Duplicate books are counted separately. One rupee figure mixes refused trades, replacement trades and compounding, so `n06_ctl_breadth` reads "worse" though both refused trades were losers. | Add "no effect"; group identical books; report the three parts separately. | Identical ledgers must not read "equal". | High |
| H-11 | `evolution_accounts.py:339-365`; `evolution_evidence.py:104-140` | The missed-opportunity count treats one signal copied by 33 accounts as evidence and counts wins without size. "Filled every signal" is true by definition and hides a refusal inside a book (a pullback at 12:25:00 that `spot_pb45` took and `apex_edge` did not). | Group by source signal, direction and five minutes; report median percentage of capital; reword the highlight. | Thirty accounts on one signal give one group. | High |
| H-12 | `evolution_evidence.py:406-433` | Latency and data-quality figures are printed for one day only. Nothing compares days, so a day like 28 December (3.3 % slow cycles for three hours, ten observer restarts) passes unnoticed next time. | Carry these counters into the daily record with a notice when they exceed the recent median. | Two fixture days, the second worse, raise the notice. | High |
| H-13 | `evolution.js:41-55, 46`; `index.html:150` | The panel never marks a stale report. Its only colour is one day's green profit, while "0 of 4 full depth" is grey. It runs 160 to 900 words a tab. | Age chip; amber "estimated" marker; one glance row with the rest folded. | An old report shows the chip. | High |
| H-14 | `evolution.py:75-113` | "Next tests" is a fixed list. There is no ledger of ideas tried, rejected or adopted. | A persisted ledger of hypotheses, ranked by rupees at stake. | A rejected idea does not reappear as new. | High |

### Medium

| ID | Where | Finding | Correction |
|---|---|---|---|
| M-01 | `evolution.js:18` | A "25300 PE" written in plain text displays as CALL. Line 17 is correct; line 18 is inverted. Latent today. | Swap the two words. |
| M-02 | `evolution.py:71` | Any positive mark before a loss is tagged "Reversal"; the 8-second +₹584 qualifies. | Require 5 % of premium, held for several marks. |
| M-03 | `rounds.py:31` (mine) | `conductor_pl` differs from live so rarely that it has about a 1 % chance of the 8 different days it needs. | Replace or re-judge it next round. |
| M-04 | `conductor.py:2062-2076`; docs 222 and 223 | The profit floor is measured from the rule price. `conductor_fd` is "every pool book plus three fades", not an account that was ever live. | Correct the descriptions now; a fill-based floor is a new challenger. |
| M-05 | `evolution_accounts.py:225-253` | Refusal matching reads `rule_block` lines only; the six round accounts logged none. | Include "occupied"; use the source book's own result. |
| M-06 | `evolution_accounts.py:153-154, 264-269` | A trade ₹20.68 short of the 20 % line is a "lost runner" charged with the lead's whole ₹22,998.89. | Report the difference on the matched trade. |
| M-07 | `sr-history.js:84-96`; `evolution_evidence.py:436-478` | The S/R top five can be one move sampled five times (all five lows fell inside 8 seconds). Any warning withholds the whole day. Nothing measures whether a reading predicted anything. | One rank per episode; withhold only the affected trade; add a reading-to-outcome table. |
| M-08 | `evolution.js:76-101`; `record-strip.js:32` | Interim rupee leads and Yes/No test results show every night, against the read-once-at-the-end rule. | Hide amounts and test results until the round is over. |
| M-09 | `evolution_evidence.py:331-334` | The sampled fall is printed without its coverage. | Print coverage and the longest gap. |
| M-10 | `config.py:327` (existed before) | Both live books stop taking entries at 14:45. That is a time-of-day limit inside the live account, and the review counts it as "no signal". | Owner's decision; at least report it separately. |
| M-11 | `run_apex.py:462, 686` | A holiday launch writes an empty scorecard; the session date comes from the launch clock. | Skip non-trading days; use the stop date. |
| M-12 | the three new test files | Every fixture is synthetic. Both publication tests bypass reconciliation (`_daily` is patched out). The launcher gates are untested. | Add tests on the archived 24 and 28 December records. |

### Low

- **L-01** `evolution_evidence.py:415-417`: performance windows are offset by 30 seconds from their labels.
- **L-02** `evolution_accounts.py:457`: "12 feed outages" is an engine guard count, not a feed count.
- **L-03** Developer wording on screen: "Brier error", "p95", "publication gaps", "age rejections", "regime: quant veto".
- **L-04** Duplicated helpers, a hard-coded account name, and production code importing `research.audits.doc210.rules`.
- **L-05** `config.py:928-944`: the 2027 holiday list is marked verified from secondary sources.
- **L-06** Document 222 line 19 (mine): `conductor_pp` was behind on 28 December, ahead only in total.
- **L-07** `rounds.py:149` (mine): a row's own "passed" flag can be true before session 20.

## E. Financial reconciliation and the four trades

Cash reconciles on both days to within two paise. Charges recompute from the tariff (`apex/engine/summit_entry.py:33-36`) to within two paise. The checks are internal: journal and day save come from the same engine.

| Trade | What the records show | Main cause |
|---|---|---|
| 09:45:32 Pullback 25350 put, +16,032.28 | Bought at 124.45 against a rule price of 120.85 (₹2,808). Reached +14,245, fell to −3,226, then hit target at 09:54:17. Net is 16.5 % of premium, not 20 %. All four available scores were against it. | Market move; nearly a loser |
| 10:05:26 Opening range 25300 put, −11,473.16 | Triggered on a 0.2-point break of the range. Under water 225 of 236 seconds. The +583.89 lasted 8 seconds. | False breakout |
| 10:14:54 Pullback 25300 put, −13,687.83 | Bought at 113.05 against 110.25 (₹2,548). Scores were weakening through the trigger. Three engine cycles of about one second ran just after the buy. | About 79 % failed trade, 19 % entry price |
| 10:19:47 Opening range 25250 call, +22,998.89 | Peak +35,033.23 at 10:51:48 was sustained (68 marks near it). Sold by the 10 % trail at 11:09:41, as designed. Bid size at the peak is not recorded; where size was recorded, the top bid covered the position on 196 of 862 marks. | Good entry; giveback is the rule's cost |

Five of the eight entries and exits coincided with an engine cycle over 300 ms caused by the trade's own bookkeeping. That predates Codex.

## F. Statistical assessment

The method cannot tell improvement from luck in 20 sessions, and no method can at realistic sizes. Detecting a large true edge needs about 70 days on which the accounts differ, or about 110 with five candidates. The honest use of a round is to screen, then confirm on fresh sessions with one named candidate.

Two of the six tests (mine) also work against an option buyer: "ahead without its best day" penalises a single runner, and "made money itself" fails every challenger in a down month. Figures are in Appendix 1.

## G. Dashboard

It answers one of the owner's twelve questions at a glance, weakly: "can today be trusted". Numbers on screen all match the data. No text is under 12 px, nothing animates, and every string is escaped. Recommended first row: one trust badge, a round dial, a 20-box strip of daily results, and an age chip, with everything else folded.

| Owner question | Answered? |
|---|---|
| Improving? More profitable after charges? Reducing losses? | Not answered |
| Capturing more opportunities? Protecting winners? | Only by reading |
| Which book improved, which got worse, why? | Only by reading |
| Which score is useful, which is failing? | Not answered |
| Top research priority? | Not answered |
| Can today be trusted? | Yes at a glance, weakly |

## H. Roadmap

| Phase | What | Value | Difficulty |
|---|---|---|---|
| 0 | C-01, C-02, H-04, H-06, M-01 | Stops lost scorecards and a void round | Low |
| 1 | H-02, H-09, H-10, H-11, H-13, M-08, M-09 | Truthful labels and one glance row | Low to medium |
| 2 | H-07, H-08, H-12, M-07, plus a per-book split of each Shadow 24 change by market state (from `decisions.jsonl`, which the summary never reads) | First real evidence on scores and books | Medium |
| 3 | H-03 measurement; an idle-cost measure fixed in advance; expected payoff, not win chance | Separates entry, execution and exit faults | Medium |
| 4 | H-01 confirmation rounds; H-14 hypothesis ledger; a check on each adopted fix after 20 sessions | Makes the loop actually close | Medium |

Three additions would turn this into an improvement process:

- **Hypothesis ledger.** One file listing each idea, the measure fixed before testing, the result, and "do not re-test". It needs no new data. It succeeds when an old idea is refused automatically.
- **Score check on every reading.** Use the per-second readings already saved, paired with later bids of the same contract. No lookahead, because each reading is compared only with later prices. It runs after the close.
- **Fix follow-up.** Every adopted change gets a number it was meant to move and a date to read it. The data is already in the journals.

Proposed idle-cost measure, fixed before a round: for each session, take the round's five challenger accounts only; for each, sum net over capital at entry for trades whose whole hold lies inside the live account's flat time; take the median of the five; judge by a sign test over the 20 sessions. No rupee addition, no picking the best account.

## I. Scoring

| Category | Weight | Score | Main deduction |
|---|---:|---:|---|
| Financial and accounting correctness | 15 % | 70 | Estimates count as money; stale-quote buys unflagged |
| Statistical and experimental validity | 15 % | 30 | No error control, yet unpassable in practice |
| Genuine continuous improvement | 15 % | 15 | Reports only; fixed research list |
| Individual book improvement | 10 % | 20 | One-day tally, no per-state breakdown |
| Trade-level diagnosis | 10 % | 55 | Numbers right, labels and causes wrong |
| Scores and probabilities | 10 % | 20 | Constants called forecasts; root cause missed |
| Data integrity and recovery | 10 % | 45 | Fails safe, but no backfill; blackout counted as coverage |
| Engine safety | 5 % | 85 | No engine code touched; not yet run live |
| Dashboard | 5 % | 35 | Text-heavy, stale data unmarked |
| Verification | 5 % | 40 | Synthetic fixtures; passes unverified |
| **Overall** | | **39** | |

Engineering completeness is roughly 60. Demonstrated effect on profit is zero, because nothing here changes a trade.

## J. Questions for Codex

1. Why does the launch hash include your own review code, so that fixing it voids the round?
2. Why is there no re-baseline when a covered file changes?
3. Why can a missed day never be published late when its journals are intact?
4. Why is the ordinary scorecard saved after the review and inside the same time limit?
5. Why does an early stop now write no scorecard at all?
6. What did you measure to choose 120 seconds, given a 127 MB evidence file?
7. Why do blackout lines count as journal coverage?
8. Why is `APEX_POOL_FILE` outside the hashed overrides?
9. How is an edit made after 09:14 and reverted before the close detected?
10. Why can a flagged day be replaced by a clean rerun?
11. What happens when Round 2 is registered one day off the boundary?
12. What is the false-pass rate of the six tests for five correlated challengers?
13. What stops the same five repeating for a year until one passes by luck?
14. Why is the 0.25 % stress applied to the challenger only?
15. Why 0.25 %, when the entry fill difference on 28 December was about 1.5 %?
16. Why is a per-book win rate called a forecast and scored without the 0.250 line?
17. You wrote that the missing grade and missing bid size merely co-occur. Did you read `insight-flows.js:372-376`?
18. Why does "Check evidence at purchase" appear as a research item when the cause is a known rule?
19. Why are 17 identical ledgers called "equal" and not "no effect"?
20. Why are 14 books with two distinct ledgers counted as 14?
21. Why does the missed-opportunity count exclude size and direction?
22. Why is "filled all eligible signals" presented as a finding when it is true by definition?
23. Where does any code detect a book getting worse over time?
24. Where is a rejected hypothesis recorded so it is not tested again?
25. Why does no test read the archived 24 or 28 December records?
26. Why do both publication tests bypass reconciliation?
27. Where is saved output proving 97 and 98 passes?
28. Why does `evolution.js:18` turn PE into CALL?
29. Why is the panel always open when the screen design is one card and folds?
30. Why does the panel not mark a report as old?

## K. Correction brief for Codex

Do these in order. Each is done only when its test passes on the archived 24 and 28 December records, not on a synthetic fixture. Do not change how any account trades.

1. **Scorecard safety.** Save the ordinary scorecard before the review; guard the review lookup in `build`; run the plain scorecard on an early stop; print the child's error text. Proof: the review forced to fail and to time out, with the scorecard file present both times.
2. **Round survivability.** Hash only trade-deciding files, with line endings normalised. Add an owner-recorded re-baseline. Allow late publication of a day that has no record. State the minimum matched days in advance. Proof: a 20-day run with one edit to `evolution.py`, one late start and one late publication still yields a stated outcome.
3. **Coverage truth.** Blackout lines are not coverage. Proof: a three-hour blackout day is ineligible.
4. **Execution honesty.** Stress both sides; label any pass with its estimated share; flag buys whose ask is far from the last print. Proof: the two 28 December Pullback buys are flagged.
5. **Labels.** Fix `evolution.js:18`. Rename "win chance" to the book's record and print the coin-toss line. "Equal" becomes "no effect" when ledgers match. "Reversal" needs 5 % of premium. State that the S/R book had not run.
6. **Counting.** Group Shadow 24 by distinct ledger and split each difference into refused, replaced and sizing. Group missed opportunities by source signal, direction and five minutes.
7. **Scores.** Use the pre-trigger reading as the entry grade. Add the every-reading check against later bids for each score.
8. **Memory.** Add the hypothesis ledger and the day-over-day latency and data-quality series.
9. **Dashboard.** One glance row and a fold; an age chip; no interim leads before the round ends; no developer wording.
10. **Evidence of testing.** Save the test output with the work.

Not acceptable as completion: new documentation, new screenshots, or more synthetic demonstrations.

---

## Appendix 1 · Statistics

Illustrative model: live day about N(−400, 15,000²) rupees; the daily difference is non-zero on k of 20 days, symmetric, SD 8,000, independent of the live result; 200,000 draws on made-up vectors. No trade was simulated.

**One challenger with no true advantage, chance of passing all six tests:** 12 to 15 % (k = 8, 12 or 20; normal or heavy-tailed).

**Five challengers with no true advantage:**

| Shared part of the differences | One round | 6 rounds | 12 rounds |
|---|---|---|---|
| 0 | 42–47 % | 96–98 % | 99.8 %+ |
| 0.5 | 32–36 % | 90–93 % | 99 % |
| 0.8 | 25–29 % | 82–87 % | 97–98 % |

**Chance a real edge passes all six** (edge d in SDs per differing day): d = 0.3 gives 32–37 % at k = 8 and 51–56 % at k = 20.

**Differing days needed for 80 % power** with a proper sign-flip test: d = 0.5 needs 25 (40 with five candidates); d = 0.3 needs 69 (112); d = 0.2 needs 155 (251).

**Counterexamples.** Live vector L (net +15,000; 9 losing days; worst day −9,000):
`[4000,-6000,9000,-5000,0,12000,-8000,3000,-4000,15000,-7000,2000,-3000,6000,-9000,0,8000,-5000,5000,-2000]`

- **A1, passes with a far worse tail:** `[16000,-6000,20000,-5000,0,22000,-30000,3000,-4000,24000,-8000,2000,500,6000,-11000,0,8000,-5000,5000,-2000]`. Worst day −30,000 against −9,000.
- **A2, passes on paise:** L with +0.05 on five days and −0.01 on three. Ahead by ₹0.22.
- **A3, passes on two estimated days:** differences +14,000 and +13,000 (both best-quote), +300 on three days, −500 on three. Without the two estimated days it is −600.
- **B1, better but fails:** +5,000 on 7 days, never worse. Fails the 8-day test only.
- **B2, better but fails:** one +45,000 runner day. Fails "without its best day" only.
- **B3, better but fails:** +4,000 on nine days and one −250 day the live account sat out. Fails the losing-day test only.
- **B4, better but fails:** cuts ₹6,000 off every bad live day in a losing month. Fails "made money itself" only.

## Appendix 2 · Challengers on the two saved days

Live `conductor`: 24 Dec +18,631.08; 28 Dec +13,870.18.

| Account | 24 Dec net (difference) | 28 Dec net (difference) | Note |
|---|---|---|---|
| `conductor_pp` | +27,363.59 (+8,732.51) | +8,706.11 (−5,164.07) | Matches its description |
| `conductor_p4` | +12,058.77 (−6,572.31) | +17,191.11 (+3,320.93) | Matches |
| `conductor_pl` | no journal (built after that session) | +13,870.18 (0.00) | Identical to live |
| `conductor_pf` | +216.44 (−18,414.64) | −22,160.44 (−36,030.62) | Floor measured from rule price |
| `conductor_fd` | +12,058.77 (−6,572.31) | +50,621.22 (+36,751.04) | Identical to p4 on 24 Dec; 28 Dec lead is one trade (+28,997.18) |

Every pair entry on 28 Dec was a best-quote estimate ("no order-book frame passed the timing checks at the signal"); entries from other books were real depth sweeps. So the live account's buys are systematically estimated while challenger-added trades are on real depth.

## Appendix 3 · Shadow 24 on 28 December

| Book | Control net / trades | Variant net / trades | Difference | Class |
|---|---|---|---|---|
| conductor_alt, f2, f6, f8, m, p4, rt, ts, wp60, xs, sl | 17,191.11 / 4 | 17,191.11 / 4 | 0 | Equal (one shared ledger) |
| conductor_four, g3, rg | 1,448.02 / 3 | 1,448.02 / 3 | 0 | Equal (one shared ledger) |
| n01_absorb | −12,720.75 / 2 | same | 0 | Equal |
| n01_ctl_flow | −18,622.04 / 22 | same | 0 | Equal |
| spot_dc12_t12_1130 | 24,833.07 / 21 | same | 0 | Equal |
| conductor_fd | 50,621.22 / 5 | 17,191.11 / 4 | −33,430.11 | Worse (one refused winner, +28,997.18) |
| conductor_fo | 2,643.06 / 2 | 0.00 / 0 | −2,643.06 | Worse |
| fade60 | 3,207.52 / 1 | 0.00 / 0 | −3,207.52 | Worse (same trade as in conductor_fo) |
| n06_ctl_breadth | −56,999.48 / 66 | −60,018.71 / 66 | −3,019.23 | Worse (both refusals were losers; re-entry and sizing did the damage) |
| p02_clock | 123.88 / 51 | −17,828.64 / 42 | −17,952.52 | Worse |
| p05_adaptive | −61,333.74 / 83 | −55,951.37 / 69 | (+5,382.37, hidden) | Excluded |
| spot_dc12_t12_first | 19,984.74 / 38 | 24,005.71 / 37 | +4,020.97 | Better (one refused loser) |

Funding is not ₹1,00,000 per trade: each side compounds within the day, so after the first divergence later quantities differ. 543 of 660 trades are not true fills. 27 decisions were "unknown" and let the trade through; the row does not show them.

## Appendix 4 · Engine latency on 28 December

| Hour | Cycles | Typical p95 (ms) | Max (ms) | Over 300 ms | Share |
|---|---:|---:|---:|---:|---:|
| 09:15– | 26,544 | 84 | 491 | 8 | 0.03 % |
| 10 | 31,460 | 173 | 1,067 | 287 | 0.91 % |
| 11 | 33,478 | 136 | 544 | 109 | 0.33 % |
| 12 | 26,699 | 266 | 979 | 869 | 3.25 % |
| 13 | 26,507 | 266 | 1,068 | 874 | 3.30 % |
| 14 | 26,851 | 272 | 766 | 908 | 3.38 % |
| 15:00–15:44 | 22,626 | 177 | 772 | 345 | 1.52 % |
| Session | 194,165 | 223 | 1,068 | 3,400 | 1.75 % |

The engine aims at ten looks a second and managed 8.3; about 17 % of intended looks never happened (about 26 % from 12:00 to 15:00). The laptop was on mains all day at 22 to 40 % of nominal processor speed. The observer process started 11 times. The feed recorder logged no dropped lines; the broker stream carries no sequence numbers, so exchange-side completeness cannot be proven either way.

## Appendix 5 · Not verified

- Any test pass, the 5.60-second timing, the browser run, the page-regeneration hash, and the offline installation check.
- Whether the launcher and the after-close process produce the same mark on a real round day; no mark has ever been written on this machine.
- Raw ticks for the two high buys; the finding rests on the print, the quote and the next-second bid.
- Ask-side size at any purchase, and the size behind the call's peak bid.
- Which gate kept `apex_edge` out of the 12:25 pullback; refusal reasons inside a book are not journalled.
- The 2027 holiday list against the NSE circular.
- Whether the S/R paper book will start on 29 December.
- That git would actually rewrite the line endings of the hashed files; inferred from the settings, not tested.

---

## L. Corrections made on the night of 28 December (after the owner's go-ahead)

Nothing is committed. The engine, the paper accounts and the live account's rules were not touched; parity is unaffected. Covering tests: 90 Python tests and four screen checks pass. No replay was run. The browser layout check was not run (Playwright is not installed).

| Defect | What was done | Where |
|---|---|---|
| C-01 round could never be passed | A round needs 15 fully recorded sessions of 20 (`rounds.MIN_CLEAN`), not 20 of 20. The rule mark now covers only files that decide trades, with line endings ignored. A missed evening is filled in once, later, from that day's own launch record. An owner-recorded re-baseline keeps earlier days: `py -3.13 -m apex.conductor.evolution_round rebaseline YYYY-MM-DD "reason"`. | `evolution_round.py`, `rounds.py`, `evolution.py` |
| C-02 nightly scorecard could be lost | The ordinary scorecard is saved first; the review is added afterwards and its failure no longer costs the scorecard or its round section. Early stops still write the plain scorecard. | `scorecard.py`, `run_apex.py` |
| H-01 a pass could be luck | Each challenger shows the chance of its lead arising by luck (exact sign-flip count). A pass is a candidate and must lead again in the next round. The six tests are unchanged. | `evolution_round.py`, `evolution.py` |
| H-02 successor round crash | A successor dated off the boundary starts at the boundary and a notice says so. | `evolution_round.py` |
| H-04 blackout lines counted as coverage | "flat: data blackout" lines are no longer coverage; more than three minutes of them is reported. | `evolution_accounts.py` |
| H-05 launch record | Stamped on every live start before the close, late starts included; a differing restart is flagged; a day once flagged stays flagged. More settings are recorded. | `evolution_round.py`, `run_apex.py` |
| H-06 one-sided price stress | The 0.25 % stress falls on both accounts; the share of estimated prices is shown. | `evolution_round.py` |
| H-07 "0 of 4 graded at entry" | Uses the reading just before the signal and says the fill-instant reading can never exist. | `evolution_evidence.py` |
| H-09 "win chance" | Named what it is: the book's past win rate, the same for every trade of a book, with the coin-toss line. | `evolution_evidence.py`, `evolution.py` |
| H-10 Shadow 24 "equal" | Identical ledgers read "No effect" and are grouped; each difference is split into refused, replaced and sizing. | `evolution_accounts.py` |
| H-11 other accounts counted many times | One moment per direction and five minutes, judged by the middle result as a share of money used. | `evolution_accounts.py` |
| H-12 fixed "next tests" | An ideas ledger (`apex/conductor/ideas.py`): waiting ideas ranked each night by the money they would address; tested and closed ideas are listed once and not proposed again. | `ideas.py`, `evolution.py` |
| H-13, M-08, L-03 the panel | One glance row (trust badge, estimated-price badge, age of the report, one box per session), details folded. Leads, test results and daily differences are hidden until the round ends; the top strip shows the count only. | `evolution.js`, `evolution.css`, `record-strip.js` |
| H-14 no day-over-day picture | Each night records where money leaked (given back, buy price, sale price, charges, losers, minutes flat) and machine health, compared with earlier days once three exist. | `evolution.py`, `evolution_accounts.py` |
| M-01 PUT shown as CALL | Fixed. | `evolution.js` |
| M-02, M-06, M-09, M-11 | Lost-runner cost is the difference on that trade; a "reversal" needs a peak of 5 % of the money paid; forecasts show the base-rate and coin-toss scores; sampled drawdown says how much of the holding time it saw. | as above |
| M-04, L-06 wording | Descriptions of `conductor_pf` and `conductor_fd` corrected; Doc 222 line on `conductor_pp` corrected. | `book_names.py`, Doc 222 |

**Not done, and why**

- H-03, buys booked far above the last traded price: an engine change to how fills are booked. It changes results, so it waits for the owner. It is measured nightly now (28 Dec: two buys, ₹5,772) and is second in the ideas queue.
- H-08, checking each score on every saved reading: the saved rows are not uniform enough to do safely in one night. It is in the ideas queue.
- M-03 (`conductor_pl` stays a Round 1 challenger), M-07 (S/R ranking), M-10 (14:45 cut-off): the owner's decisions or need their own test.
- M-12, tests on archived records: partly. The 28 December review was rebuilt from the real records with the new code; no stored-record test file was added.
- The 24 December review was not rebuilt; its saved day record stands as Codex wrote it and lacks the leak and health figures.
- Round 2 is still not registered.

**First nightly figures (28 December, one session):** given back from the best bid on winners ₹12,034; buy price above the rule price ₹5,772; charges ₹1,158; 308 minutes flat with no signal. Shadow 24: 1 better, 5 worse, 17 no effect, 1 excluded, 11 different sets of trades.
