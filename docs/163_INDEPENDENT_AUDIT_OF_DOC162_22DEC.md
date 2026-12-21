# Independent audit of Document 162 (ApexOptions, work of 19-21 December 2026)

Prepared 21-22 December 2026. Read-only: no file in D:\ApexOptions was changed, no project code, test, replay or benchmark was run, nothing was started or stopped. Ten specialist reviews were run in parallel, then the strongest findings were re-checked against the code and saved records and attacked a second time. The ten full reports (claim ledgers, tables, formulas, pseudocode, references) are included in full below as appendices A01 to A10 and are part of this review.

| Appendix | Subject |
|---|---|
| A01_architecture.md | What actually runs; account routing; manifest; governance facts |
| A02_history.md | Docs 148-150 recomputed; statistics of the +37,348.52 claim; replay against live |
| A03_execution.md | Fees, fills, depth, capital; the Pressure pricing question; 21 Dec to the paisa |
| A04_advanced_entry.md | Option mathematics; path counting; the veto rule; 43 non-movers and 32 runners |
| A05_exits_21dec_doc156.md | Every exit mechanism; the 21 Dec session event by event; Document 156 |
| A06_probability.md | Held-trade estimate rebuilt and re-scored; inventory of 13 probability-like displays |
| A07_avwap_breadth_levels.md | AVWAP, Nifty 50 participation, support and resistance |
| A08_flow_oi_sellers_microstructure.md | Order flow, open interest, seller pressure; the six microstructure models |
| A09_score_ui.md | Consolidated score; UI; browser entry journal |
| A10_latency_integrity.md | Step times, bursts, saves, observer process, tick integrity |

Severity words: CRITICAL, HIGH, MEDIUM, LOW, RESEARCH. Verdict words as in the owner's brief.

---

## 1. Executive summary

1. **ChatGPT's arithmetic is honest.** Every figure we recomputed from saved rows reproduced, almost all to the paisa: Docs 148-150 tables, the 21 Dec ledger, the Brier scores, the step-time counts. No number in Document 162 was found to be false.
2. **Nothing it built changed a single fill.** On 21 Dec the new live account, the old account and the two partial variants took identical trades and all ended at Rs 85,553.75. Advanced Entry has declined zero eligible trades in everything saved (22 readings, 11 on eligible triggers).
3. **The live account was changed on 21 Dec, default-on, inside the 15-20 sessions the owner had said it would stay unchanged** (config.py:437 records that intent; run_apex.py:89-96 and config.py:712-739 make the new policy the default). Document 151 says "after the owner's instruction" without quoting one. We report this as fact only: whether the owner instructed it is not in the repository.
4. **The historical profit figures are not evidence the system makes money.** The Summit "control" (Rs 17.1 lakh on 41 days) is replayed on the same days its rules were chosen from, and on the 28 days where both exist the replay shows about Rs 14.9 lakh gross against about Rs 2.0 lakh gross for the account that actually ran, with the day's sign agreeing on only 15 of 28. (The live account ran other rule sets before 16 Dec, so this is not like-for-like; on 18 Dec, the one like-for-like day, live made +4,586 gross and the replay lost 20,576.)
5. **The headline improvement, +37,348.52 for Plan + Pressure, is six changed trades in 41 days.** Without its two best days it is Rs 309. Most of it repairs a mistake that exists only in the replay. The Pressure cases are the same three trades that suggested the rule.
6. **Advanced Entry's mathematics is right; the decision built on it is not fit for its purpose.** The "runner safeguard" (own bid above the ask of 15 or 60 seconds ago) is satisfied by a random walk about 63 % of the time, and the path-count thresholds sit where a driftless coin-flip market lands. It protected all 8 recorded Leader triggers; the Leader supplies 24 of the 43 non-movers.
7. **The six-factor LIVE score has never been compared with any outcome**, was written after the close on 21 Dec, and half of its points come from code that has never run in a live session. Its strong grade needs conditions that will rarely hold together, so it will read "Insufficient evidence" or "Mixed" most of the time. Two of its factors are misnamed ("Order flow" is a 10-second difference of queue imbalance; "Seller pressure" is a fixed-strike skew change that an index move produces by itself).
8. **Operations need attention before the next open.** Two replay processes started by this work were still alive at 23:28 on 21 Dec (process IDs 18388 and 16932); replays ran alongside the live engine from about 12:02 to 15:49 that day; the code now on disk has never run a live session (several core files were edited after the close); and the next launch starts, by default, a second process with a second market-data connection that has only been tested with a dummy login.
9. **The largest single weakness is not in ChatGPT's code.** It is that no part of the system, old or new, has an edge demonstrated on days it had not seen, and the replay used as the yardstick does not reproduce the live account. ChatGPT's own closing sentence says as much, and it is correct.

## 2. Actual architecture and runtime configuration (A01)

Path on a normal live launch: broker feed (apex/feed_breeze.py) -> shared-memory table (apex/table.py) -> engine step (apex/engine_main.py) -> source books propose (ts_c20_9y, spot_orb45, apex_edge, noise_brk, spot_pb45) -> account eligibility (conductor.regime_admit) -> Summit rules (apex/engine/summit.py, including rest_brk and the level check from 18 Dec, iv_line off) -> Advanced Entry veto (summit_entry.py via summit_policy.ManagedSummit._check) -> the account mirrors the source book's order and fill -> exit owner (source, or Plan for some pullbacks) -> Pressure exit (needs a same-step fill of the auxiliary book summit_turn) -> gross paper accounting -> dashboard evidence (display only) -> browser entry review.

- 21 Dec: `conductor` ran Advanced Entry + Plan + Pressure (launcher default, engine.log start lines, three management rows). `trial_summit` was the previous account; `trial_entry`, `trial_plan_pressure` the partial variants. The earlier shadows all ran.
- Differences from the documented architecture: the four accounts share the source book's order and fill price (not fully "separate pending requests"); the 15 Dec fallback account is bypassed when features are on (conductor.py:1771-1773 returns before the try); feature environment variables are honoured in live mode with no guard and a mistyped APEX_SUMMIT_LIVE silently gives plain Summit; the meaning of the `conductor` record series changed on 21 Dec with no marker in the day records.
- The source manifest's 110 hashes match, but it fingerprints the evening tree. The code that traded on 21 Dec had start hash 4c99e0e71700; the tree now recomputes to ae4a331e58c8.

## 3. Claim-verification ledger

The atomic ledgers are in the appendices (A01 sections 01-03; A02 04-06; A03 06, 09, 22; A04 07-08; A05 06, 10, 11; A06 12; A07 15-17, 19; A08 16-17; A09 18-20; A10 13, 14, 20). Summary by section of Document 162:

| Section | Verdict | Note |
|---|---|---|
| 01 What changed | VERIFIED WITH LIMITATIONS | "Zero declines among three eligible" is really two evaluated plus one warm-up fallback. "What improved historically" is MISLEADING (see 8). |
| 02 Scope | VERIFIED | |
| 03 Who can change a trade | VERIFIED WITH LIMITATIONS | Shared source order; fallback bypass not mentioned. |
| 04 Why the recommendation changed | VERIFIED arithmetic; MISLEADING by omission | The benchmark is in-sample; the reversal comes mostly from changing the benchmark. |
| 05 Eight-way experiment | VERIFIED | Control difference is one Leader trade flipped by one crowd vote (101/151 against 101/152). |
| 06 Exit improvement | VERIFIED arithmetic; MISLEADING in weight | Six trades; Pressure description omits its same-step dependence. |
| 07 Advanced Entry steps | VERIFIED | Formulas, worked example (1.794 and 7.682 points) correct. |
| 08 Entry decision log | VERIFIED; MISLEADING by omission | The safeguard is presented as evidence; it is a one-spread uptick. |
| 09 What the accounts earned | VERIFIED | To the paisa. "Net at quotes" -14,162.77 is not the account's own result with fees (-15,257.04), which is never stated. |
| 10 Why it lost and stayed quiet | PARTIALLY VERIFIED; one statement INCORRECT | "The cause of quiet minutes cannot be inferred": the journal shows 7 pool triggers all day and none after 11:11:39. |
| 11 Unfinished experiment | MISLEADING | "Cannot establish a live process": the processes were alive. |
| 12 Three numbers | VERIFIED WITH LIMITATIONS | Skill is almost entirely "the trade is currently up". |
| 13 Performance work | VERIFIED WITH LIMITATIONS | Saves still block the step; the post-close stall recurred (101 s on 21 Dec). |
| 14 Operating logs | VERIFIED; MISLEADING without the burst-size caveat | 18 Dec bursts were 48-63 fills, 21 Dec at most 35. |
| 15 AVWAP | VERIFIED mechanics; IMPLEMENTED BUT UNVALIDATED | Heading "decision evidence" misleads: it feeds no decision. |
| 16 Breadth, queues, OI | VERIFIED mechanics; names MISLEADING | |
| 17 Reactions, seller pressure | VERIFIED mechanics; IMPLEMENTED BUT UNVALIDATED | |
| 18 Consolidated grade | VERIFIED arithmetic; MISLEADING by omission | The AVWAP sequence is a hard precondition, not an occasional block. |
| 19 Reading the screen | VERIFIED WITH LIMITATIONS | |
| 20 Dashboard performance | INSUFFICIENT EVIDENCE | No saved raw result file for these figures. |
| 21-22 | VERIFIED | Fee formula correct and current. |

## 4. Confirmed implementation defects

| # | Severity | Defect | Where | Whose |
|---|---|---|---|---|
| D1 | HIGH | Prices: entries, exits, stops, lock arming, trail and lot counts use the last traded price, not an executable quote. 147 of 237 entries and 133 of 237 exits in the 41-day ledger are booked outside the bid/ask of the same snapshot. | paper.py:1500, 1597-1604, 991-1002; conductor.py:820, 875 | Pre-existing |
| D2 | MEDIUM | Engine capital never deducts charges, so later lot counts use fee-free money (about 0.28 % per round trip). | paper.py:1803 | Pre-existing |
| D3 | MEDIUM | Whole quantity sold at the best bid with no size check: the 14:00 late take (worst case 8,580 units against 260 shown), takeover and no-underlying exits. Over-credit Rs 1,186 over 10 late takes. | conductor.py:1626, 715, 758 | Pre-existing (late take: 15 Dec work) |
| D4 | LOW money, MEDIUM design | Pressure approves on summed depth, then books the best bid for all units. Rs 26 in all saved data; no lot count changed; no live Pressure exit has happened. | summit_policy.py:131-150, 291-295 | ChatGPT (disclosed by it) |
| D5 | MEDIUM | Pressure's signal book cannot signal while it holds its own paper trade (up to 30 minutes) or before 09:30. On 21 Dec it was blind from 10:12:41 through the put's whole decline. | council/summit_turn.py:38-45; summit_policy.py:298-299 | ChatGPT |
| D6 | MEDIUM | With features on, a fault while building the account leaves the day with no account (fallback bypassed). | conductor.py:1771-1773 | ChatGPT |
| D7 | MEDIUM | Advanced Entry's tape is not persisted: about 19 minutes blind after the open and after any restart. | engine_main.py:355-362, 520-529 | ChatGPT |
| D8 | MEDIUM | Peer vote has no dead-band: a Fin Nifty return of -0.0000245 counted as a vote against. | summit_entry.py:224-227 | ChatGPT |
| D9 | LOW-MEDIUM | theta is per trading minute, about 3.84 times too large on expiry day; displayed "required move" inflated 55 % at 12:30 and over 100 % by 14:30. Small effect on the veto. | greeks.py:158 used by summit_entry.py | Mixed |
| D10 | MEDIUM | Held-trade estimate steps at second 60 (median jump -10.5 points; 44 % of trades jump more than 20). The UI prints the artefact as a change since entry. | summit_odds.py:66-67, 78; app.js:849 | ChatGPT |
| D11 | MEDIUM | "Asynchronous" saves still build the snapshot on the engine thread (425 ms and 363 ms on 21 Dec); an abrupt stop can leave the books file behind the account log. | engine_main.py:2316-2319; paper.py:2025-2172 | Mixed |
| D12 | MEDIUM | Observer: no restart, no logged connection failure; a PC clock running behind rejects every candle; one late second clears every option history; hard-coded weight dates duplicated in Python and JavaScript. | breadth_live.py:95, 186, 270; option_swings.py:144-145; insight-stocks.js:35 | ChatGPT |
| D13 | MEDIUM | Depth subscriptions follow the start-of-day strike band, so before the 10:14:44 re-centre on 21 Dec two of the eight scored contracts had depth in under 21 % of seconds. | feed_breeze.py:487, 746-757 | Pre-existing, now exposed |
| D14 | MEDIUM | Swing-AVWAP rounding: the line is a difference of two (average price x quantity) products with the average given to two decimals; error about Rs 0.4-1.0 in the afternoon against a Rs 0.05 decision band. | option_swings.py:43-48; insight-levels.js:287-288 | ChatGPT |
| D15 | HIGH for attribution | The entry journal lives in one browser tab's session storage, holds only the lead account's fills, stores points not inputs, and never records refused signals. | insight-model.js:121-151, 203-207 | ChatGPT |

D1-D3 matter more in rupees and in decisions than D4, which Document 162 puts forward as the execution issue.

## 5. Incorrect or unsupported claims

- INCORRECT: section 10, that the cause of quiet minutes cannot be inferred. It can: no source proposal after 11:11:39.
- MISLEADING: section 11 on the "running marker"; section 01 "what improved historically"; section 01/09 presenting "net at quotes" as the after-cost result; section 14 six-to-zero without burst sizes; section 13 "the earlier 82.75-second stall" (it recurred at 101 s); section 15 "decision evidence"; the names "Order flow", "Seller pressure", "Independent support and resistance"; "prevents double counting" (it prevents numerical over-allocation).
- UNSUPPORTED: that Advanced Entry suits the 43/32 objective; that any of the six factors informs a trade; that the new dashboard has no engine cost (same machine; never run live).

## 6. Mathematical weaknesses

- Runner safeguard: `own bid now > ask 15 s or 60 s ago` is true about 63 % of the time on a random walk (A04 simulation). It is the first test applied and it ends the evaluation.
- Path counting: under a driftless null the code's own sampling gives reach 0.32-0.42 and clear 0.62-0.67; the thresholds are 1/3 and 1/2. The 95 % interval for 2 of 6 paths is 0.04-0.78. 15-second sampling mislabels cost recovery on 15-26 % of paths.
- The three decline conditions are not independent: the peer majority matched the sign of the futures' last minute in 19 of 21 readings.
- Consolidated score: one +20-point futures move produces P 45.5, N 0, conflict 0 % with six green rows from one driver. "Option not responding" never becomes opposition (futures +20, call bid unchanged: still +33, N 0).
- Support and resistance: on a random walk at 21 Dec volatility 49 % of touches became "confirmed reactions" (about 79 a session).
- Swing pivots: replaced 17-30 times a day per side; median margin over neighbours 0.9-3.9 points against a 6-9 point one-minute range.
- Seller pressure compares fixed strikes; 77 % of non-zero readings opposed the same minute's futures move, as an index move along a curved smile predicts.
- Sound: the delta-gamma algebra, the quadratic root, signs and units; delta-gamma error at most Rs 0.03 over +/-40 points at 1.23 days; vanna, volga, charm each under Rs 0.1.

## 7. Statistical weaknesses

- 40 of the 41 scored dates are the dates the 18 Dec rule set was picked on.
- +37,348.52: 4 days better, 2 worse, 35 tied; sign test p = 0.69; permutation p = 0.25; block interval includes zero.
- Pressure and Plan were shaped after seeing the same cases they are scored on (Doc 149 says the condition was added "after seeing that result").
- The control itself moves by Rs 14,416 on one crowd vote.
- Concentration: 32 runners earn Rs 18.5 lakh, the other 205 trades lose Rs 1.37 lakh; five days are 70.8 % of the total; 8 expiry days 71 %; the 13 dates with no depth figure hold 57 % of the profit.
- Thousands of variants have been searched on these tapes over two months (including by earlier work with Claude). The replay's daily Sharpe of 0.49 on 41 days is below the expected best-of-many null (about 0.58-0.64).
- Held-trade model: a two-parameter model (intercept + current gain) scores 0.13779 against 0.14006 for the deployed ten-parameter one; the old-versus-new comparison flips sign with the weighting; readings of 10 % or lower were right 76 % of the time, not 92 %.

## 8. Historical profitability reconciliation (A02)

All tables reproduce. The Rs 14,415.94 gap between the two Summit controls is one Leader trade on 3 Nov, admitted or refused by one vote on a two-thirds crowd threshold; the Doc 150 control is the correct one and the isolation fix is real. Could the live application have earned these figures? The saved evidence says no: see item 4 of the summary. The +24,039.71 of 18 Dec belongs to a trade the live account had already taken for +5,102.50; the replay had chosen a different owner.

## 9. Execution and transaction-cost reconciliation (A03)

Lot 65, whole-lot affordability, intraday carry and the fee formula check on all 1,948 study trades with zero mismatches; rates match the published schedule (Rs 20 an order, 0.03553 %, Rs 10 a crore, 18 % GST, 0.003 % stamp, 0.15 % STT on sale). Not verified: the freeze quantity (3,510 in config.py:51 against a bulletin reading 1,755; effect at most Rs 2,266 over 41 days); the brokerage assumed is one broker's while the feed is another's; no contract notes. Order size exceeds top-of-book on 74 % of entries and 70 % of exits; where measurable the sweep costs about 4 basis points a side. Nobody has counted how many stops, locks or lot counts change on a quote basis.

## 10. 21 December (A05)

- All four accounts and conductor_s17: identical three trades, -14,446.25 gross.
- A (09:21 Breakout put, won): fallback; the entry model had one path. It was also the eligible trigger closest to a decline: only the warm-up stood in the way.
- B (09:58:59 put refused by "cheaper"): the rule compares with the account's last sale of that contract with no time limit, rests on six hindsight trades (its own placebo passes 16 of 40 random removals), and contradicts the owner's re-entry rule in paper.py:686-721. This rule is from the 15 Dec Summit stack, not from ChatGPT. Breakout alone made +49,796.50 gross on the day; accounts without the rule (conductor_alpha, conductor_four, conductor_m) ended at Rs 1,49,796.50. One day proves nothing either way.
- C (09:59:36 Leader call, -16,536): kept by the safeguard on a +4.55 fifteen-second bounce against a 22.75-point adverse minute and peers 0/3. With the safeguard removed it is still kept: 9 of 13 paths cleared cost, and neither failure pattern fired. No single reasonable change declines it; the same pattern on 18 Dec was a winner.
- D (10:09:48 Opening range put, -9,366.50): the +18 % lock missed by Rs 0.31 on the print basis. An ask basis flips arming in 2 of 33 archive trades, one each way, so the basis is not the cause; the cause is that nothing acts between -10 % and +18 %. In the archive this trade is atypical: none of 84 trades that reached +18 % closed negative.
- E (rest of session): seven pool triggers all day, none after 11:11:39. The quiet was absence of source proposals. Three of the four refusals turned away trades that then won.

## 11. Advanced Entry teardown (A04)

Sound mathematics, no look-ahead, fails safe, good logging. But: zero declines ever; never evaluated on the 43 or the 32 (the lagged quotes exist only in tapes); safeguard fires on noise; thresholds at chance; 36 of 237 archive trades (9 of the 32 runners) trigger before it can evaluate. Structurally it can refuse only an unprotected, fully evaluated, three-way-confirmed trigger; in saved data that set is nearly empty and its one live example (10:31:47, blocked upstream) went +7,381 in three minutes. Verdict: IMPLEMENTED BUT UNVALIDATED, and as written unlikely to remove a meaningful share of non-movers.

## 12. Exit system teardown (A05)

From 237 archive trades: of 85 losers, 43 never reached +3 % (59 % of loss rupees) and 52 closed at -10 % or worse (86 %). Only 8 of 136 trades that reached +10 % closed negative. 65 of 152 winners had been -5 % or worse first and carry 47 % of the money won, so tightening stops cuts them. The losses are trades that never work, not winners given back; profit protection is not where the money is. Plan changed 10 trades in 41 days; Pressure fired three times. Pressure's "must be losing" condition is supported by the data (across 11 winning-and-agreed turns, selling realised about Rs 99,000 against Rs 3.12 lakh from holding).

## 13. Probability system teardown (A06)

The pipeline reproduces exactly and the walk-forward is clean. The labels are winners under a replayed policy (64 % winners); the live account closed 179 trades from 9 Nov to 21 Dec with 41.9 % gross winners. So the displayed base rate describes a replay, not the account. Reliable above 80 %; about 10 points high between 30 % and 60 %; over-confident at the low end. Thirteen probability-like displays exist (inventory in A06); the held estimate, the Advanced Entry path counts and the LIVE score estimate three different things and none is a win probability for the live account.

## 14. The six LIVE factors (A07, A08)

| Factor | Points | What it really measures | Outcome test | Verdict |
|---|---|---|---|---|
| AVWAP | 15 | Position of 8 premiums and futures against session and swing lines | The Side Watch precursor failed the repo's own 38-day test (sidewatch.py:22-24); additions untested | IMPLEMENTED BUT UNVALIDATED; never run live |
| Nifty stocks | 20 | Last-minute breadth (12.6 : 2.6 : 1 weighting), economically the futures move again | None | Same; "all 50 live" rests on a dummy-login test |
| Order flow | 30 | 10-second difference of five-level queue imbalance on a snapshot arriving under once a second | On the 21 Dec tape: tracks the past 10 s of the index (+0.40), not the option's next 30-180 s (hit rate 0.49-0.51). Earlier owner studies found no edge | Misnamed; not informative on the one day tested |
| Open interest | 12 | Fixed-convention sign of OI change, 1.5-4 minutes old | Contradicted by docs/131 and the 3 Dec bench | Unvalidated convention |
| Support/resistance | 15 | Touch-and-depart events; fires on noise; median contribution 0.56 points | None | Nearly inert |
| Seller pressure | 8 | Fixed-strike skew change | None | Cannot identify sellers; mostly the index moving along the smile |

All six are display-only (verified: no engine module reads them). The engine's peer basket is 14 names (61.36 % weight, 48 % of it banks); with Bank Nifty and Fin Nifty the three "peers" are close to one bank factor.

## 15. Consolidated score (A09)

Arithmetic correct (P 67.86, N 4.99, M 14; the other 13.15 points are covered but unspent). Weights, about 15 saturation scales and 5 thresholds are unfitted. A strong grade needs 75 covered points, best bid covering the whole all-in quantity (true at 29.5 % of archive exit instants, 3 of 62 above 1,000 units; 42-52 % of seconds for ATM contracts on 21 Dec), a completed AVWAP sequence, P > 3(N + M), and the whole interval beyond 35. The interval moves only the missing points and treats every observed reading as exact. Evidence disappears for a held strike three steps from the money.

## 16. Market microstructure models (A08)

None of the six supplied models was implemented in the 19-21 Dec work. A Kyle-lambda reading from 8 Nov exists (apex/quant/micro.py:105) and feeds no decision. Almgren-Chriss and Avellaneda-Stoikov do not apply to a one-shot liquidity-taking buyer. Roll / effective spread and square-root impact are the relevant ones, for the executable exit price; impact is negligible at Rs 1 lakh and decisive for the compounded crore figures. Glosten-Milgrom is useful as intuition for spread widening, not as an estimator here. The feed gives throttled five-level snapshots and no trade tape with sizes per side, so true order-flow imbalance (Cont, Kukanov and Stoikov 2014) can only be approximated.

## 17. UI and commentary (A09)

Preserved: line endings, section order, Side Watch position; the new panel is collapsed inside the position band. Weak: factor cards lead with a unitless reading so an 8-point factor at "+100" looks like the 30-point one; a two-decimal score sits beside a real percentage; the readout is three paragraphs (the owner's rule is badges, not paragraphs); screenshots predate the final code. A trader cannot answer "is support deteriorating?" or "is the option failing to respond?"; "data missing?" is answered well.

## 18. Latency and tick integrity (A10)

All seven step-time figures reproduce. In ChatGPT's favour, and not presented by it: on mains power only, the over-300 ms rate fell from 1.29 % to 0.22 %, five times below the lowest of eleven mains days in December; at matched burst sizes (21-35 fills) the book phase fell from a median of about 1,130 ms to 315 ms; the cache diff was read hunk by hunk with no correctness bug found. Against: 18 Dec's stalls came on bursts of 48-63 fills and 21 Dec's largest was 35, so a 60-request burst could still approach a second; the synthetic bench understates live cost about tenfold; 263 of 456 slow steps on 21 Dec were the once-a-second phase the patch did not touch; "0 dropped" is the local recorder queue, and the feed carries no sequence numbers, so broker-side loss is unknowable; torn table rows are handed to the engine as read. Zero dropped synthetic packets, zero broker drops, zero missed decisions, zero stale observations and unchanged latency are five different claims; only the first has evidence.

## 19. Document 156 (A05)

Status: 0 of 42 finished, as stated. The harness is disciplined (private accounts, hash pins, parity checks, no look-ahead found). But: the "Bounce" exit's discriminator is known before entry, so it is an entry veto in disguise; its 15 s and 30 s times come from one trade; results156.py:282 forces 21 Dec into the final sample; the planned sample cannot test Lock or Re-entry (too few cases). Verdict: IMPLEMENTED BUT UNVALIDATED; the three rules are each inspired by one trade of one day.

## 20. References

Cont, Kukanov, Stoikov (2014), "The price impact of order book events", J. Financial Econometrics. Stoikov (2018), "The micro-price", Quantitative Finance. Kyle (1985), Econometrica. Glosten and Milgrom (1985), J. Financial Economics. Roll (1984), J. Finance. Almgren and Chriss (2000), J. Risk. Avellaneda and Stoikov (2008), Quantitative Finance. Kaminski and Lo (2014), "When do stop-loss rules stop losses?", J. Financial Markets. Bailey and Lopez de Prado (2014), "The deflated Sharpe ratio", J. Portfolio Management. White (2000), "A reality check for data snooping", Econometrica. Adams and MacKay (2007), "Bayesian online changepoint detection". Wald (1945), sequential tests. Several of these were cited by the reviewers from memory; volume and page details should be checked before publication. Fee schedule and freeze-quantity sources are listed in A03.

## 21. Proposed solutions (design only; full formulas and pseudocode in the appendices)

**Correctness and accounting**
- P1. One `executable(side, qty, snapshot)` function (sweep of visible levels, freshness and alignment checks, "unknown" when depth is short) used for the decision, the booking and the capital carried, with charges deducted from capital. Replaces D1-D4. Validation: a shadow ledger beside the present one for 20 sessions; count decision flips. Reject if flips are immaterial and the cost in step time is not. (A03 section 6)
- P2. Engine-side signal journal: every source proposal, taken or refused, with the refusal reason, raw inputs of every reading, executable prices, and forward marks at 1, 3, 5, 10, 15, 30 minutes. This is the precondition for validating anything else here. (A09, A04)

**Entry (A: will the premium run; B: thesis intact but premium unattractive; C: bounce or continuation)**
- P3 (A, B). Two-barrier first-passage reading. With premium drift taken as zero and premium volatility s = |delta| x sigma_F (realised, per root-minute) over the book's real holding time T, executable friction F, target +a and stop -b measured from the executable entry: probability of touching +a before -b is (b + F)/(a + b) in the driftless limit, with the finite-horizon series in A04 section 7. It answers "is this contract too expensive for the movement available?", which is question B; it does not predict direction. Reject if, on the journal of P2, it does not separate non-movers from runners walk-forward.
- P4 (C). Premium efficiency at the trigger: e = (change in executable premium) / (delta x dF + 0.5 x gamma x dF^2) over 15 s, 60 s and 180 s, with a dead-band of one spread. A bounce shows premium up on a short window with e below 1 and falling on the longer windows while the underlying has moved against; continuation shows e near or above 1 on all three. Replaces the one-spread uptick safeguard. Validation on P2's journal; the earlier studies in this repository make a null result likely and that must be accepted if it comes.

**Exits (F: non-mover; G: protect without killing runners)**
- P5 (F). Thesis-invalidation by sequential evidence instead of a clock: a CUSUM on the residual r_t = dP_t - (delta dF_t + 0.5 gamma dF_t^2 + theta dt), started at entry, exit when it crosses a boundary fixed in advance AND the underlying has not moved against (so the option, not the view, has failed). No universal timeout. The owner's earlier test (selling flat trades at minute 10 destroyed six big wins) is the benchmark it must beat.
- P6 (G). Volatility-scaled floor that only ever rises: once executable gain exceeds k times the premium's own 5-minute range, floor = entry + friction; trail distance in units of that range, not a fixed 10 %. Kaminski and Lo show price-only trails add nothing without momentum in the traded series; so P6 is conditional on P4/P5 information and should be rejected if it cuts any of the 32 runners in a walk-forward.

**Seller pressure (D)**
- P7. One-minute conjunction on the chain: OI down on the written side AND premium residual positive after delta/gamma AND traded volume up. Labelled "covering" only when all three hold. docs/131 makes rejection the likelier outcome. (A08 section 7)

**Opportunities refused by Summit (E)**
- P8. From P2's journal, a standing table per Summit rule: signals refused, how many then won, money turned away, with a placebo (random removals). The "cheaper" rule is the first candidate: no time limit, six hindsight cases, contradicted by the owner's own re-entry rule. No rule should be changed on 21 Dec alone.

**Combining evidence (H)**
- P9. Collapse the six factors to at most three driver readings (underlying direction; option response given the underlying; liquidity), residualise each on the futures return, and only after about 200 journalled signals fit a shrunk logistic on those three with a date-wise walk-forward; until then show counted records, not a score.

**Probability, UI, performance**
- P10. Replace the ten-parameter held model by intercept + current executable gain, joined continuously at second 60, with the band shown and the label "of replayed trades" until live labels exist.
- P11. Lead cards with points and coverage; replace the best-bid gate by a sweep-cost reading; badges in place of paragraphs.
- P12. Persist Advanced Entry's tape; build save snapshots off the engine thread; restart and log the observer; feed gap accounting from exchange timestamps.

## 22. Prioritised roadmap

1. Stop the leftover replay processes and decide whether the next launch runs the 21 Dec code, the evening code, or the account frozen on 18 Dec; decide whether the observer's second connection is on (APEX_NIFTY50=0 turns it off, breadth_live.py:176). These are the owner's decisions.
2. P2, the engine-side signal journal. Nothing else can be validated without it.
3. P1, one executable price everywhere, as a shadow ledger first.
4. Freeze one account definition and leave it; every new rule to a shadow.
5. P8 rule table, then P3/P4 on the journal. Everything else after.

## 23. Validation and acceptance criteria

Frozen rules; 30-115 sessions depending on the true edge (A06); pre-registered metrics: day count up/down, losing trades, net after P1 pricing and charges, result without the best three days; trade-clustered intervals; a same-pass control account; no reuse of 21 Oct-18 Dec as evidence; a change is accepted only if it wins on changed trades with the best case removed.

## 24. Remaining uncertainty

Whether the owner instructed the live change. Anything needing a tape or a replay: the 43/32 counterfactual, the standalone 3 Nov control, Pair/Trio wiring, depth alignment against raw ticks. Broker tolerance of the second connection. Exchange OI cadence and the freeze quantity from primary documents. Behaviour of all evening code in a live session. Tests and Node suites were not run, by instruction. One-day tape findings (order flow, seller pressure, depth) are exploratory.

## 25. Questions ChatGPT must answer

1. Quote the owner's instruction that made the new policy the default live account on 21 Dec.
2. Why were replays run on the trading machine between 12:02 and 15:49 on 21 Dec, and why were two processes left alive?
3. On what data were the safeguard and the 1/3, 1/2, six-path, 3-minute, 90-minute choices fixed? Show the null rates.
4. Why is "net at quotes" the headline and the account's own result with fees not shown?
5. Why is the 28-day replay-against-live comparison absent from a document about profitability?
6. Why does section 15 not mention that Side Watch failed its own outcome test?
7. Which of the six factors has any outcome evidence?
8. Why does the entry journal live in a browser tab?
9. What is the plan for the late take and the last-price basis (D1-D3)?
10. Which code will run at the next open, and has that exact tree been run end to end?

## 26. Handoff summary for ChatGPT

Your numbers are right and your caveats are mostly written. The conclusions drawn from them are too generous, the yardstick is in-sample and does not match the live account, the entry veto cannot do the job it was built for, and half of the new dashboard has never run. Do not add factors. Build the engine-side journal and the single executable price, freeze the account, and let the next 30 sessions be the evidence.

---

## Direct answers to the 22 questions

1. **Improved the system?** Operationally yes, in part (burst handling, logging, an isolated control). In trading results: no evidence.
2. **Demonstrated:** lower book-phase time at matched burst sizes; the calibration-leak fix; exact, reproducible study records; a correct fee model.
3. **Cosmetic or informational:** the six-factor score, AVWAP expansion, 50-stock observer, entry review, the held-trade display.
4. **Unsupported or misleading:** see section 5.
5. **Advanced Entry mathematically sound?** The option mathematics, yes. The decision rule, no.
6. **Likely to prevent a meaningful share of non-movers?** No.
7. **Capable of preserving the runners?** Yes, trivially, because it almost never declines.
8. **Why no change on 21 Dec?** One trigger was in warm-up; the other two were protected by a one-spread uptick, and even unprotected would have been kept.
9. **Doc 156 rules defensible?** Lock and re-entry are reasonable ideas; all three are fitted to one day; "Bounce" is an entry veto in disguise. Unvalidated.
10. **Still wasting information?** It records far more than it uses, but earlier tests in this repository found most of that information has no edge. The waste that matters is not journalling refused signals.
11. **50 constituents in decisions?** No. Dashboard only; decisions use a 14-name basket.
12. **Six scores informative?** Not shown for any. One day of tape says the largest (order flow) is not.
13. **Double counting?** Only numerical over-allocation is prevented.
14. **Probability calibrated enough to guide?** Above 80 % yes, for the replayed policy. Elsewhere no, and it does not describe the live account.
15. **Historical figures realistic under all-in execution?** No.
16. **Exits protect accumulated profit?** Mostly yes already (8 of 136 trades that reached +10 % closed negative). The losses are trades that never worked.
17. **Latency evidence sufficient?** For the 21 Dec code, encouraging but confounded. For the code now on disk, no evidence.
18. **Biggest weakness?** No demonstrated edge on unseen days, judged with a replay that does not match live.
19. **Five priorities:** section 22.
20. **Strongest new approach:** the engine-side journal of every signal with forward marks, then premium efficiency (P4) and the sequential thesis-failure exit (P5) tested on it. The journal is the unglamorous part and the one that matters.
21. **Retain unchanged:** the fee model, the same-pass control and isolation fix, per-step tail logging and per-pass caches, fail-closed handling of missing data, Pressure's "must be losing" condition, the candour of the documents.
22. **What would change these conclusions:** 30 or more frozen sessions in which the live account matches its replay and is ahead after P1 pricing; a walk-forward on the journal in which any factor or the entry model separates winners from losers; a quoted owner instruction for the 21 Dec change.

## Frank assessment of ChatGPT's work

Exceptionally well: bookkeeping, reproducibility, disclosure of its own negative results, withdrawing its first recommendation when a better test contradicted it, conservative handling of missing data. Inadequately: validation (an unfitted veto and a six-factor score shipped with no outcome test), and judging everything against an in-sample replay. Misunderstood: that more evidence families mean more information, when most are the same futures move seen six ways; and that a runner safeguard can be a one-tick test. Overlooked: the replay-against-live gap, the last-price basis of every decision, the late take's pricing, the repository's own earlier negative results on Side Watch, order book and open interest, and the state it left the machine in.

A note on fairness: the Summit rules that this work is measured against, including the "cheaper" rule that cost 21 Dec and the late take's pricing, were built before 19 December in earlier sessions with Claude, and were themselves chosen in hindsight. The criticism of in-sample yardsticks applies to that work equally.

---

# APPENDICES

The ten specialist reports follow in full. Each was produced read-only. Scratch-script names inside them refer to the reviewers' own working files, which are not part of this document.


---

# Appendix A01: Architecture, account routing and governance facts

## A01 | Production architecture and account routing (audit of Doc 162, sections 01-03 and wiring claims)

Auditor: Agent 1. Read-only. Nothing in D:\ApexOptions was changed; no project module was imported or run.
My own scratch scripts (JSON/CSV readers, SHA-256, a re-implementation of the code hash) are in
`...\scratchpad\audit162\a01\` (j.py, b.py, c.py, h.py).
All file:line references are to the working tree as it stood at about 23:20 IST on 21 Dec 2026.

---

### 0. The ten facts that matter most

| # | Fact | Evidence |
|---|------|----------|
| 1 | The account named `conductor` on 21 Dec ran the new combined policy (Advanced Entry + Plan + Pressure) on top of the 18-Dec Summit rules. Three independent sources agree. | launcher `run_apex.py:89-96, 956-957`; `data/logs/engine.log:15734, 15741`; three `management` rows in `data/paper/conductor_2026-12-21.jsonl` with `features: ["entry","plan","pressure"]` |
| 2 | The new policy changed nothing on 21 Dec. `conductor`, `trial_summit`, `trial_entry`, `trial_plan_pressure` and the older shadow `conductor_s17` hold the same three trades, same prices, same units, same Rs 85,553.75 close. All three fills were `plan: "source"`; zero `entry_declined`; one `opposing_turn` that did not arm. | `data/paper/2026-12-21.json` books; the five `*_2026-12-21.jsonl` journals |
| 3 | The live account's behaviour was changed between the 18 Dec close and the 21 Dec open, default-on, by files last written 02:29-04:56 IST on 21 Dec (engine started 08:47:48). The owner's 17 Dec intention to leave the account unchanged for 15-20 sessions is recorded in `apex/config.py:437`. Doc 151 line 5 says the change was made "after the owner's instruction" but quotes no instruction; `config.py:712-713` (the comment on the new switch) carries no owner attribution, unlike every earlier live change in that file. Doc 150 line 15 (written by the same author the day before) says "I would keep the present Summit selection for now." | see section 4 |
| 4 | The code tree fingerprinted by Doc 162's manifest is NOT the code that traded on 21 Dec. Engine start hash on 21 Dec: `4c99e0e71700`. Same hash recomputed on the current tree: `ae4a331e58c8`. `engine_main.py` (20:20), `feed_breeze.py` (21:02), `gateway.py` (21:05) and others were edited after the close. The current tree has never run a live session. | `engine.log:15731`; my scratch re-implementation of `feed_core.source_hash` (`apex/feed_core.py:280-297`) |
| 5 | The next live launch will, by default, hand the broker session token to a new child process that opens a second socket connection to the broker and joins 50 candle rooms. This path has never run against the real broker. | `apex/feed_breeze.py:685-701` (new), `apex/breadth_live.py:172-188, 131-147`; default `APEX_NIFTY50` = on (`breadth_live.py:176`) |
| 6 | Two replay processes from the Doc 151/156 study are still alive on this machine: controller PID 18388 (`research/audits/doc151/history.py --continue-after 12248`, started 13:38:38 on 21 Dec, still writing `history_health.json` at 23:19) and worker PID 16932 (`worker156.py ... 2026-11-03`, started 14:47:13, suspended in memory since 15:49). Replays ran 12:02-15:49 IST on 21 Dec, alongside the live engine. I did not touch them. | Windows process list (read-only query); `data/replay/batch/doc151/events.txt`, `pause`, `history_health.json` |
| 7 | All pre-existing Summit rules were still in force under the new policy: `rest_brk` on, level check for every book on, `iv_line` off, `late_take` on. | `engine.log:15737-15740`; `summit_policy.py:157` (`super().__init__(day, book_order, "summit", name)`); `summit.py:70-80`; `conductor.py:1642` |
| 8 | The 15 Dec safety net (if the Summit account cannot be built, fall back to the plain account so the day is not left without an account) is bypassed on the new path. | `conductor.py:1771-1773` returns `ManagedSummit(...)` before the `try:` at 1774 |
| 9 | Pressure's signal source `summit_turn` is a one-position paper book. While it holds its own trade (up to 30 minutes) it cannot emit another turn, and it emits nothing before 09:30. | `council/summit_turn.py:38-45` (`if pos is not None: ... return self._exit`), `:44` (`i < 900`); `summit_policy.py:298-299` |
| 10 | Advanced Entry cannot evaluate anything for about the first 19 minutes of the session or after any restart (its 90-minute tape is not persisted). The account's first trade on 17, 18 and 21 Dec was the Breakout at 09:21:00 each day, inside that blind window. | `summit_entry.py:104-128, 246-249`; `engine_main.py:355-362, 520-529` (warm state saves `summit_clock` only); `data/paper/2026-12-17/18/21.json` |

---

### 1. What actually runs on a normal live launch (from the code, not the documents)

Legend: **LIVE** = default on a plain `py -3.13 run_apex.py live`; **ENV** = only with an environment override;
**RESEARCH** = replay/comparison only; **DORMANT** = present, not reachable by default.

#### 1.1 Launch and configuration precedence

1. `run_apex.py:956-957` — for `live` and `preflight` only, `live_policy_defaults(os.environ)` runs.
2. `run_apex.py:89-96` — if neither `APEX_SUMMIT_FEATURES` nor `APEX_SUMMIT_COMPARISON` is in the environment,
   `env.setdefault("APEX_SUMMIT_LIVE", "entry_plan_pressure")`. **LIVE, default-on.** `setdefault` means an existing
   value wins.
3. `run_apex.py:99-102` — every child process of a live launch gets the same default.
4. `apex/config.py:714-716` — `SUMMIT_LIVE_PARALLEL` is true only when `APEX_SUMMIT_LIVE` is exactly
   `"entry_plan_pressure"` and neither override is present.
5. `config.py:720` — `SUMMIT_FEATURES = "entry_plan_pressure"` in that case.
6. `config.py:726` — `SUMMIT_ENTRY_ENABLED` true. `config.py:732-733` — registers the signal book `summit_turn`
   (a copy of `rev_fbreak`'s parameters, `twin=True`). `config.py:737-739` — registers `trial_summit`,
   `trial_plan_pressure`, `trial_entry` as copies of `conductor_s17`'s parameters with `shadow_policy="summit"`.
7. `run_apex.py:973-976` — `live` runs `config_gate()` (the general config self-check) then `supervise("live", ...)`.
   The Summit-specific `summit_preflight` (`run_apex.py:714-743`) is only part of the optional `preflight` command;
   it is NOT run by `live`.

Precedence traps (all verified in code):

| Environment | Result for the account named `conductor` | Comparison accounts | Class |
|---|---|---|---|
| nothing set (normal launch) | ManagedSummit, features entry+plan+pressure | trial_summit, trial_plan_pressure, trial_entry | LIVE |
| `APEX_SUMMIT_LIVE=0` (or any other text, including a typo) | plain Summit (AdaptiveConductor "summit") | none; no error, no warning from `live` | ENV |
| `APEX_SUMMIT_FEATURES=<set>` | ManagedSummit with that one feature set (could include `clock`) | none | ENV; nothing restricts this to replay |
| `APEX_SUMMIT_COMPARISON=1` | plain Summit | seven `trial_*` accounts + `edge_clock` + `summit_turn` | RESEARCH |
| `APEX_SUMMIT_COMPARISON=entry` | plain Summit | trial_plan_pressure, trial_entry, trial_entry_plan_pressure | RESEARCH |
| `replay`, `sim`, `learn`, `report` commands | plain Summit (no default applied) | none | by design |

So the same name `conductor` is the combined policy in live and the original Summit in every replay and study.

#### 1.2 Execution flow, hop by hop

| Hop | What happens | Where | Status |
|---|---|---|---|
| Market data | Breeze websocket ticks and depth; a REST poller for whole-chain OI (500 calls a day) | `apex/feed_breeze.py` (`run` at ~693, `hook`, poller) | LIVE |
| New: breadth observer | A daemon thread in the feed process spawns `python -m apex.breadth_live` at idle priority, pipes it the broker user id and session key over stdin, and that child opens its own socket to the broker's candle stream | `feed_breeze.py:685-701`; `breadth_live.py:172-204, 131-169` | LIVE by default at the NEXT launch; never run live; off with `APEX_NIFTY50=0` |
| Shared state | The feed writes a fixed shared-memory table; the engine reads a snapshot each step | `engine_main.py:649` (`self.t.snapshot()`) | LIVE |
| Features | `m.push` (ring buffers), `flow.update`, spot guard, Greeks every 0.25 s, the context dictionary | `engine_main.py:651-665, ~700-850` | LIVE |
| Summit inputs | futures tape and option chain history for the Summit rules | `engine_main.py:828-835` | LIVE (since 16 Dec) |
| New Summit inputs | `SpotClock.observe` (`:659-662`), `Peers.update` -> `ctx["summit_peers"]` (`:840-843`), `EntryTape.update` -> `ctx["entry_tape"]`, plus `entry_snap`, `entry_fid`, `entry_greeks` (`:844-846`) | `summit_policy.py:14-114`; `summit_entry.py:104-128` | LIVE from 21 Dec, in-session only |
| Source-book signals | every non-conductor book steps first: council books through `_council` (`engine_main.py:2244-2257, 2559`), paper books through `check_exit` then `_entry` (`:2258-2283`) | `run_books`, `engine_main.py:2217-2285` | LIVE |
| Pending orders | a signal becomes `book.ctl["pending_entry"]`; it fills on the first print after the trigger at the option's last traded price | `paper.py:1356` `request_entry`, `:1404-1497` `try_fill_entry`, `:1499-1500` `open_trade` (`px = opt["ltp"]`) | LIVE (`FILL_NEXT_PRINT = True`, `config.py:152`) |
| Live account step | after all books: `_conductor_step` -> `self.conductor.step(cb, books, ctx)` | `engine_main.py:2286-2294, 2344-2370` | LIVE |
| Shadow accounts | then every shadow conductor steps on its own Book, in registration order | `engine_main.py:2295-2302` | LIVE |
| Conductor eligibility | `_fired` (pool members whose `pending_entry.t == now`, `conductor.py:778-793`); branch A holding, B owner pending, C flat (`:506-601`) | `conductor.py` | LIVE |
| Per-trigger checks, in order | 1 delta line (`:612`), 2 filler bench (`:613-614`), 3 register rule / pool guards (`:615-631`), 4 `admit` (`:633`) | `Conductor._check`, `conductor.py:603-634` | LIVE |
| Regime admission + Summit rules | `_summit_admit`: `regime_admit` (with the level check for every book from 18 Dec, `:1642-1650`) then `summit.refuse(..., summit.rules_for("summit", day))` (`:1659-1660`) | `conductor.py:1633-1666`; `summit.py:70-80, 417-547` | LIVE |
| Advanced Entry | `ManagedSummit._check`: runs the parent check, then `_entry_record` -> `summit_entry.decision(ctx, key, cash)`; a veto is returned only if the trigger was otherwise eligible | `summit_policy.py:225-233, 177-197`; `summit_entry.py:187-266` | LIVE from 21 Dec |
| Claim | first eligible trigger sets `cb.ctl["owner"]` | `conductor.py:591-601` | LIVE |
| Paper fill of the account | `_await_fill`: when the SOURCE book's pending entry has filled, `_open` copies the source position and re-sizes it all-in on the account's own capital at the source's fill price | `conductor.py:795-834`; `_copy_position` `:42-54` | LIVE |
| Exit ownership | `ManagedSummit._open` stamps `exit_plan` (`plan_for`: only `apex_edge`/`spot_pb45` positions with `ep_type == "SPOT-PULLBACK"` and pullback data get `structure`/`premium`; everything else `source`), `plan_day`, `source_instance`, `entry_model`; logs `management` | `summit_policy.py:235-246, 122-128` | LIVE from 21 Dec |
| Exits, in order | 1 `_follow` — `source`: mirror the source book's exit (`conductor.py:836-892`); plan-owned: `paper.check_exit` on the account with the Filler's or Pullback's parameters swapped in (`summit_policy.py:248-264`). 2 `_risk_exit` when there is no underlying price (`conductor.py:538-539, 741-762`). 3 `_own_exit`: `late_take` first (`conductor.py:1605-1631`), then Pressure (`summit_policy.py:273-308`). 4 `_takeover` (never applies under Summit: its filler is tier 1, `conductor.py:1492-1496`) | `conductor.py:535-547` | LIVE |
| Pressure exit | needs: `summit_turn` filled THIS step on the opposite side; held bid fresh and below the entry ask; two of three peers against. Arms `pressure_at`; a later step sells at the TOP bid for the whole quantity if `liquid()` passes, between 1 and 5 seconds after the signal | `summit_policy.py:284-308`, `liquid` `:131-150`, close at `o["bid"]` `:295` | LIVE from 21 Dec; never fired live |
| Accounting | `close_trade`: gross rupees = (exit - entry) x units, added to the book's capital; no charges | `paper.py:1797-1804` | LIVE |
| Persistence | priority-book changes and pressure arm/clear queue an async save (`engine_main.py:2288, 2303-2306, 2316-2318`); warm state pickled every few minutes (`:520-537`); Summit futures tape every 20 s (`:2381-2389`) | | LIVE |
| Per-fill depth record | `live_buy` / `live_sell` snapshots for the four accounts | `conductor.py:490-501, 1738-1755` | LIVE from 21 Dec, record only |
| Forecast isolation | the held-contract sample for the forecaster comes from `trial_summit`, not `conductor`; auxiliary books skipped | `engine_main.py:1590-1594` | LIVE from 21 Dec |
| Dashboard evidence | `publish()` builds the state; `_conductor_view` adds `parallel`, `alignment`, entry-input health (`engine_main.py:2391-2426`); `_summit_odds` display (`:2773-2778, 1426, 2883`); `attach_quotes` enriches published copies only (`:2960-2962`, `dashboard_evidence.py:12-59`); `blob.write_state` (`:2963`) | | display only; the `alignment`/`attach_quotes` code is post-close |
| Gateway | serves state and `static/live/*.json` (now also `side_watch`, `nifty_breadth`) | `gateway.py:275, 285, 295` | display only |
| LIVE score, entry review | computed in the browser (`apex/static/insight*.js`, `insights.js`); the engine reads none of it | grep: no engine module reads `nifty_breadth`, `insight*` or the alignment view | display only |
| Engine-side entry review | 60 s and 180 s mark-outs logged as `entry_review` | `summit_policy.py:204-217` | diagnostic only |
| Nightly learning | `learn` excludes `SUMMIT_AUXILIARY` from challengers and the SPRT list | `learning.py:776, 887` | LIVE |

Dormant / research-only on a default launch: `edge_clock` and the Clock feature (`config.py:730-731`), the seven-way
`trial_*` set, `trial_entry_plan_pressure`, everything under `research/audits/doc156` (lock, re-entry, bounce).

#### 1.3 Things the flow makes clear that the documents do not stress

- **An account never has its own fill.** It copies the source book's print price and time (`conductor.py:820-831`).
  The four "accounts" therefore share one pending order and one fill price by construction. They differ only when a
  rule refuses, a plan-owned exit fires, or capital has diverged. Identical results on 21 Dec are what the wiring
  guarantees on a day with no veto, no plan-owned trade and no pressure exit.
- **Entries fill at the last traded price, not the ask** (`paper.py:1500`). 21 Dec: Leader call filled at 102.00 with
  the ask at 102.50; ORB put at 123.40 with the ask at 122.15; the Leader stop printed 86.10 with the bid at 86.70
  (`data/paper/2026-12-21.json`, `conductor` trades). Doc 162 section 09 discloses the differences.
- **Advanced Entry is computed on every fired trigger, eligible or not** (`summit_policy.py:219-223, 229`), once per
  account that has the feature (`conductor` and `trial_entry` each call `decision` separately with their own cash).

---

### 2. Which policy the account `conductor` ran on 21 Dec

| Source | What it shows | Verdict |
|---|---|---|
| Launcher defaults | `run_apex.py:89-96` sets `APEX_SUMMIT_LIVE=entry_plan_pressure` for `live`; file last written 21 Dec 03:29:07 | combined policy is the default |
| Engine log, start of day | `engine.log:15731` start 08:47:48, code `4c99e0e71700`; `:15734` `LIVE PAPER champion=conductor conductor=entry_plan_pressure parallel=['trial_summit', 'trial_plan_pressure', 'trial_entry']`; `:15737` rule list `filler, rest_all, rest_lead, rest_any, or_open, crowd_won, crowd_lost, quiet_start, jump, cheaper, against, late_put, high_call, rest_brk, late_take`; `:15738-15740` rest_brk added, level check for every book, iv_line off; `:15741` `Summit features entry, plan, pressure`. One start, no restart that day (`supervisor.log`) | combined policy on top of the 18-Dec rule set |
| Account journal | `conductor_2026-12-21.jsonl`: 445 rows; 3 `management` rows each `features: ["entry","plan","pressure"]`, `plan: "source"`; 7 `entry_model`; 14 `entry_review`; 1 `opposing_turn` (10:12:41, `losing: false`, `agreed: false`); 0 `entry_declined`; 0 pressure events | combined policy ran; no feature acted |
| Saved books | `data/paper/2026-12-21.json` -> `conductor`: 3 trades with `entry_model`, `exit_plan: "source"`, `live_buy`, `live_sell`; capital 85,553.75 | same |

What the other three were (from `config.py:737-739`, `conductor.py:1758-1764`, and their journals):

| Account | Class built | Features | Journal evidence |
|---|---|---|---|
| `trial_summit` | `AdaptiveConductor(policy="summit")` — exactly the class and policy that `conductor` was on 18 Dec | none | 420 rows, no `management`, no `entry_model`; byte size equal to `conductor_s17`'s journal (44,854) |
| `trial_entry` | `ManagedSummit("entry")` | entry | 3 `management` rows `features: ["entry"]`, 7 `entry_model` |
| `trial_plan_pressure` | `ManagedSummit("plan_pressure")` | plan, pressure | 3 `management` rows `features: ["plan","pressure"]`, 1 `opposing_turn` |

Pre-existing rules under the new policy: in force. `ManagedSummit.__init__` passes policy `"summit"` to
`AdaptiveConductor` (`summit_policy.py:157`), so `summit.rules_for("summit", day)` applies `SUMMIT_RULES_ON` and
`SUMMIT_RULES_OFF` (`summit.py:70-80`) and `_summit_admit` applies `SUMMIT_LEVEL_ALL_FROM` (`conductor.py:1642`).
The journal confirms: 09:58:59 and 11:01:59 Breakout puts refused by the `cheaper` rule; 10:31:47 Filler refused by
the `filler` rule; 11:11:39 Leader call refused by `regime_admit` same-side-after-loss.

Earlier shadow accounts: still registered and stepped. Thirty-odd `conductor_*_2026-12-21.jsonl` journals exist with
15:49 timestamps. `conductor_s17` (policy "s17"): same three trades as the live account. `conductor_four` and
`conductor_alpha`: three Breakout puts, +Rs 49,796.50 gross (capital 149,796.50) — these two do not have the
`cheaper` rule. Their admission code is untouched by the new switch. What did change for every account, shadow or
not, is shared plumbing edited before the open on 21 Dec: `_copy_position` (`conductor.py:42-54`), the conductor log
handle (`:436-473`), `paper.entry_clock` (`paper.py:1066-1071`), `market.py` ring layout, `flow.py`, and the
photograph caches in `weather.py`, `weather4.py`, `weather5.py` (Doc 154's `changes.diff`). Those are claimed
behaviour-neutral; I could not run tests to confirm (read-only brief).

---

### 3. Claim ledger, Doc 162 sections 01, 02, 03

Confidence: H = checked directly in code and saved records; M = checked on one side only; L = could not check.

#### Section 01

| ID | Claim (atomic) | Controlling symbol / file:line | My check | Contradicting or limiting evidence | Verdict | Conf |
|---|---|---|---|---|---|---|
| 01-1 | The combined Advanced Entry + Exits + Pressure policy ran as `conductor` on 21 Dec | `run_apex.live_policy_defaults` 89-96; `conductor.live_conductor` 1767-1773 | three sources, section 2 | none | VERIFIED | H |
| 01-2 | on live market data with paper execution | `config.PAPER_ONLY` 31; feed.log 21 Dec | feed log shows a live session, 143 then 167 streams, 0 dropped | none | VERIFIED | H |
| 01-3 | Zero declines among three eligible triggers | `ManagedSummit._check` 225-233 | journal: 3 `entry_model` with status eligible (09:20:59 fallback, 09:59:35 keep, 10:09:47 keep), 0 `entry_declined` | one of the three was never evaluated (fallback, 1 path) so "zero declines among three" is really zero declines among two evaluated | VERIFIED WITH LIMITATIONS | H |
| 01-4 | All four accounts took the same three trades | `Conductor._open` 819-834 | books file: identical src, key, times, entry, exit, qty, pnl | identical by construction (shared source fill); also identical to `conductor_s17` | VERIFIED | H |
| 01-5 | Each lost Rs 14,162.77 under the ask/bid cost model | Doc 162 evidence `checks.json` journal.net.touch | gross -14,446.25 verified in the books file; the -14,162.77 is a model re-pricing I did not recompute (another auditor's area) | the realised paper figure is -14,446.25 | PARTIALLY VERIFIED (gross verified) | M |
| 01-6 | Plan + Pressure gained Rs 37,348.52 over same-run Summit across 41 dates; losing trades stayed at 85; median day fell Rs 2,906.41 | research/audits/doc150 | not my area | — | not assessed here | — |
| 01-7 | Steps over one second fell from six (18 Dec) to zero (21 Dec) in matching windows; the two dates had different workloads | `checks.json` performance | figures match `checks.json`; not recomputed | on 21 Dec an idle-priority replay ran on the same machine 12:02-15:49 (`events.txt`); the doc says only "background work" | VERIFIED WITH LIMITATIONS (as a recomputation claim) | M |
| 01-8 | The new LIVE score changed the display, commentary and browser-local entry evidence only; no authority to open, veto, size or close | `apex/static/insight*.js`; `engine_main._conductor_view` | no engine module reads the score, `nifty_breadth`, or the alignment view; `summit_odds.chance` is called only from display code (`engine_main.py:1426, 2883`) | none | VERIFIED | H |
| 01-9 | The entry check can refuse an eligible opportunity but cannot rescue a rejected one or initiate a trade | `ManagedSummit._check` 229-233 | veto returned only when `not refused`; no code path creates a trigger | none | VERIFIED | H |
| 01-10 | Exit Plan covers specific pullbacks | `plan_for` 122-128 | yes: `apex_edge` / `spot_pb45`, `SPOT-PULLBACK`, with pullback data | none | VERIFIED | H |
| 01-11 | The Pressure exit requires a separate event | `_own_exit` 298-308 | needs a same-step opposite fill of `summit_turn` | see finding F-6: the event source is blind while it holds its own trade | VERIFIED | H |
| 01-12 | On 21 Dec none of these changed a fill | journals | verified | none | VERIFIED | H |
| 01-13 | The richer dashboard arrived after those decisions | file times | `alignment.py` 19:53, `engine_main.py` 20:20, `insight*.js` 22:04-22:25, all after the 15:50 stop | none | VERIFIED | H |
| 01-14 | No evidence yet that the four-policy configuration raises profit or reduces losses consistently | — | consistent with everything I saw | none | VERIFIED (as a statement of absence) | H |

#### Section 02

| ID | Claim | Check | Verdict | Conf |
|---|---|---|---|---|
| 02-1 | Latest commit is `70318f4` from 14 December; later work is modified and untracked files | `git log`: HEAD `70318f4` ("13-14 Dec ..."); `git status`: summit.py, summit_entry.py, summit_policy.py, summit_odds.*, alignment.py, dashboard_evidence.py, breadth_live.py, option_swings.py, insight*.js all untracked | VERIFIED | H |
| 02-2 | A comparison with HEAD also includes earlier work by others; sole authorship cannot be certified from Git | true: `summit.py` (15-17 Dec) is untracked too | VERIFIED | H |
| 02-3 | Work sequence table (148-161 by date) | file times are consistent: `summit_turn.py` 20 Dec 00:55; `summit_policy.py`, `summit_entry.py` 21 Dec 02:29; `config.py` 02:47; `summit_odds.py` 03:14; `run_apex.py` 03:29; `paper.py`, `flow.py`, `market.py`, `table.py` 03:59; `weather*.py` 04:36-04:42; `conductor.py` 04:56; dashboard files 19:53-22:25 | VERIFIED WITH LIMITATIONS (times only; content attribution not checkable) | M |
| 02-4 | "21 Dec, before open: Advanced Entry, four concurrent accounts, persistence, fault checks" | present in code; tests exist as untracked files (`tests/test_summit_live_21dec.py`, `test_summit_entry_21dec.py`, ...). I could not run them | IMPLEMENTED BUT UNVALIDATED (in live terms: first ever live session was the same morning) | M |
| 02-5 | No historical replay or broker connection was used to prepare this document | cannot be proved either way. A replay controller from the earlier study was alive throughout (PID 18388) with its worker suspended | UNVERIFIABLE; note the live processes | L |
| 02-6 | The source manifest fingerprints the files reviewed | 110 of 110 paths in `evidence/source_sha256.csv` match the current files byte for byte (size and SHA-256); no listed file has a modification time after 22:53:59. The ZIP `output/162_ApexOptions_Independent_Review.zip` (20 entries, 22:55) carries evidence files identical to the repository copies | VERIFIED | H |
| 02-7 | (implied) the manifest identifies the reviewed system | it identifies the POST-CLOSE tree. The tree that produced the 21 Dec journal (code `4c99e0e71700`) is not preserved anywhere (no commit). Not listed although changed on 21 Dec and on the live path: `apex/engine/market.py`, `apex/engine/voice.py`, `agree.py`, `tradecard/*`, `decision_commentary.py`, `indpanel.py`, `static/voice.js`, all tests, the three `trial_*` journals, `engine.log`, `feed.log` | MISLEADING by omission (the doc's own caveat "hashes identify a snapshot" is correct but does not say the snapshot differs from what traded) | H |

#### Section 03

| ID | Claim | Controlling symbol / file:line | My check | Verdict | Conf |
|---|---|---|---|---|---|
| 03-1 | Owner constraints remain: all-in, option purchases, one position per account, no new blanket time exclusion, no automatic change of champion from a dashboard score | `Conductor._open` 821; `learning.challengers` 776 | all-in sizing unchanged; nothing new reads a score; no new time rule in the Summit path | VERIFIED | H |
| 03-2 | Summit draws from Leader `ts_c20_9y`, Opening Range `spot_orb45`, Apex Edge `apex_edge`, Noise Breakout `noise_brk`, Pullback Filler `spot_pb45` | `summit.py:28-29`; `engine.log:15735` | matches | VERIFIED | H |
| 03-3 | Order: source proposes; priority, availability, regime admission and Summit rules decide eligibility; then Advanced Entry may veto; then fill conditions; then management is assigned | `conductor.py:603-634, 1633-1666`; `summit_policy.py:225-246` | exact order verified (section 1.2). Two additions the doc omits: the delta line and the pool guards run before admission | VERIFIED | H |
| 03-4 | Table: default live names `conductor` = combined, `trial_summit` = original Summit, `trial_entry`, `trial_plan_pressure` | `config.py:717, 737-739`; `conductor.py:1758-1773` | verified in code and journals | VERIFIED | H |
| 03-5 | Table: frozen four-policy comparison names (`trial_entry_plan_pressure` = combined, `conductor` = original) | `config.py:718-725, 734-736` | verified in code; and the still-suspended replay's `pulse.json` lists exactly `conductor, trial_plan_pressure, trial_entry, trial_entry_plan_pressure` | VERIFIED | H |
| 03-6 | In the eight-policy study `conductor` is the original reference; `clock_plan_pressure` differs from `entry_plan_pressure`; Clock is absent from the default combined policy | `config.py:721-731`; `run_apex.py:726` (preflight requires `edge_clock` not registered) | verified | VERIFIED | H |
| 03-7 | The live launcher sets `APEX_SUMMIT_LIVE=entry_plan_pressure` by default when feature and comparison overrides are absent | `run_apex.py:89-96` | verified; it is `setdefault`, so a pre-existing `APEX_SUMMIT_LIVE` of any value also wins | VERIFIED | H |
| 03-8 | A saved champion name alone does not prove which policy ran | `data/learning/state.json` champion = "conductor" since 9 Nov | correct, and important: the champion record did not change on 21 Dec although the policy did | VERIFIED | H |
| 03-9 | The accounts share market observations but maintain separate balances, pending requests and positions | `paper.Book`; `cb.ctl["owner"]` | balances and positions: separate. "Pending requests": only the account's claim (`owner`) is separate; the pending order itself and its fill belong to the shared source book (`conductor.py:795-812`) | PARTIALLY VERIFIED | H |
| 03-10 | Only the lead owns champion alerts | `engine_main.py:2350-2369` | audio and the ENTRY/EXIT events only when `cb.name == self.champion`; shadow steps never call audio | VERIFIED | H |
| 03-11 | The intended forecast calibration reference is Original Summit | `engine_main.py:1590-1594` | verified: auxiliary books skipped; `conductor`'s slot is filled from `trial_summit` | VERIFIED | H |
| 03-12 | Comparison accounts are excluded from automatic promotion | `learning.py:776, 887`; `config.SUMMIT_AUXILIARY` 727 | verified | VERIFIED | H |
| 03-13 | Active settings can differ under an override | section 1.1 table | verified | VERIFIED | H |
| 03-14 | Trace pointers: `run_apex.py` 93-96, `config.py` 714 onward, `engine_main.py` 357-445, `summit_policy.py` | — | all four pointers land on the right code | VERIFIED | H |
| 03-15 | The 21 Dec journal records entry, plan and pressure together for each main-account fill | `summit_policy.py:244-245` | three `management` rows, each with all three features | VERIFIED | H |
| 03-16 | Existing session controls, strategy windows and risk exits still apply | `conductor.py:535-547` | order of exits unchanged for source-owned trades; plan-owned trades replace the source's exit with `paper.check_exit` under swapped parameters, by design | VERIFIED WITH LIMITATIONS | M |

Wiring claims elsewhere in the document that I checked:

| ID | Claim | Check | Verdict |
|---|---|---|---|
| 06-a | `summit_policy.liquid` can approve aggregate depth; `_own_exit` then supplies the top bid to `paper.close_trade` for the entire order | `summit_policy.py:137-150` (aggregate over five levels), `:295` (`o["bid"]`) | VERIFIED — a real inconsistency, correctly self-reported |
| 06-b | Existing risk and pending exits have priority over Pressure | `conductor.py:537-541`; `summit_policy.py:274-279` | VERIFIED |
| 11-a | The live lead configuration still uses Advanced Entry + Plan + Pressure | launcher default | VERIFIED |
| 11-b | "A 3 November work folder retains a running marker. That file alone cannot establish a live process" | the process IS alive: worker PID 16932 (suspended), controller PID 18388 (polling at 23:19) | MISLEADING (true sentence, but the checkable fact — the processes exist — was not checked or not stated) |
| 13-a | Four-account trade changes and transient pressure arming or clearing queue asynchronous saves | `engine_main.py:2212-2214, 2288, 2303-2306, 2316-2318` | VERIFIED |
| 13-b | A queued save can still be lost in an abrupt shutdown | async saver | VERIFIED (honest caveat) |
| 14-a | `dashboard_evidence.attach_quotes` enriches published copies only | `dashboard_evidence.py:12-59`; `engine_main.py:2960-2962` inside `_safe` | VERIFIED |
| 14-b | The primary feed keeps its earlier subscriptions | `git diff` of `feed_breeze.py`: 16 added lines, none touching subscriptions | VERIFIED in code; UNVALIDATED live |
| 14-c | A separate low-priority process requests one-second candles for the 50 constituents | `breadth_live.py:186-188` (IDLE priority), `:147` (join rooms) | IMPLEMENTED BUT UNVALIDATED (the doc says the synthetic observer used dummy access) |
| 16-a | Advanced Entry and Pressure peer checks still use the engine's own weighted basket plus Bank Nifty and Fin Nifty; the 50-stock display does not enter the trading formula | `summit_policy.Peers.update` 89-113 reads `engine.domino.eq_ids / eq_w`; no reference to `breadth_live` | VERIFIED |

---

### 4. Governance: what changed in the live account between 18 Dec and 21 Dec (facts only)

Recorded owner position: `apex/config.py:430-440` (17 Dec evening) — "The owner means to leave it unchanged for
15-20 sessions." The 18 Dec session was session 1 of that period. `engine.log` shows 18 Dec ran code `87c554b80cd9`
with the 14-rule Summit set and no feature line.

Changes that reached the live account `conductor` on 21 Dec, all default-on for a plain `run_apex.py live`:

| # | Change | File:line | Last written | Opt-in or default |
|---|---|---|---|---|
| G1 | Launcher sets `APEX_SUMMIT_LIVE=entry_plan_pressure` | `run_apex.py:89-96, 99-102, 956-957` | 21 Dec 03:29 | default-on; off with `APEX_SUMMIT_LIVE=0` |
| G2 | `SUMMIT_LIVE_PARALLEL`, feature set, three comparison accounts, `summit_turn` book | `config.py:712-739` | 21 Dec 02:47 | follows G1 |
| G3 | `live_conductor` returns `ManagedSummit` when a feature set is active | `conductor.py:1771-1773` | 21 Dec 04:56 | follows G1 |
| G4 | Advanced Entry veto on otherwise eligible triggers | `summit_policy.py:225-233`; `summit_entry.py:187-266` | 21 Dec 02:29 | follows G1 |
| G5 | Plan: the account, not the source book, exits eligible pullback trades | `summit_policy.py:122-128, 241, 248-264` | 21 Dec 02:29 | follows G1 |
| G6 | Pressure: an account-level sale at the top bid on an opposing `summit_turn` fill | `summit_policy.py:273-308` | 21 Dec 02:29 | follows G1 |
| G7 | The forecaster's held-contract sample for the live account now comes from `trial_summit` | `engine_main.py:1590-1594` | before open (file later re-edited 20:20) | follows G1 |
| G8 | Shared plumbing for every book and account (position copy, log handle, entry clock, market ring layout, photograph caches) | `conductor.py:42-54, 436-473`; `paper.py:1066-1071, 1107-1115, 1136-1150`; `market.py`; `flow.py`; `weather*.py` | 21 Dec 03:59-04:56 | unconditional |

Realised effect on 21 Dec: none on any fill (section 2). Potential effect on any other day: G4 can remove trades,
G5 and G6 can change exits.

Documents recording an owner instruction for this change:

- `docs/151_SUMMIT_ENTRY_FEASIBILITY_21DEC.md:5` — heading "Live selection after the owner's instruction". No quote,
  no date or time, and the page's own status line (line 3) reads "Version 1 frozen before the session · Performance
  untested".
- `apex/config.py:712-713` — the code comment on the switch reads "The live launcher selects Entry + Plan +
  Pressure." No owner attribution. Every earlier live-account change in the same file quotes the owner (lines 409,
  412, 415, 422, 430).
- `docs/150_SUMMIT_THREE_CHANGES_FULL_ENGINE_20DEC.md:15` — "I would keep the present Summit selection for now."
- `research/audits/doc151/README.md:11` — "The owner requested an early start on historical replays ... while four
  live applications are running. A serial head start was launched using `history.py` at 12:02 IST."
- I found no document that reconciles the change with the 15-20 session freeze, and none that mentions the freeze at
  all in Docs 148-162.

I cannot see the owner's conversation with ChatGPT, so whether the instruction was given is UNVERIFIABLE from the
repository. What the repository shows is: a recorded freeze, a recommendation the day before to keep the selection,
a launcher default changed about five and a half hours before the open, and one unquoted reference to an instruction.

One mitigating fact, stated fairly: the design keeps the frozen policy running untouched as `trial_summit`, steps it
on the same data, and points the forecaster at it. So the freeze period's record can still be read from
`trial_summit` from 21 Dec onward — but only if whoever reads the record knows to switch names on that date. The
series called `conductor` in `data/learning/days.jsonl` and in every live report is now a different policy.

---

### 5. Source manifest check (Doc 162 section 22)

- `research/audits/doc162/evidence/source_sha256.csv`: 110 rows. Recomputed size and SHA-256 for each: **110 match,
  0 changed, 0 missing.** No listed file has a modification time later than 22:53:59 on 21 Dec. Doc file itself is
  22:54:05.
- ZIP: `output/162_ApexOptions_Independent_Review.zip` (409,702 bytes, 22:55). 20 entries: `MANIFEST.sha256`,
  `READ_ME_FIRST.md`, `check_bundle.py`, `code_review.md`, the doc, twelve evidence files, one PNG, the PDF,
  `repository/verify.py.txt`. The twelve evidence files are byte-identical to `research/audits/doc162/evidence/`.
  (Read in memory; nothing extracted.)
- Limits of the manifest (section 3, row 02-7): it fingerprints the evening tree, not the tree that traded; it omits
  several files changed on 21 Dec; it lists only one of the four live account journals.
- Code-hash comparison: 17 Dec `e2d81b50cf96`, 18 Dec `87c554b80cd9`, 21 Dec `4c99e0e71700`, current tree
  `ae4a331e58c8` (my re-implementation of `feed_core.source_hash`: SHA-1 over `apex/**/*.py`, file name + NUL + bytes,
  sorted walk, first 12 hex digits).

---

### 6. Findings

#### F-1 | HIGH | The live account was changed inside the owner's recorded freeze window, with a new policy that had never run live, hours before the open
Facts in section 4. Not a code defect. It is a control failure in the research record: from 21 Dec the name
`conductor` no longer means the policy the owner said would stay fixed, and no document reconciles the two.
Minimal demonstration: `engine.log:15293-15297` (18 Dec, no feature line) versus `:15734-15741` (21 Dec, `Summit
features entry, plan, pressure`).
Self-challenge: is there a recorded instruction? One unquoted heading (Doc 151 line 5). Could be genuine. The
finding stands as "changed, and the authority for it is not evidenced in the repository", not as "unauthorised".

#### F-2 | HIGH | The current code has never run a live session, and the next launch starts a second broker connection by default
`feed_breeze.py:685-701` (written 21:02 on 21 Dec) starts `breadth_live.launch(self.breeze, self.day, stop)` in a
daemon thread before `self.build()`. `launch` reads `breeze.user_id` and `breeze.session_key` and pipes them to a new
Python process (`breadth_live.py:181-193`), which connects to `https://breezeapi.icicidirect.com` on the candle
stream path with the same token and joins 50 rooms (`:141-147`). Default is on (`:176`).
What is good: credentials travel over a private pipe, not files, arguments or environment; the child is idle
priority; failure is swallowed; the primary subscriptions are untouched; `gateway.py:285` blocks outside writes to
the breadth file.
What is unknown: whether the broker tolerates a second concurrent socket on one session during market hours, what its
per-session stream limits are, and whether a rejection or forced logout on the second socket can disturb the first.
Doc 162 section 14 admits "the synthetic observer used dummy access". 22 Dec is the weekly expiry (`engine.log:15733`,
weekly 2026-12-22), so the first live test of this path would fall on the highest-risk session of the week.
Also untested live from the same evening: `engine_main.py` (alignment view, `attach_quotes`), `gateway.py`.
Self-challenge: the Breeze SDK itself uses a separate socket for candle streams, so the broker's design allows a
second connection in principle. That lowers the likelihood, not the fact that it is unvalidated. Stands as
IMPLEMENTED BUT UNVALIDATED on the live feed process.
Smallest safe step (proposal only): launch with `APEX_NIFTY50=0` until the observer has been proven on a non-expiry
session, or prove it first from a separate login outside market hours.

#### F-3 | HIGH (operational) | Replay processes are still alive; replays ran during the live session
- PID 18388: `python -B research/audits/doc151/history.py --continue-after 12248`, created 21 Dec 13:38:38; it
  rewrote `data/replay/batch/doc151/history_health.json` at 23:19, so it is running and polling.
- PID 16932: `python -B research/audits/doc156/worker156.py ...\2026-11-03_1797844627335524700 2026-11-03 ...`,
  created 14:47:13; `history_health.json` says `"state": "stopped", "cpu_unchanged": true`; `pulse.json` last advanced
  at market time 10:16 of the replayed day. The `pause` file reads "Owner requested pause on 21 December 2026 ...
  Active research worker suspended in memory at owner pause."
- `events.txt`: a replay of 2026-12-18 ran 12:02:13-14:45:04 and one of 2026-11-03 from 14:47:13, both while the live
  engine was trading.
Why it matters: (a) the standing rule in this project is no heavy jobs 09:15-15:30 on trading days (13 Nov incident);
the README says the owner asked for the early start, which I cannot verify; (b) Doc 162 section 14 compares 21 Dec
step times with 18 Dec without saying a replay engine shared the machine for three and three-quarter hours on 21 Dec;
(c) unless someone ends them, both processes will still be there at the 22 Dec open (expiry day), the worker holding
memory and the controller polling; (d) Doc 162 section 11 describes this as a "running marker" in a folder that
"cannot establish a live process" — the process list establishes it.
I did not stop, resume or signal either process. That decision is the owner's.
Self-challenge: could these be another auditor's scratch jobs? No: the command lines are the Doc 151/156 scripts, the
creation times are 13:38 and 14:47, and the batch folder's own log names both PIDs.

#### F-4 | MEDIUM | The fallback that protects the day if the Summit account cannot be built is bypassed on the new path
`conductor.py:1770-1783`. The 15 Dec comment at 1777-1779: "a fault while building the summit account must not leave
the day without an account." The new branch at 1771-1773 returns `ManagedSummit(...)` before the `try`. If
`ManagedSummit.__init__` raises (`summit_policy.py:155-165`: unknown feature text, missing `summit_turn`, missing
`edge_clock`; or anything in `AdaptiveConductor.__init__`), `_start_day` raises, `start_day` drops the day and
retries every `START_RETRY_S` (`engine_main.py:342-350`), and no book trades.
Minimal example: launch live with `APEX_SUMMIT_FEATURES=clock` in the environment while `edge_clock` fails to
register -> `ValueError("missing edge_clock")` every retry. With the default launch the registrations are made in
`config.py:732-739`, so the fault needs something else to go wrong; hence MEDIUM, not HIGH.
The Summit-specific preflight (`run_apex.py:714-743`) would catch most of this but is not part of `live`.

#### F-5 | MEDIUM | Research switches are honoured by a live launch with no guard
`APEX_SUMMIT_FEATURES` and `APEX_SUMMIT_COMPARISON` are read at import (`config.py:714-720`) regardless of mode. A
value left in the shell or user environment from research changes the live account's policy silently: the launcher
then skips its own default (`run_apex.py:95`), `live` prints nothing about it (only `preflight` prints a NOTE,
`run_apex.py:775`), and the engine log's `LIVE PAPER ...` line is simply absent (`engine_main.py:442-444`).
A mistyped `APEX_SUMMIT_LIVE` likewise yields the plain Summit account without comment.

#### F-6 | MEDIUM | Pressure's signal source goes blind while it holds its own paper trade
`summit_turn` is documented as "a signal source only. Summit never buys its trades" (`summit_turn.py:3`), but the
signal the account reads is the book's own FILL (`summit_policy.py:298-299`: `turn["t_in"] != now`), and the strategy
emits nothing while it has a position (`summit_turn.py:38-42`), which lasts until -10 %, +20 % or 30 minutes. It also
emits nothing in the first 900 seconds (`:44`) and each broken level is used once a day (`self.used`, `:69-72`).
21 Dec: `summit_turn` held 10:12:41-10:42:41. The account's put lost from 10:12 to its stop at 10:31:46 inside that
window; no second opposing turn could have been seen whatever the market did. (The one turn at 10:12:41 correctly did
not arm: the bid was above the entry ask.)
This is a design limitation, not a wrong calculation. It means historical Pressure counts (three exits in 41 days)
understate how often the condition occurred and are tied to the turn book's own entry gates and exits.

#### F-7 | MEDIUM | Advanced Entry is structurally absent at the open and after every restart
`EntryTape` needs six completed three-minute paths excluding the last minute (`summit_entry.py:130-149, 248-249`;
`engine_main.py:2415` shows the required span as `HORIZON*MIN_PATHS+60` = 1,140 s). It is created empty at every
`_start_day` (`engine_main.py:357-359`) and is not in the warm-state pickle (`:523-529` saves `summit_clock` only;
`Peers` also restarts empty and needs 60 s). So: no evaluation before roughly 09:34, and none for about 19 minutes
after any intraday restart (16 Dec had two). In those windows the reading is `fallback`, never a veto.
The Breakout's first trade came at 09:21:00 on 17, 18 and 21 Dec (books files) — always unevaluated. Doc 162 states
the warm-up ("about 19 minutes") but not that the account's most regular trade of the day sits inside it.

#### F-8 | MEDIUM | The same name means different policies; the live series changed meaning without a marker
- `conductor` live from 21 Dec = combined policy; `conductor` in every replay, study and in `summit_preflight`'s
  frozen names = original Summit; the frozen study's combined policy is `trial_entry_plan_pressure`, a name that does
  not exist in live.
- `data/learning/state.json` champion stays "conductor" (since 9 Nov) across five different policies.
- `data/learning/days.jsonl`, the trade card, win-chance rows and every "live record" count read the `conductor`
  series. From 21 Dec that series is the experimental policy; the frozen one is `trial_summit`.
- `trial_summit` is built from `conductor_s17`'s parameter dict with the policy changed to "summit"
  (`config.py:739`), so its saved book shows `shadow_policy: "summit"` while `conductor_s17` shows "s17"; easy to
  confuse.
Doc 162 warns about the first bullet ("Names can mislead") and does it well. It does not mention the live-record
continuity problem.

#### F-9 | LOW | "Separate pending requests" overstates the independence of the four accounts
Section 3, row 03-9. The four accounts wait on the same source-book order and copy its print. They are four
book-keeping views of one execution, plus rule differences. Doc 162 section 09 does say "Four copies are three
market outcomes", which is the right reading.

#### F-10 | LOW | Restart and persistence gaps on the new path
- `_entry_notes` and `_entry_review` are memory only (`summit_policy.py:160-161`): an owner claim pending across a
  restart opens with `entry_model: None`; queued 60 s/180 s reviews are lost.
- `summit_turn`'s `armed` and `used` state is memory only: after a restart the same level can arm again.
- A restart under a different environment (for example `APEX_SUMMIT_LIVE=0`) drops the three comparison books from
  the registry while a plan-owned position in `conductor` would be followed by the plain account's `_follow`, which
  mirrors the source book; if the source has already exited, the account closes at the source's old exit price
  (`conductor.py:851-880`).
- Pressure arming is saved promptly (`engine_main.py:2303-2306`); good.
- Doc 162 section 13 says a queued save can be lost in an abrupt shutdown; correct.

#### F-11 | LOW | The standalone `learn` and `report` commands see a different registry from the live engine
`live_policy_defaults` is applied only for `live` and `preflight` (`run_apex.py:956`). A manual
`run_apex.py learn --force` imports `config` without the three comparison accounts or `summit_turn` in `VARIANTS`.
The in-engine end-of-day learn is unaffected. Harmless today because `SUMMIT_AUXILIARY` is a static tuple
(`config.py:727`), but it is one more place where two processes disagree about what books exist.

#### Shared mutable state between the four concurrent accounts — what I checked

| Item | Shared? | Risk |
|---|---|---|
| Source-book pending order, fill price, fill time | yes, by design (`conductor.py:795-834`) | accounts are not independent executions (F-9) |
| `EntryTape`, `Peers`, `SpotClock` | one engine-level object each, read-only at decision (`engine_main.py:355-362, 840-846`) | none found; each account passes its own cash |
| `_entry_notes`, `_entry_review`, `refused`, journal file | per account (`summit_policy.py:160-161`; `conductor.py:333, 459`) | none |
| Copied position, including nested trigger evidence | deep-copied per account (`conductor.py:42-54`) | none found |
| Summit crowd counts | frozen list of 115 books; none of the four accounts and not `summit_turn` (`summit.py:37-50`) | none |
| Forecaster held-contract samples (feed the `p05_adaptive` crowd voter) | auxiliary accounts skipped; `conductor` replaced by `trial_summit` (`engine_main.py:1590-1594`) | handled; this was the 3 Nov leak Doc 162 section 05 describes, and the fix is in the live path |
| Nightly promotion | auxiliary accounts excluded (`learning.py:776, 887`) | none |
| Step time | three more accounts, one more council book, `decision()` twice per trigger | measured by others; not zero |
| `cb.p` swap during plan-owned exits (`summit_policy.py:257-262`) | per account, restored in `finally` | none found |

---

### 7. Where the implementation differs from the documented architecture

1. Doc 162 section 03 presents the four-account arrangement as the standing live configuration. The repository's own
   standing instruction (`config.py:437`) says the live account was to be left alone. (F-1)
2. "Separate pending requests" — the pending order is the source book's. (F-9)
3. Section 11: "running marker ... cannot establish a live process" — live processes exist. (F-3)
4. Section 14: "The morning logs cannot validate those later additions" — correct, and stronger than stated: the
   whole evening tree, including the primary feed process, is unvalidated live. (F-2)
5. Section 22 manifest: identifies the evening tree, not the trading tree. (row 02-7)
6. `summit_turn.py:3` says "signal source only"; the signal is its own fill and is gated by its own position. (F-6)
7. `conductor.py:1777-1779` promises a fallback account; the new branch above it has none. (F-4)
8. `breadth_live.py:1-2` docstring says "No ... session creation"; correct in the narrow sense (it reuses the session
   key) but it does create a new authenticated network connection to the broker.
9. Doc 151 line 7 and Doc 162 say the launcher default applies "when feature and comparison overrides are absent";
   neither says that those research overrides are honoured in live mode. (F-5)

---

### 8. What ChatGPT did well architecturally

- **Kept the frozen policy alive beside the experiment.** `trial_summit` is the identical class and policy that
  traded on 18 Dec, stepped on the same data, and the forecaster is pointed at it so the experiment cannot contaminate
  the reference (`engine_main.py:1588-1594`). This is the right way to run a live A/B.
- **Found and fixed a genuine cross-contamination bug** (experimental holdings leaking into shared forecast
  calibration; Doc 162 section 05) and carried the fix into the live path.
- **A veto can never be created by missing data.** Every failure branch of `summit_entry.decision` returns
  `fallback` with `veto=False` (`summit_entry.py:192-249`); exceptions become `action="error", veto=False`
  (`summit_policy.py:189-190`).
- **Kept auxiliary accounts out of promotion** (`learning.py:776, 887`) and out of the frozen crowd list.
- **Exit priority is conservative**: source exit, then no-underlying risk exit, then the 14:00 take, then Pressure;
  Pressure never acts in a blackout, on a pending or unresolved position, or on a stale or crossed quote
  (`summit_policy.py:274-283`).
- **Everything is logged at the decision**: `entry_model` for every fired trigger including refused ones,
  `management` per fill, `opposing_turn` with the peer readings, depth snapshots at each fill. That is what made
  this audit possible from saved files alone.
- **Display code is fenced**: `attach_quotes` mutates only the published copy inside `_safe`; `summit_odds` refuses
  to show a number if its reference table overlaps the session day (`summit_odds.py:51-52`; preflight checks it too).
- **Credential hygiene in the new observer**: stdin pipe, nothing in files, arguments, logs or environment; errors
  never printed (`breadth_live.py:160-161, 174, 184-194`).
- **Candour in Doc 162 itself.** Sections 01, 03, 09 and 10 state plainly that nothing changed a fill, that names
  mislead, that four copies are three outcomes, and that the top-bid Pressure sale is inconsistent with its own
  liquidity test. Sections 01-03 contain no claim I found to be simply false.

---

### 9. What I could not verify

- Whether the owner instructed the 21 Dec live change (not in the repository).
- The -14,162.77 net, the 37,348.52 historical gain and the latency figures (other auditors' areas; I confirmed only
  that they match `checks.json`).
- That the shared-plumbing edits of 21 Dec (G8) are behaviour-neutral: the brief forbids running tests.
- Whether the broker accepts the second socket; whether the suspended replay worker will interfere at the open.
- Which user or system environment variables were set on the trading machine at 08:47 beyond what the engine log
  implies (the log is consistent with none of the `APEX_SUMMIT_*` overrides being set).
- Authorship line by line: HEAD is 14 Dec and everything since is uncommitted work by several authors.

### 10. Self-challenge of the three strongest findings

| Finding | Attempt to disprove | Outcome |
|---|---|---|
| F-1 live account changed inside the freeze | looked for any quoted instruction or any note lifting the freeze in Docs 148-162, `config.py`, the Doc 151 README | one unquoted heading only. Survives as a fact about the record; intent not judged |
| F-2 current tree never ran live; default second broker connection | checked whether the observer is opt-in (no: default on), whether the hash mismatch could be a pure dashboard change (no: `feed_breeze.py` and `engine_main.py` are in the hash and were edited after the close) | Survives. Likelihood of harm unknown; lack of validation certain |
| F-3 replay processes alive | checked creation times, command lines, the batch folder's own event log and health file | Survives. Both PIDs are named in the project's own files |


---

# Appendix A02: Historical profitability and replay method

## A02 | Historical profitability and replay methodology (Doc 162 sections 04, 05, 06; Docs 148, 149, 150)

Auditor: Agent 2. Read-only. Nothing in D:\ApexOptions was run, changed or created. Every number below was recomputed in memory
from saved CSV/JSON rows with my own scripts (kept in `...\scratchpad\audit162\a02\s1.py` to `s8.py`, outputs `s3.out` to `s8.out`).
No replay, no project module, no verify/report script was executed.

Files used
- `research/audits/doc149/results/trades.csv` (1,926 trade rows, 8 accounts), `daily.csv` (336 rows), `opposite_conditional.csv`, `opposite_daily.csv`, `earlier_exits.csv`, `earlier_days.csv`, `doc148_vs_engine.csv`, `live_matches.csv`, `decisions.csv`
- `research/audits/doc150/results/trades.csv` (1,948 rows, 8 accounts), `daily.csv`, `entry_pairs.csv`, `baseline_check.csv`, `management.csv`, `decisions.csv`
- `research/audits/doc148_results/daily.csv`, `trades.csv`, `routes.csv`, `route_summary.csv`, `checked_routes.csv`, `selected.csv`, `grid.csv`, `december_books.csv`
- `research/audits/doc162/evidence/daily_149.csv`, `daily_150.csv`, `comparisons.csv`
- `data/paper/2026-11-09.json` ... `2026-12-21.json` (the `conductor` book: the account that actually ran)
- Method read from `doc150/score.py`, `metrics.py`, `outcomes.py`, `worker.py`, `reference.py`, `README.md`; `apex/engine/summit.py:105,471-477`; `apex/engine_main.py:1586-1594`; `apex/config.py:727`

Column used for "net after costs" everywhere: `touch_pnl` per trade / `touch` per day = buy at recorded ask, sell at recorded bid,
study fee schedule, whole 65-lots recomputed from a fresh Rs 1,00,000 each morning, compounding inside the day only.

---

### 0. The short version

1. **The arithmetic is honest.** Every headline figure in Doc 162 sections 04-06 reproduces from the saved rows, almost all to the paisa. ChatGPT did not misreport its own files.
2. **The Rs 17 lakh is not evidence the system makes money.** 40 of the 41 scored dates (21 Oct to 17 Dec) are exactly the 40 days on which the 18 December Summit rule set was chosen (`research/rest17dec/pick.py`; the same 40 days are in `doc148_results/selected.csv`). The only scored date after that choice is 18 December, and the replayed Summit lost Rs 22,275.80 on it while the real account made Rs 1,222.88 (same policy, same day, opposite sign).
3. **"+Rs 37,348.52" rests on six trades in 41 days**, three of which are the same three trades Doc 149 had already found by looking at these same dates. Remove the two best days and Rs 309.22 is left. A two-sided sign test gives p = 0.69; a sign-flip permutation test p = 0.25. Of the Rs 37,348.52, Rs 24,039.71 repairs a mistake only the replay made (the live account already had that trade as a winner).
4. **The control itself moves by Rs 14,415.94 when one unrelated book's vote changes** (3 Nov: 101 of 151 against 101 of 152 on a two-thirds threshold). That noise floor is the same size as the Pressure effect (Rs 15,870.65) and bigger than Plan + Pressure without its best day (Rs 13,308.81).
5. **Replay does not predict live.** On the 28 dates where both exist, the replayed Summit shows Rs 13,52,300 and the account that actually ran shows Rs 1,15,184 on the same cost model; the two agree on the sign of the day on 15 of 28 dates (a coin toss); rank correlation 0.36.
6. **All of the profit is in a few trades and a few days.** The 32 trades that closed at +20 % or better earned Rs 18,51,209; the other 205 trades together lost Rs 1,37,370. Five days are 70.8 % of the total. Eight expiry days are 71 %. The 23 trades small enough to fit inside the displayed best bid and offer on both sides lost Rs 52,806 between them.

What ChatGPT did well is in section 10.

---

### 1. Reproduction of the published tables

#### 1.1 Doc 149 (Doc 162 section 04 table), from `doc149/results/trades.csv`, `status == scored`, 41 dates

| Account (file name) | Trades | Wins / losses (touch_pnl sign) | Green / red days | Sum of touch_pnl | Worst day | Doc 162 says | Match |
|---|---:|---:|---:|---:|---:|---|---|
| Summit (`conductor`) | 237 | 151 / 86 | 28 / 13 | 1,699,423.40 | -42,096.71 (3 Nov) | 237 / 86 / 28-13 / 1,699,423.40 / -42,096.71 | exact |
| Pair (`audit_pair`) | 154 | 82 / 72 | 26 / 15 | 432,084.79 | -22,441.25 (14 Dec) | 154 / 72 / 26-15 / 432,084.79 / -22,441.25 | exact |
| Trio (`audit_trio`) | 172 | 88 / 84 | 27 / 14 | 404,278.08 | -33,358.70 (14 Dec) | 172 / 84 / 27-14 / 404,278.08 / -33,358.70 | exact |

Cross-check: the per-day `touch` column of `daily.csv` gives the same totals (unrounded Summit sum 1,699,423.3998). The other five Doc 149 accounts also reproduce
(Pair + Leader 340 trades 640,487.92; Trio + reversal 271,148.20; Trio + confirmed reversal 463,329.46; reversal alone -179,571.34; confirmed alone -47,578.18).
"All three lost on six common dates": correct (3, 12, 16 Nov; 4, 9, 14 Dec).

#### 1.2 Doc 150 eight-way table (Doc 162 section 05), from `doc150/results/trades.csv`

| Switches | Trades | Losses | Green / red | Sum of touch_pnl | vs control | Doc 162 | Match |
|---|---:|---:|---:|---:|---:|---|---|
| Summit control (`conductor`) | 237 | 85 | 28 / 13 | 1,713,839.34 | 0.00 | same | exact |
| Clock | 232 | 85 | 27 / 14 | 1,576,947.69 | -136,891.65 | same | exact |
| Plan | 237 | 84 | 29 / 12 | 1,735,317.21 | +21,477.87 | same | exact |
| Pressure | 237 | 86 | 27 / 14 | 1,729,709.99 | +15,870.65 | same | exact |
| Clock + Plan | 232 | 84 | 28 / 13 | 1,597,698.96 | -116,140.38 | same | exact |
| Clock + Pressure | 232 | 86 | 26 / 15 | 1,592,818.35 | -121,021.00 | -121,021.00 | exact (the two rounded totals differ by 121,020.99; the unrounded difference rounds to 121,021.00) |
| Plan + Pressure | 237 | 85 | 28 / 13 | 1,751,187.86 | +37,348.52 | same | exact |
| All three | 232 | 85 | 27 / 14 | 1,613,569.61 | -100,269.73 | same | exact |

Section 06 table, all recomputed:
- Ask/bid, 41 dates: 1,713,839.34 vs 1,751,187.86, +37,348.52. Exact.
- Depth, 28 dates on which all eight accounts have a depth figure: 726,513.73 vs 757,010.31, difference +30,496.58 (Doc says .59; rounding). On the same 28 dates the ask/bid totals are 735,159.81 and 765,711.59.
- Extra 25 bp per side, 41 dates: 1,529,598.56 vs 1,565,597.85, +35,999.29. Exact.
- Intact recordings (drop 26, 27, 29 Oct, 2, 9 Nov, 3, 9 Dec): 1,223,169.82 vs 1,263,424.75, +40,254.93. Exact.
- 4 better / 2 worse / 35 tied; median day 11,810.57 to 8,904.16; block interval -238.03 to +2,422.91 (I re-implemented `metrics.compare`: circular blocks of 3, 5,000 draws, `random.Random(149)`; reproduced to the paisa). Plan alone without its best day: -2,561.85. All exact.
- Pressure exits: three, all `spot_orb45` puts (30 Oct, 13 Nov, 23 Nov). 585 units against 390 shown; 520 against 195; swept prices 159.2833 and 169.8188 against 159.30 and 169.85; third has `depth top mismatch buy`. Exact.

Verdict on reproduction: **VERIFIED**. The `doc162/evidence/daily_149.csv` and `daily_150.csv` copies are identical to the source `daily.csv` values (max absolute difference 0.0).

---

### 2. Why the two Summit controls differ by Rs 14,415.94

#### 2.1 What actually differs
I compared the `conductor` rows of the two `trades.csv` files on every date (246 rows including 19 Oct) by source, contract, entry time, exit time, prices, quantity, gross, reason.
**Exactly one trade row differs**, on 3 November, trade 4 (Leader `ts_c20_9y`, 23,600 CE expiring that day):

| | Entry | Exit | Entry / exit | Reason | Gross | touch_pnl |
|---|---|---|---|---|---:|---:|
| Doc 149 | 12:29:01 | 12:36:37 | 90.90 / 76.30 | COUNCIL SL | -10,439.00 | -10,620.24 |
| Doc 150 | 12:49:49 | 13:04:49 | 90.45 / 96.25 | COUNCIL TIME | +4,147.00 | +3,795.70 |

Difference 3,795.70 - (-10,620.24) = **14,415.94**. Day totals -42,096.71 vs -27,680.77. Gross -40,979.25 vs -26,393.25. No other date differs in trades, gross, fees, touch or stress. Doc 162's account is **VERIFIED**.

#### 2.2 The mechanism (verified in code and in the decision logs)
- `doc150/results/decisions.csv`, 3 Nov 12:29:00: `rule_block ts_c20_9y ... summit: other books' CE trades of the last hour already won (101 of 151)`. That row is absent in Doc 149, where the trade was admitted.
- `apex/engine/summit.py:105` sets `crowd_won_share = 2/3`; line 476 refuses when `won / n >= share`. 101/151 = 0.66887 (refuse). 101/152 = 0.66447 (admit). **One extra losing vote from another book flipped the decision.**
- The extra vote came from `p05_adaptive`, one of the 115 crowd books. `engine_main.py:1586-1594` shows why: the forecast feed samples the contract held by every book, and those samples train `p05_adaptive`. Doc 149 ran five experimental accounts (`audit_*`) inside the same engine, so their holdings changed what `p05_adaptive` learned and therefore one of its trades. Doc 150 added `config.SUMMIT_AUXILIARY` (config.py:727) to keep experiment accounts out of that feed.
- `baseline_check.csv`: `p05_adaptive` differs between the two studies on 23 tapes; only 3 Nov changed a Summit trade. A standalone pass on the Doc 149 snapshot with no experimental accounts (`standalone_dir 2026-11-03_1797719347166760600`) is recorded as matching Doc 150's four Summit trades and 80 adaptive-voter trades. I could not re-run that; I confirmed the row and the reference script (`doc150/reference.py`) exist and are consistent with the claim.

So the contaminated figure is **Doc 149's** (1,699,423.40), not Doc 150's. Doc 162 states this correctly.

#### 2.3 Is the Doc 150 control now trustworthy?
- As an internally consistent control for the seven challengers in the same engine pass: **yes** (VERIFIED WITH LIMITATIONS). The isolation fix is real and on the code path.
- Limits: (a) the standalone check was run for **one** date only; the other 40 dates rely on the two studies agreeing; (b) the eight accounts still share one market stream and one set of 115 crowd books, so they are eight views of one path, not eight samples; (c) there is no single "true" Summit result: it depends on which other books exist in the engine, because any book's holdings feed the adaptive voter. The live engine carries about 35 `conductor_*` shadows that the replay roster does not reproduce one for one.

#### 2.4 The finding ChatGPT did not draw (severity HIGH, methodological)
A change of one vote in 152, from a book unrelated to the rule being tested, moved the control by **Rs 14,415.94** and turned a 0-for-4 day into a 1-for-4 day. That is:
- 91 % of the entire Pressure effect (Rs 15,870.65),
- larger than Plan + Pressure without its best day (Rs 13,308.81),
- 39 % of the headline Rs 37,348.52.
The replay is deterministic for a given roster, but chaotic in its inputs: crowd-share rules sit on hard thresholds, and all-in sizing carries any flipped trade into every later lot that day. Differences of Rs 10-40 thousand between two accounts on this sample are inside what an irrelevant perturbation produces. Minimal example: `won, n = 101, 151 -> 0.6689 >= 0.6667 refuse; 101, 152 -> 0.6645 admit; day P&L differs by 14,415.94`.

---

### 3. Full metric table (all recomputed from trade rows)

"Max drawdown" = largest fall in the running sum of day results in date order. Because each day restarts at Rs 1,00,000, this is **not** an account drawdown; it is "how much worse off you were at the low point than at the earlier high, if you had paid in a fresh lakh every morning". The intraday loss on an all-in day can be larger, and a real account that does not top up would compound losses.
"Giveback" = sum over days of (highest booked net profit that day - closing net), for days that had been positive.
"Runner" = trade that closed at or above +20 % of its paper entry. "Non-mover loss" = net loser whose recorded paper peak stayed under +3 %.

#### 3.1 Doc 150: control and seven challengers (41 dates, net = ask/bid + fees)

| Metric | Control | Clock | Plan | Pressure | Clock+Plan | Clock+Press | Plan+Press | All three |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Trades | 237 | 232 | 237 | 237 | 232 | 232 | 237 | 232 |
| Gross (engine prints) | 1,905,527 | 1,753,996 | 1,930,250 | 1,921,377 | 1,778,364 | 1,769,846 | 1,946,100 | 1,794,215 |
| Net | 1,713,839 | 1,576,948 | 1,735,317 | 1,729,710 | 1,597,699 | 1,592,818 | 1,751,188 | 1,613,570 |
| Wins / losses | 152 / 85 | 147 / 85 | 153 / 84 | 151 / 86 | 148 / 84 | 146 / 86 | 152 / 85 | 147 / 85 |
| Profit factor | 2.28 | 2.25 | 2.32 | 2.31 | 2.29 | 2.27 | 2.34 | 2.31 |
| Average winner | 20,051 | 19,298 | 19,934 | 20,228 | 19,178 | 19,476 | 20,110 | 19,354 |
| Average loser | -15,692 | -14,821 | -15,651 | -15,405 | -14,769 | -14,543 | -15,360 | -14,488 |
| Median trade | 3,350 | 2,983 | 3,350 | 3,350 | 2,983 | 2,983 | 3,350 | 2,983 |
| Expectancy per trade | 7,231 | 6,797 | 7,322 | 7,298 | 6,887 | 6,866 | 7,389 | 6,955 |
| Green / red days | 28 / 13 | 27 / 14 | 29 / 12 | 27 / 14 | 28 / 13 | 26 / 15 | 28 / 13 | 27 / 14 |
| Median day | 11,811 | 11,173 | 8,904 | 11,811 | 11,173 | 11,173 | 8,904 | 11,173 |
| Worst day | -29,831 | -31,053 | -29,831 | -29,831 | -31,053 | -31,053 | -29,831 | -31,053 |
| Max drawdown (see note) | 66,581 | 85,416 | 66,581 | 66,581 | 85,416 | 85,416 | 66,581 | 85,416 |
| Giveback | 727,435 | 653,894 | 706,470 | 724,564 | 630,023 | 651,023 | 703,598 | 627,152 |
| Red days that had been in profit | 11 | 11 | 10 | 12 | 10 | 12 | 11 | 11 |
| Longest losing run, trades / days | 4 / 3 | 4 / 4 | 4 / 3 | 4 / 3 | 4 / 4 | 4 / 4 | 4 / 3 | 4 / 4 |
| Runners (count) | 32 | 29 | 33 | 32 | 30 | 29 | 33 | 30 |
| Net earned by runners | 1,851,209 | 1,690,972 | 1,868,871 | 1,856,990 | 1,708,634 | 1,696,753 | 1,874,651 | 1,714,414 |
| Net of all other trades | -137,370 | -114,025 | -133,554 | -127,280 | -110,935 | -103,934 | -123,463 | -100,845 |
| Non-mover losses (count / Rs) | 43 / -791,474 | 43 / -741,097 | 43 / -791,474 | 44 / -797,349 | 43 / -741,097 | 44 / -746,971 | 44 / -797,349 | 44 / -746,971 |
| Losses held 15 min or more | 25 | 25 | 24 | 25 | 24 | 25 | 24 | 24 |
| Without best day | 1,356,918 | 1,263,315 | 1,378,396 | 1,372,788 | 1,284,066 | 1,279,185 | 1,394,266 | 1,299,937 |
| Without best 3 days | 838,257 | 776,429 | 859,735 | 854,128 | 797,181 | 792,300 | 875,605 | 813,051 |
| Without best 5 days | 501,267 | 444,230 | 522,745 | 517,138 | 464,981 | 460,100 | 538,616 | 480,852 |
| 8 expiry days | 1,216,790 | 1,097,509 | 1,216,790 | 1,226,148 | 1,097,509 | 1,106,868 | 1,226,148 | 1,106,868 |
| 33 other days | 497,050 | 479,438 | 518,527 | 503,562 | 500,190 | 485,951 | 525,040 | 506,702 |
| Median of the 33 other days | 4,910 | 1,524 | 4,910 | 4,910 | 1,764 | 1,524 | 4,910 | 1,764 |
| +25 bp per side | 1,529,599 | 1,407,481 | 1,551,698 | 1,543,499 | 1,429,217 | 1,421,381 | 1,565,598 | 1,443,117 |
| Red days at +25 bp | 17 | 18 | 17 | 17 | 18 | 18 | 17 | 18 |
| 34 intact dates | 1,223,170 | 1,134,572 | 1,247,554 | 1,239,040 | 1,158,956 | 1,150,442 | 1,263,425 | 1,174,827 |
| 28 depth dates, ask/bid | 735,160 | 703,198 | 759,200 | 741,672 | 727,238 | 709,711 | 765,712 | 733,750 |
| 28 depth dates, five levels | 726,514 | 694,757 | 750,515 | 733,010 | 718,758 | 701,253 | 757,010 | 725,254 |

#### 3.2 Doc 149: Summit, Pair, Trio (41 dates)

| Metric | Summit (149) | Pair | Trio |
|---|---:|---:|---:|
| Trades | 237 | 154 | 172 |
| Gross / net | 1,890,941 / 1,699,423 | 520,962 / 432,085 | 509,093 / 404,278 |
| Wins / losses | 151 / 86 | 82 / 72 | 88 / 84 |
| Profit factor | 2.26 | 1.58 | 1.47 |
| Average winner / loser | 20,158 / -15,633 | 14,301 / -10,286 | 14,409 / -10,282 |
| Median trade / expectancy | 3,339 / 7,171 | 1,622 / 2,806 | 1,036 / 2,350 |
| Green / red | 28 / 13 | 26 / 15 | 27 / 14 |
| Median / worst day | 11,811 / -42,097 | 4,607 / -22,441 | 6,027 / -33,359 |
| Max drawdown (see note) | 80,997 | 53,842 | 72,647 |
| Giveback | 727,435 | 220,170 | 259,589 |
| Red days that had been in profit | 11 | 5 | 4 |
| Longest losing run, trades / days | 4 / 3 | 4 / 4 | 6 / 4 |
| Runners / their net | 32 / 1,851,209 | 24 / 613,188 | 26 / 647,112 |
| Net of all other trades | -151,786 | -181,103 | -242,834 |
| Non-mover losses | 43 / -791,474 | 32 / -350,704 | 39 / -436,701 |
| Without best day / 3 / 5 | 1,342,502 / 823,841 / 486,851 | 309,737 / 176,683 / 69,684 | 281,930 / 154,410 / 74,730 |
| Expiry / other days | 1,202,374 / 497,050 | 179,761 / 252,324 | 179,761 / 224,517 |
| +25 bp per side (red days) | 1,515,217 (17) | 347,724 (18) | 315,062 (16) |
| 34 intact dates | 1,208,754 | 359,784 | 286,082 |
| 22 depth dates, ask/bid / five levels | 687,528 / 679,408 | 147,015 / 144,514 | 96,522 / 93,444 |

#### 3.3 What the table says that the documents do not say plainly
- **Every account is a few-trades business.** In the control, 32 runners earned Rs 18.5 lakh; the remaining 205 trades lost Rs 1.37 lakh in total. 20 of the 32 runners were on the 8 expiry days and earned Rs 15,16,536 (88 % of the whole result). A policy that keeps or loses one or two expiry runners decides the comparison (this is exactly why Clock lost: three runners).
- **Top-day concentration:** best day 20.8 %, best three 51.1 %, best five 70.8 % of the control total. The 33 non-expiry days have a median of Rs 4,910 and 21 up / 12 down; without their own best three days they total Rs 1,67,445.
- **Intraday compounding:** re-expressing each trade at a flat Rs 1,00,000 (no carry of earlier profit inside the day) gives Rs 12,73,014, so about Rs 4,40,800 (26 %) of the headline comes from reinvesting same-day winnings into orders of up to 9,295 units (143 lots) on a balance of up to Rs 6.2 lakh.
- **Size against the screen:** 174 of 237 entries and 167 exits were larger than the quantity displayed at the best price; 9 entries and 7 exits were larger than all five displayed levels. The 23 trades that fit inside the best price on both sides lost Rs 52,806 in total; the other 214 made Rs 17,66,645. So the whole profit depends on fills beyond the first level.
- **Cost sensitivity is not the weak point.** Total traded value is Rs 6.58 crore; a linear estimate puts break-even at about 260 bp per side overall and about 150 bp on non-expiry days. The +25 bp stress costs 10.7 %. Where five-level depth is measurable (28 dates) sweeping costs only Rs 8,646. The weakness is in sections 4, 6 and 7 below, not in the fee model.
- **Depth sample is the easy part of the record.** The 13 dates with no valid depth figure carry Rs 9,78,680 (57 %) of the control result and include 1 and 8 December; only 2 of the 8 expiry days are in the 28.

---

### 4. Statistical validity of "+Rs 37,348.52"

#### 4.1 How many trades actually differ (from `doc150/results/entry_pairs.csv`)
Plan + Pressure against the control: 222 identical fills, **6 trades with a different exit**, 9 trades identical except for lot count carried from an earlier change.

| Day | Trade | Control | Plan + Pressure | Change on trade | Mechanism |
|---|---|---:|---:|---:|---|
| 22 Oct | Filler 22,650 CE | +16,503.64 (LOCK 11:20) | +17,661.66 (TARGET 11:04) | +1,158.02 | Plan |
| 30 Oct | Opening range 22,950 PE | -10,405.82 (STOP) | -3,399.30 | +7,006.52 | Pressure |
| 13 Nov | Opening range 25,150 PE | +2,589.28 (late take) | -3,898.24 | -6,487.52 | Pressure (cut a winner) |
| 23 Nov | Opening range 25,650 PE | -13,780.17 (STOP) | -5,378.83 | +8,401.33 | Pressure |
| 3 Dec | Filler 25,650 CE | +4,917.02 (LOCK 14:07) | +2,010.61 (TIME 14:27) | -2,906.41 | Plan (held longer, earned less) |
| 18 Dec | Filler 25,800 PE | -20,801.80 (STOP 14:28) | +4,012.96 (TIME 12:55) | +24,814.75 | Plan |

Changed exits total +31,986.70; lot-count carry on nine later trades +5,361.82; sum 37,348.52.
Plan "took ownership of 46 pullbacks", but 36 of those are Apex Edge trades that already used the identical bracket and 7 are expiry-day Filler trades left on their source exit. **Plan changes exactly three trades in 41 days.** Pressure changes three.

#### 4.2 Day-level tests (my own)
Day differences: +344.56, +12,999.59, -6,487.52, +9,358.58, -2,906.41, +24,039.71, and 35 zeros.

| Test | Plan + Pressure | Plan | Pressure |
|---|---|---|---|
| Better / worse / tied | 4 / 2 / 35 | 2 / 1 / 38 | 2 / 1 / 38 |
| Two-sided sign test on changed days | p = 0.69 | p = 1.00 | p = 1.00 |
| Sign-flip permutation test on the sum (200,000 draws) | p = 0.25 | p = 0.75 | p = 0.50 |
| Paired t statistic (41 days) | 1.26 | 0.88 | 0.92 |
| Block interval, mean per day (their method, reproduced) | -238.03 to +2,422.91 | -204.26 to +1,775.81 | -316.46 to +1,249.47 |
| Ordinary paired bootstrap, 20,000 draws, mean per day | -230 to +2,479 | -196 to +1,767 | -316 to +1,268 |
| Share of bootstrap draws at or below zero | 8 % | 28 % | 19 % |
| Without best day | +13,308.81 | -2,561.85 | +2,871.07 |
| Without best two days | **+309.22** | -2,906.41 | -6,487.52 |

The reported interval is correct and is correctly described as spanning zero. No test here distinguishes the result from nothing. With six changed days out of 41 the bootstrap interval is also unreliable (most resamples contain few or none of the six), so it should not be read as a 95 % range in the usual sense.

#### 4.3 Concentration and the 18 December trade
- 18 December supplies Rs 24,039.71 of Rs 37,348.52 (64 %). Verified from trade rows: +24,814.75 on the trade, -775.04 on the next trade because the balance was higher.
- Verified in `data/paper/2026-12-18.json`, `conductor` book: `apex_edge`, 25,800 PE (22 Dec), in 12:25:12 at 142.70, out 12:55:12 at 150.55, 650 units, **+5,102.50**, reason `TIME (max hold 30 min)`. In the same live file the `spot_pb45` book's own copy of that contract lost Rs 15,782 (-21.27 %) at 14:28:15.
- In the replay the Apex Edge gate refused the signal (variance sample 19.4 against 30.8 live), so the Filler owned it and held to the stop. Plan "wins" Rs 24,039.71 by undoing that.
- Therefore, measured against what the live account did, Plan would have changed **nothing** on 18 December: the account already had the 30-minute exit and the gain. Doc 150 and Doc 162 say this honestly. The consequence they stop short of: the evidence for Plan that is not a replay artefact is two trades, +1,158.02 and -2,906.41 (net **-1,748**), and the evidence for Plan + Pressure that is not a replay artefact is **+13,308.81 from five trades**.

#### 4.4 Were the rules chosen on the same 41 dates? Yes.
- **Pressure.** Doc 149 first tested "sell whenever the confirmed-reversal book buys the other side": -197,736.90. It then says, in its own words, "After seeing that result, I tested an additional condition" (held bid below entry ask) and found four Summit cases worth +20,650.92 at touch. `doc149/results/opposite_daily.csv` shows those cases: 30 Oct **+12,999.59**, 3 Nov +4,780.27, 13 Nov **-6,487.52**, 23 Nov **+9,358.58**. Doc 150's Pressure produced 30 Oct +12,999.59, 13 Nov -6,487.52, 23 Nov +9,358.58: **the same three trades to the paisa**. (3 Nov dropped out because the added peer condition was not met; `management.csv` 3 Nov 10:00:38 `losing True, agreed False`.) Doc 150's Pressure result is therefore a full-engine re-run of a hypothesis formed after looking at these dates. It confirms the engine wiring; it adds no new evidence about profit.
- **Plan.** Doc 149 tested the Apex bracket on every Summit Filler trade: **-120,955.95** (`earlier_days.csv`): 22 Oct +458, 9 Nov -39,940, 23 Nov -3,995, 8 Dec -73,574, 15 Dec -27,101, 18 Dec +23,196. Every losing date is an expiry day. Plan as built in Doc 150 applies the bracket to non-expiry pullbacks only and leaves expiry-day Filler trades on the source exit. The dividing line sits exactly where Doc 149 showed the losses. There is a defensible reason to treat expiry differently, but the scope was drawn with the answers visible.
- **Clock.** The 0.50 threshold pre-dates this work and was kept; only the variance estimator changed. Not tuned on these dates, and it lost.
- **Numbers inside the rules** (-10 % / +20 % / 30 min; 15-minute range, 180 s, 15 s; two of three peers): inherited from Apex Edge and from Doc 149's reversal book. I found no grid search over them. They were not optimised on the 41 dates, but the reversal book they come from was itself designed in Doc 149 on the same dates, and its "confirmed" form was kept after the plain form lost.
- Doc 150's statement "All were specified before the scored batch" is true of the batch run and **misleading** if read as pre-registration: the specification came out of Doc 149's results on the same tapes. Doc 150 does say "The observations are reused development dates"; Doc 162 section 06 omits that.

#### 4.5 Multiple comparisons
Variants scored on these dates in Docs 148-150 alone (counted from the result files):
- Doc 148: 162 books and accounts screened for December (`december_books.csv`; the text says 149), 10 routing variants (`routes.csv`), 150 rule-grid rows (`grid.csv`), 6 entry/exit diagnostics (`scenarios.csv`), 4 model screens (`forward.csv`), 3 four-source screens.
- Doc 149: 7 challenger accounts, 2 exit overlays on 3 accounts each, then the conditional exit added after seeing the overlay.
- Doc 150: 7 feature combinations, each reported on 5 pricing bases and 6 date subsets.
That is on the order of 30 explicit policy comparisons by ChatGPT in three days, on top of the thousands of variants the Summit rules themselves were selected from earlier (docs/135-147). No adjustment is made anywhere. The best of seven combinations beating the control by 2.2 % with p about 0.25 before any adjustment is what chance looks like. Doc 148 section 6 and Doc 150 both acknowledge this in words; Doc 162 section 06 does not repeat it.

**Verdict on "+37,348.52":** the number is VERIFIED as arithmetic; as evidence of an improvement it is **INSUFFICIENT EVIDENCE**, and Doc 162's own closing sentence in section 01 ("no evidence yet ... raises profit") is the correct reading. The phrase "What improved historically? Plan + Pressure gained Rs 37,348.52" in the section 01 table is **MISLEADING** without the three qualifiers above (six trades, same-sample origin, two-thirds is a replay repair).

---

### 5. December concentration (Doc 162 section 04)

From `daily.csv`, control, 14 December dates:
- Sum **577,524.06** (identical in Docs 149 and 150; no December date differs between them). 8 up, 6 down, median 3,534.23.
- 1 Dec 205,027.64 + 8 Dec 356,921.65 = **561,949.29**. Both have no five-level depth figure (`depth` empty in both studies). The third December expiry day, 15 Dec, made 17,603.66.
- Best three days are 8 Dec, 1 Dec, 11 Dec (31,430.31); without them **-15,855.54**.
All three statements **VERIFIED** to the paisa. For contrast, October-November without its best three days is +4,71,277; December is the weak month.

---

### 6. Doc 148's reconstruction and why Doc 149 reversed it

Recomputed from `doc148_results/daily.csv`, `trades.csv`, `routes.csv`, `checked_routes.csv`:
- Recorded account, 1-18 Dec: 79 trades, gross -36,760.75, touch -50,553.75, **modeled -70,877.51**, 4 up / 10 down, median -6,945.71, worst -38,723.96, without best day -142,024.32. Exact.
- Two sources (`PB_OR`): 40 orders, **+140,413.61**, 10 / 3 / 1, median 4,218.90, worst -21,290.55, without best day 21,441.41, at +25 bp 115,369. Exact.
- Three sources (`PB_OR_failed`): 50 orders, **+178,697.92**, 10 / 4 / 0, median 12,268.17, worst -28,473.51, without best day 59,725.72. Exact.
- All 28 recorded days: gross +198,978.00, modeled +115,184.36, 13 / 15 gross and 11 / 17 modeled; without 17 Nov -82,319.25 gross. Exact. I also rebuilt the 28 daily gross figures directly from `data/paper/<date>.json` (`conductor` book): all 28 equal `doc148_results/daily.csv`, and my own re-pricing at ask/bid with the study fee formula matches its `fees` column on every day.
- By source inside the December account: Leader 47 trades -97,191 gross; Breakout 10, -35,334; Filler 1, -7,625; Apex Edge 11, +30,605; Opening range 10, +72,784. Exact.

Why Doc 149 reversed it (my reading of the numbers):
1. **The benchmark changed, far more than the challengers did.** Doc 148 compared Pair/Trio with the account that really ran (-70,878). Doc 149 compared them with a retrospective Summit (+577,524 on the same 14 dates). That is a Rs 6.48 lakh move on the benchmark side; the challengers moved by Rs 66-76 thousand (140,414 to 74,295; 178,698 to 103,005).
2. **The reconstruction was optimistic**, as Doc 149 says: it used only source trades that actually filled, could not see pending orders holding the account, and replayed nothing. The full engine gave 45 and 55 trades instead of 40 and 50 with about half the money.
3. **The new benchmark is the in-sample policy** (section 7.1). Summit's rule set was chosen on these dates; Pair and Trio are two or three source books with no account rules. Summit beating them on its own selection sample is expected and says little about which is better next month. On the only three scored days after the core Summit rules went live (16-18 Dec) the replay shows Summit -15,501, Pair -19,524, Trio -4,403: no separation.
So "Summit won the full replay" is VERIFIED as a statement about the replay and **not established** as a statement about the future. Doc 149 itself says "None of these weeks is independent live validation"; Doc 162 section 04 keeps "retrospective" but drops that sentence. Withdrawing Pair and Trio as *replacements* is reasonable (they were never validated either); concluding that Summit is the better policy is not supported.

---

### 7. Realism: could the live application have earned these figures?

#### 7.1 The control is an in-sample policy on 40 of 41 dates (severity CRITICAL for interpretation)
- The 18 December Summit configuration (Breakout rest, level check for every book, volatility rule off) was picked on 17 December by `research/rest17dec/pick.py` from 150 candidate accounts over **40 taped days**. `doc148_results/selected.csv` lists those days: 21 Oct to 17 Dec, the same dates as the scored replay less 18 Dec. The core Summit rules (docs/142-146) were themselves stacked in hindsight on the first 36-38 of those days.
- So Docs 149 and 150 replay a policy over the sample it was selected on. The 28 / 13 record and the Rs 17 lakh are fitted figures.
- The one scored date after the pick, **18 Dec: replay -22,275.80** (third-worst day of the 41).
- Days after the core rules were frozen (14-18 Dec) in the replay: -29,831.00, +17,603.66, +12,287.15, -5,512.79, -22,275.80 = **-27,728.78**, 2 up / 3 down.
- The account as it really ran on Summit rules: 16 Dec +1,717.03, 17 Dec -38,723.96, 18 Dec +1,222.88, 21 Dec -14,162.77 (modeled) = **-49,946.82 in four sessions, 2 up / 2 down**.
- Even inside the sample, the full engine halves the study that justified going live: the 17 December pick showed Rs 35,81,299 on 40 days, 34 up / 6 down, 62 losing trades of 215 (`selected.csv`); the full-engine replay of the same policy on the same 40 days shows Rs 19,26,103 gross / Rs 17,36,115 net, 28 up / 12 down, 84 losing of 232; the two disagree on the sign of 6 of 40 days. Doc 149 deserves credit for producing the number that exposes this; neither Doc 149 nor Doc 162 says it.

#### 7.2 Replay against the account that actually ran (28 common dates, 9 Nov to 18 Dec)
Live = `data/paper/<date>.json` `conductor` book, re-priced by me at its recorded ask/bid with the study fees (equals Doc 148's `fees` column). Replay = Doc 150 control `touch`. The live account ran different, changing policies until 16 Dec, so this is not like for like before then; it is what the money did.

| Date | Live trades | Live gross | Live modeled | Replay trades | Replay net | Same sign? |
|---|---:|---:|---:|---:|---:|---|
| 09 Nov | 12 | 59,663.50 | 49,317.04 | 13 | 173,897.30 | yes |
| 11 Nov | 4 | 7,439.25 | 5,543.19 | 3 | 14,599.39 | yes |
| 12 Nov | 3 | 3,675.75 | 2,407.73 | 6 | -5,393.45 | no |
| 13 Nov | 3 | -27,101.75 | -29,094.14 | 5 | 357.79 | no |
| 16 Nov | 1 | -14,069.25 | -13,932.49 | 2 | -2,033.94 | yes |
| 17 Nov | 10 | 281,297.25 | 265,986.81 | 8 | 313,633.11 | yes |
| 18 Nov | 6 | -22,243.00 | -22,911.45 | 8 | 386.08 | no |
| 19 Nov | 1 | 15,236.00 | 14,712.95 | 4 | 23,324.76 | yes |
| 20 Nov | 4 | -31,547.75 | -32,576.95 | 3 | 26,503.68 | no |
| 23 Nov | 30 | -62,068.50 | -68,863.47 | 11 | 32,981.11 | no |
| 25 Nov | 10 | 2,860.00 | -393.35 | 6 | 98,907.65 | no |
| 26 Nov | 7 | -5,469.75 | -9,820.41 | 5 | 67,605.04 | no |
| 27 Nov | 5 | 20,494.50 | 18,401.87 | 5 | 29,544.08 | yes |
| 30 Nov | 1 | 7,572.50 | 7,284.53 | 2 | 463.76 | yes |
| 01 Dec | 1 | -19,461.00 | -18,333.50 | 12 | 205,027.64 | no |
| 02 Dec | 3 | -2,808.00 | -3,049.69 | 3 | 1,524.26 | no |
| 03 Dec | 2 | -15,060.50 | -15,604.83 | 5 | 11,810.57 | no |
| 04 Dec | 6 | -2,938.00 | -4,497.43 | 4 | -4,261.85 | yes |
| 07 Dec | 4 | 3,006.25 | -1,311.97 | 3 | -973.34 | yes |
| 08 Dec | 13 | 77,226.50 | 71,146.81 | 12 | 356,921.65 | yes |
| 09 Dec | 9 | -7,718.75 | -9,393.99 | 5 | -1,770.60 | yes |
| 10 Dec | 3 | -11,778.00 | -12,830.10 | 3 | 5,544.20 | no |
| 11 Dec | 6 | 19,103.50 | 12,895.85 | 4 | 31,430.31 | yes |
| 14 Dec | 6 | -26,799.50 | -29,278.19 | 6 | -29,831.00 | yes |
| 15 Dec | 15 | -18,944.25 | -24,836.41 | 8 | 17,603.66 | no |
| 16 Dec (Summit live) | 1 | 1,842.75 | 1,717.03 | 3 | 12,287.15 | yes |
| 17 Dec (Summit live) | 5 | -37,017.50 | -38,723.96 | 4 | -5,512.79 | yes |
| 18 Dec (same policy as replay) | 5 | 4,585.75 | 1,222.88 | 5 | -22,275.80 | **no** |
| **Total, 28 dates** | 176 | **198,978.00** | **115,184.36** | 158 | **1,352,300.41** | 15 of 28 |

- Live 13 up / 15 down gross (11 / 17 modeled), median day -2,873 gross. Replay 20 up / 8 down, median +12,049.
- Replay is higher than live on 24 of 28 dates. Day-sign agreement 15 / 28. Pearson 0.70 (carried by 17 Nov and 8 Dec), Spearman 0.36.
- Trade matching (`doc149/results/live_matches.csv`, same book and contract within two seconds): 50 of 176 live trades have a replay counterpart.
- The only like-for-like day, 18 Dec: 4 of 5 entries match; the fifth differs because one input (a 30-minute variance sample, 30.8 live against 19.4 in replay) crossed a 0.50 threshold. Result: live +4,585.75 gross, replay -20,575.75 gross. One sampled number moved the day by Rs 25,161.
The replay ledger is therefore not an estimate of what the live application would have earned; it is an estimate of what a different run of the engine does on the same tape, for a policy tuned on that tape.

#### 7.3 Other realism items
| Item | What the evidence shows | Effect on the figures |
|---|---|---|
| 42 recordings / 41 scored / 34 intact | Correct. 19 Oct quarantined (frozen call quotes); its Summit figure was +141,236 touch, so excluding it works *against* Summit. Seven damaged endings; those 7 dates carry Rs 4,90,670 (29 %) of the control, including 26, 27 Oct and 9 Nov. | Handled fairly. The 34-date figure (12,23,170) is the more defensible total. |
| Depth | 28 dates priceable through five levels for all eight accounts; 22 for the Doc 149 three. On those dates sweeping costs about 1.2 %. The unpriceable 13 dates hold 57 % of the profit and 6 of 8 expiry days. | Depth cost is small where measured and unmeasured where it matters most. |
| All-in size against displayed size | 73 % of entries and 70 % of exits exceed the top level; 9 entries exceed five levels; largest order 9,295 units. No market impact, queue position, partial fill or rejection is modeled (stated in the docs). | Largest on the big expiry days, where intraday compounding supplies about a quarter of the total. |
| Fill timing | Replay fills 0.1-2.0 s after trigger (median 1.0, mean 0.82). Live fills median 1.14 s, mean 1.52 s, up to 4.99 s (`doc148_results/trades.csv`). Replay engine prints were below the recorded ask on 144 of 237 entries; the touch model corrects this by charging the ask. | Touch pricing is the right basis; the gross column (19.06 lakh) should not be quoted. |
| Decisions use engine prints | "Decisions and stop levels use the engine's original fills. Only the cost ledger changes quantities" (Doc 150). Stops, locks and the cheaper-re-entry rule are therefore evaluated on a price the cost model says you did not get. | Unquantified; small per trade, but it is the same class of effect as the 18 Dec flip. |
| Survivorship of the five source books | The five were chosen from more than 120 books for their record on these dates (docs/128-140). | Further in-sample lift, not measurable from these files. |
| Dependence within a day | All-in with intraday carry makes every later trade a function of earlier ones; eight accounts share one tape. The unit of evidence is the day (41), really the expiry day (8). | Trade-level win rates and profit factors overstate the sample size. |
| Crowd rules | Summit's refusals read the trades of 115 other books in the same engine pass. Section 2.4 shows one vote can move a day by Rs 14,416. | Results are roster-dependent. |

**Answer:** No. The figures are internally consistent simulations under generous assumptions for a policy fitted to these dates. The live record over the overlapping 28 dates is about one twelfth of the replay figure and loses on more days than it wins.

---

### 8. Claim ledger: Doc 162 sections 04, 05, 06

| # | Claim | Verdict | Confidence | Basis |
|---|---|---|---|---|
| 04-1 | Doc 148 recorded account -70,878 on 79 trades over 14 December sessions | VERIFIED | High | 148 `daily.csv`, `trades.csv`; rebuilt from `data/paper` |
| 04-2 | Pair +140,414 on 40; Trio +178,698 on 50 | VERIFIED (as a reconstruction) | High | `routes.csv`, `checked_routes.csv` |
| 04-3 | "It could not tell us whether the alternative would have beaten a fixed Summit" | VERIFIED | High | Different benchmark |
| 04-4 | Doc 149 table (Summit, Pair, Trio) | VERIFIED to the paisa | High | Section 1.1 |
| 04-5 | Pair / Trio "kept general safety checks and omitted Summit-specific admission rules" | VERIFIED WITH LIMITATIONS | Medium | Read `doc149/worker.py` description only; engine wiring not re-run |
| 04-6 | "Summit earned more and had more green days. Pair had the smallest worst loss. All three lost on six common dates." | VERIFIED | High | Recomputed |
| 04-7 | Implied: Summit is the better policy, so Pair/Trio withdrawn | MISLEADING by omission | High | Summit is replayed on its own 40-day selection sample; not stated in section 04 |
| 04-8 | December Summit about 577,524; two expiry dates about 561,949; neither passed five-level test; without best three about -15,856 | VERIFIED to the paisa | High | Section 5 |
| 04-9 | "42 recordings, 41 scored, 34 intact" | VERIFIED | High | `runs.csv` both studies |
| 04-10 | Unstated in 04: Doc 149's Summit total is the contaminated one | (disclosed in 05) | High | Section 2 |
| 05-1 | Eight-way table | VERIFIED to the paisa | High | Section 1.2 |
| 05-2 | "Tested every combination of three switches on the same engine pass" | VERIFIED WITH LIMITATIONS | Medium | `worker.py` asserts; not re-run |
| 05-3 | Controls differ by 14,415.94, concentrated on 3 Nov (-42,096.71 vs -27,680.77) | VERIFIED | High | One trade row differs across 42 dates |
| 05-4 | Cause: adaptive voter, crowd count 101/152 vs 101/151, experiment holdings in shared calibration | VERIFIED | High | `decisions.csv`, `summit.py:476`, `engine_main.py:1586-1594` |
| 05-5 | Standalone control matched 4 Summit trades and 80 adaptive-voter trades | VERIFIED WITH LIMITATIONS | Medium | `baseline_check.csv` row only; one date; could not re-run |
| 05-6 | Clock removed five profitable trades and one loss, admitted one loss, kept 29 of 32 runners | VERIFIED | High | `entry_pairs.csv`: 6 absent (-55,455.45), 1 added (-10,108.13), later lots -71,328.06 |
| 05-7 | "Use the control in the same run as each challenger" | VERIFIED, and sound advice | High | Section 2 |
| 05-8 | Unstated: the control's sensitivity to one vote is as large as the effects being measured | OMISSION (HIGH) | High | Section 2.4 |
| 06-1 | Plan and Pressure rule descriptions | NOT AUDITED HERE (code agents) | - | Out of my brief except outcomes |
| 06-2 | Four-row comparison table (41 / 28 / 41 / 34 dates) | VERIFIED (one figure differs by Rs 0.01 rounding) | High | Section 1.2 |
| 06-3 | 4 improved, 2 worsened, 35 tied; median 11,810.57 to 8,904.16 | VERIFIED | High | The median "fall" is one day: 3 Dec is the median day and is the day Plan made worse |
| 06-4 | Block interval -238.03 to +2,422.91 | VERIFIED (reproduced exactly) | High | Section 4.2; weak method with six non-zero days |
| 06-5 | Plan alone cut losing trades by one; without best day -2,561.85 | VERIFIED | High | |
| 06-6 | Largest gain +24,039.71 on 18 Dec; live account had already earned 5,102.50 gross on that trade; replay chose a different owner | VERIFIED | High | `data/paper/2026-12-18.json`; section 4.3 |
| 06-7 | Three Pressure exits, all Opening-range puts; sizes and swept prices | VERIFIED | High | Economic effect of sweeping: Rs 9.73 and Rs 32.48, immaterial |
| 06-8 | Section 01 table: "What improved historically? Plan + Pressure gained Rs 37,348.52" | MISLEADING | High | Six trades; three are Doc 149's own in-sample finds; 64 % is a replay repair; p about 0.25-0.69 |
| 06-9 | Unstated: Pressure's three exits equal Doc 149's retrospective conditional-exit cases to the paisa | OMISSION (HIGH) | High | Section 4.4 |
| 06-10 | Unstated: Plan's expiry carve-out follows Doc 149's -120,955.95 bracket test | OMISSION (MEDIUM) | High | Section 4.4 |
| 01-row | "There is no evidence yet that the current four-policy configuration raises profit or reduces losses consistently" | VERIFIED, and the most important sentence in the document | High | |

---

### 9. Findings by severity

| ID | Severity | Finding | Evidence |
|---|---|---|---|
| H-1 | CRITICAL (interpretation, not code) | The Rs 16.99 / 17.14 lakh Summit totals are in-sample: 40 of 41 scored dates are the selection sample of the 18 Dec rule set. The single later date lost Rs 22,276 in replay. No holdout exists in Docs 149-150. | `selected.csv` dates; `rest17dec/pick.py`; section 7.1 |
| H-2 | CRITICAL (interpretation) | Replay does not reproduce the live account: 28 common dates, Rs 13.52 lakh replay against Rs 1.15 lakh live on the same cost model; day-sign agreement 15 of 28; on the one like-for-like day the sign is opposite. | Section 7.2 |
| H-3 | HIGH | "+37,348.52" is six changed trades; without the two best days Rs 309; no statistical support; 64 % is the repair of a replay-only error. | Section 4 |
| H-4 | HIGH | Pressure's Doc 150 result is the same three trades found retrospectively in Doc 149 on the same dates; presented in Doc 162 as an experiment result without that lineage. Plan's scope was drawn after Doc 149 showed where the bracket lost. | Section 4.4 |
| H-5 | HIGH | Control instability: one vote in 152 from an unrelated book moves the control by Rs 14,416, the same order as the effects reported. Hard-threshold crowd rules plus all-in carry make the replay chaotic in its inputs. | Section 2.4 |
| H-6 | HIGH | Profit concentration: 32 runners earn 108 % of the result; 5 days 71 %; 8 expiry days 71 %; trades that fit the displayed top size lose money in aggregate. Any comparison is decided by a handful of expiry-day runners. | Section 3.3 |
| M-1 | MEDIUM | Depth-valid sample excludes 57 % of the profit and 6 of 8 expiry days; the "depth" row cannot speak for the days that matter. Stated in Doc 150, thin in Doc 162. | Section 3.3 |
| M-2 | MEDIUM | Standalone control check run for one date only. | `baseline_check.csv` |
| M-3 | MEDIUM | No multiple-comparison allowance across roughly 30 comparisons in three days (and thousands before). Acknowledged in words only. | Section 4.5 |
| M-4 | MEDIUM | Engine decisions (stops, locks, re-entry price rule) run on engine prints, while money is counted at ask/bid. | Doc 150 text; `score.py:simulate` |
| L-1 | LOW | "Max drawdown" of Rs 66,581 reads like an account drawdown; with fresh capital daily it is not, and Doc 162 does not carry Doc 149's footnote. | Section 3 |
| L-2 | LOW | Doc 148 text says 149 books screened; `december_books.csv` has 162 rows (includes a RAW row and accounts). Giveback total differs from the published figure by Rs 0.03 (rounded inputs). | Files |
| R-1 | RESEARCH | A true holdout: freeze control and challengers today, score only dates from 22 December on, live-paper side by side (which the four-account setup already does), and judge on paired day differences with the runner ledger. | - |
| R-2 | RESEARCH | Perturbation test of any replay comparison: re-score the same policy with the book roster varied or one crowd vote removed, and report the spread of the control before reporting any challenger difference. Needs replays, so the owner's permission. | - |

#### Attempt to disprove my three strongest findings
1. **H-1 (in-sample).** Could the 18 Dec rule set have been fixed before these dates? No: `selected.csv` and the 17 Dec work record show the pick ranked 150 accounts on exactly 21 Oct-17 Dec, and the earlier rule stack was written on 36-38 of the same days. Could the replay still be informative because it uses the full engine rather than the study walk? It is more realistic than the study (it halves it), but realism of mechanics does not remove selection on the sample. **Survives.**
2. **H-4 (Pressure is Doc 149's finds).** Could the match be coincidence? The three day effects agree to the paisa with `doc149/results/opposite_daily.csv` (12,999.5862; -6,487.5171; 9,358.5844), same contracts, same exit second. Doc 149's own text says the condition was added after seeing the result. The peer condition is new in Doc 150 and removed one case rather than finding any. **Survives.**
3. **H-5 (one vote = Rs 14,416).** Could something else explain 3 Nov? Only one conductor trade row differs across all 42 dates; the Doc 150 log carries the refusal with "101 of 151"; the code threshold is exactly two thirds; Doc 150's own text gives 101/152 for the earlier run. I could not see the Doc 149 engine's internal count myself (its log has no row because the trade was admitted), so the "152" rests on Doc 150's statement plus arithmetic consistency. **Survives, with that one caveat.**

---

### 10. What ChatGPT did well (in my area)

- Ran the full engine with pending orders, occupancy and per-account state instead of trusting its own Doc 148 reconstruction, then **withdrew its own recommendation** when the numbers changed. That is the right behaviour and is rare.
- Found, traced and fixed a real contamination path (experimental accounts leaking into a voter that feeds Summit), restarted the scored batch, and kept the earlier pass out of the results. The same-pass control rule is correct.
- Reported the unfavourable results prominently: Clock -1.37 lakh, all three together -1.0 lakh, median day down, intervals spanning zero, "without the best day" figures, and the fact that the largest gain was already a winner in the live journal.
- Cost model is explicit, conservative on the entry side (ask, not last price), with a stress row, a depth row, an intact-files row and a clear statement that queue and impact are unmodeled.
- Quarantining 19 October removes a Rs 1.4 lakh day from Summit; the exclusion is not self-serving.
- Saved per-trade and per-day rows that let an outsider reproduce every figure without running anything.

Where it fell short: it never states that the control is replayed on its own selection sample; it does not connect Pressure and Plan back to the Doc 149 look at the same dates; it does not use the 3 November accident to estimate the noise of its own instrument; and Doc 162 section 01 gives "+37,348.52" a row under "What improved historically?" that a non-technical owner will read as an improvement.

### 11. What I could not verify
- Anything requiring a replay: the standalone 3 November control, byte-identical restarts, packet counts, that the eight accounts truly share one pass, that Pair/Trio wiring matches its description.
- That depth snapshots are the book at order arrival (taken as recorded).
- The exact internal crowd count (152) in the Doc 149 engine on 3 November.
- Whether the live engine's roster of shadow accounts feeds the adaptive voter differently from the replay roster on any given day (code path confirmed; magnitude unknown).
- The 41-date list of which days were in the original 36-day Summit fit versus added later (I confirmed the 40-day pick sample; the earlier 36/38 split is from the project's own work record, not recomputed).


---

# Appendix A03: Execution, transaction costs and capital accounting

## A03 | Execution realism, transaction costs and capital accounting

Agent 3 of the Doc 162 audit. Read-only. No project code was run or imported; every figure below was recomputed in my own scratch scripts (`a03_dec21.py`, `a03_d150.py`, `a03_bias.py`, `a03_more.py`, `a03_lots.py`, in this folder) from saved JSON/CSV.

Sources read: `apex/engine/paper.py`, `apex/engine/conductor.py`, `apex/engine/summit_policy.py`, `apex/engine/summit_entry.py`, `apex/engine_main.py` (option_rows), `apex/feed_core.py` (apply_packet), `apex/table.py`, `apex/config.py`, `research/audits/doc150/score.py`, `doc149/score.py` (fee function), `doc155/intraday.py` (head), docs 150/155/156/162, `data/paper/2026-12-21.json`, the four `*_2026-12-21.jsonl` account journals, `research/audits/doc150/results/{trades,depth,daily}.csv`.

---

### 1. How a paper trade is actually priced (code path)

| Step | Code | What price / quantity is used |
|---|---|---|
| Trigger | `paper.request_entry` (paper.py:1356-1384) | Nothing bought. Stores `pending_entry` with trigger time. |
| Entry fill | `paper.try_fill_entry` (1404-1496) → `open_trade` (1499-1566) | Fills on the first engine step where `o["age"] < waited`, within 3 s (`ENTRY_FILL_MAX_S`), or up to 10 s if the engine itself stalled ≥1 s (`ENTRY_LATE_LOOK_MAX_S`). **Price = `opt["ltp"]`, the last traded price** (1500). Qty = `int(capital // (ltp*65))*65` (1501, 1506). No fees, no ask, no size check. Unfilled → the request lapses; there is no partial fill and no re-price. |
| What "age" is | `engine_main.option_rows` 1979; `feed_core.apply_packet` 194-223 | `age = now − recv_ns`, and `recv_ns` is stamped on **every quote packet** for that contract, including packets that only change bid/ask and packets whose trade stamp is ≥2 s old (these keep the held LTP, comment at feed_core.py:195-197). So "first print after the trigger" is in fact "first quote packet after the trigger"; the booked price is whatever LTP the table holds then. |
| Account entry | `Conductor._await_fill` → `_open` (conductor.py:795-834) | Account copies the **source book's LTP entry price** (`px = float(spos["entry"])`, 820) and sizes `int(cb.capital // (px*65))` (821). `entry_ask`/`entry_bid` are copied along as observations only. |
| Source exits | `paper.check_exit` (1577-1741), `_premium_lock_exit` (979-1004), `try_fill_exit` (1761-1794) | Peak, stop, lock arm, trail and target are all computed from **LTP vs LTP entry** (1597-1604, 991-1002). Exit waits for a packet newer than the trigger (≤10 s, then last price flagged `stale_exit`). **Exit price = LTP.** |
| Account exit (normal) | `Conductor._follow` (836-892) | Account closes at the **source's LTP exit price** (875, 880). |
| Account exit (late take) | `AdaptiveConductor._own_exit` (1605-1631) | Closes the whole quantity at the **best bid** (1626). No size or depth check at all. |
| Account exit (takeover / no-underlying) | `_takeover` 706-715, `_risk_exit` 752-758, `_sale_price` 649-663 | Whole quantity at best bid (or LTP if the bid is under half the LTP). No size check. |
| Account exit (Pressure) | `ManagedSummit._own_exit` (summit_policy.py:273-308), `liquid` (131-150) | See section 3. |
| Capital | `paper.close_trade` (1797-1803) | `capital += round(px − entry, 2) × qty`. **Gross. No charges ever enter the engine's capital**, so the next trade's lot count is computed from fee-free money. |

Verified independently on all 1,948 account-trades in `doc150/results/trades.csv`: every quantity is a multiple of 65, equals `floor(capital_before / (entry × 65)) × 65`, and capital carries trade to trade inside a day with a fresh Rs 1,00,000 each morning (0 mismatches). The study's touch ledger (fee reserved before sizing, recomputed lots) also reproduces exactly: 0 quantity, capital or fee mismatches.

---

### 2. The charge formula

Doc 162 §22: `1.18 × (20 × ceil(q/3510) + 0.0003563 × V) + 0.00003 × V (buy) / 0.0015 × V (sell)`. Code: `doc150/score.py:41-44`, `doc149/score.py:40-43`, `summit_entry.py:31-34` — identical. **VERIFIED as implemented.**

| Component | Model | Published schedule (checked 21 Dec 2026) | Verdict |
|---|---|---|---|
| Brokerage | Rs 20 per order | Zerodha charges page: "Flat Rs. 20 per executed order" | Matches Zerodha. **But the feed is ICICI Breeze (`apex/feed_breeze.py`)**; if real orders would go through ICICI the plan's brokerage must be checked. No contract note exists. Assumption, not a fact. |
| Exchange transaction charge | 0.03553 % of premium | Zerodha: "NSE: 0.03553% (on premium)" | Correct |
| SEBI fee | 0.0001 % | Rs 10 / crore | Correct |
| GST | 18 % on brokerage + exchange + SEBI | Same | Correct |
| Stamp duty | 0.003 % buy side | Same | Correct |
| STT | 0.15 % of premium on sale | Zerodha: "0.15% on sell side (on premium)" (the rate that replaced 0.1 %) | Correct, current |
| Lot size | 65 | NIFTY lot 65 since the January 2026 series (75 before) | Correct for Oct–Dec 2026 tapes |
| Order slice | 3,510 units | `config.py:51` cites NSE/FAOP/76693, effective 5 Oct 2026; a web search summary of that NSE circular gives NIFTY 3,510. Later revision circulars exist (2 Nov, 1 Dec 2026) and Zerodha's 1 Dec bulletin table reads NIFTY 1,755 units / 27 lots. I could not open the NSE PDFs. | **INSUFFICIENT EVIDENCE** on the current figure. Money effect is small (below). |
| Not modelled | — | Contract-note rounding, any broker per-lot plan, exercise STT (positions are closed intraday), slippage of a multi-order slice | Disclosed in Doc 150 ("No exercise or invoice rounding") |

Money effect:

* Typical all-in round trip (Rs 1 lakh, 975 units at Rs 100): buy Rs 67.52 + sell Rs 210.84 = **Rs 278.36, 0.28 % of capital**. STT is Rs 146.25 of it (53 %). At the old 0.1 % STT it would be Rs 229.61.
* 21 Dec: Rs 811.77 for three round trips (305.40 + 268.38 + 237.99). Reproduced to the paisa.
* 41-day Summit study: Rs 91,597 of charges in the touch ledger (5.3 % of touch net).
* If the per-order cap were 1,755 instead of 3,510: 39 of 237 Summit trades exceed 1,755 units (18 exceed 3,510, largest 9,945). Extra brokerage + GST = **Rs 2,265.60 over 41 days** (0.13 % of touch net). Zero effect on 21 Dec (largest order 1,040 units).

Conclusion: the fee model is sound and current. Fees are not where the realism risk sits.

---

### 3. The suspected defect: Pressure approves on aggregate depth, books at top bid

**Confirmed in code.** `summit_policy.py:131-150` `liquid()` returns True either when the top bid size covers the quantity (137) or when the summed sizes of up to five bid levels cover it (143-149). `_own_exit` then calls `paper.close_trade(cb, ctx, o["bid"], "SUMMIT opposing pressure", o)` (295) — the whole quantity at the best bid. `close_trade` credits `(bid − entry) × qty` to capital (paper.py:1799-1803). The docstring of `liquid` says "no invented deeper price"; the effect is the opposite, a better-than-book price is booked.

Every saved instance (12 rows = 3 events × 4 feature combinations, `doc150/results/trades.csv` + `depth.csv`):

| Date | Contract | Qty | Best-bid size | Booked | Swept | Over-credit | Capital after | Next trade lots (booked / swept capital) |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 30 Oct 10:19:33 | 22950 PE (3 Nov) | 585 | 390 | 159.30 | 159.2833 | **Rs 9.75** | 99,005.50 | 9 / 9 (Rs 5,025 from a lot boundary) |
| 13 Nov 14:06:14 | 25150 PE (17 Nov) | 520 | 195 | 169.85 | 169.8188 | **Rs 16.25** | 94,130.50 | last trade of the day |
| 23 Nov 10:53:23 | 25650 PE (23 Nov) | 910 | 1,170 | 129.25 | 129.25 | Rs 0 | 1,25,977.25 | 15 / 15 (Rs 6,540 from a boundary) |

Doc 162's figures (585 vs 390, 520 vs 195, 159.2833, 169.8188, third event a buy-side depth mismatch: stored ask levels start at 132.00 against a recorded ask of 134.80, depth 1.73 s old) are all correct.

Scope and consequence:

* **Historical study:** the engine's gross ledger is overstated by Rs 26 in total. No lot count and no later decision changed. The `touch` scenario prices the exit at bid × qty (same optimism); the `depth` scenario sweeps and corrects it on 30 Oct and 13 Nov; 23 Nov is unpriceable in depth for the unrelated buy-side reason. The +Rs 37,348.52 Plan + Pressure result is **not** an artefact of this defect.
* **Live paper account:** the same code is live in `conductor` since 21 Dec (journal `management` records show features entry, plan, pressure). **Zero Pressure exits have occurred live.** One opposing turn at 10:12:41 was logged, not losing, not agreed.
* Doc 162's sentence "A later depth calculation cannot change the decisions already taken" is right in principle; in the saved data there was nothing to change.

**Severity: LOW by money, MEDIUM by design.** It is a real inconsistency and should be fixed, but Doc 162 gives it top billing ("Review priority 1") while the same error exists, larger and unmentioned, elsewhere:

#### 3a. The same mismatch that Doc 162 did not report

1. **Late take (`conductor.py:1605-1631`)** sells the whole quantity at the best bid with **no liquidity check of any kind**. In the 41-day Summit ledger: 10 such exits, 7 with quantity above the best-bid size, over-credit **Rs 1,186** (largest Rs 806 on 17 Nov: 8,580 units against 260 shown at 51.35; swept 51.2561). That is 45 times the Pressure effect, in original Summit, live since 15 Dec.
2. **Every ordinary fill.** Summit account, 41 scored days, 237 trades:
   * quantity exceeds the best-ask size on **170 of 229** entries with usable depth (74 %); exceeds the best-bid size on **162 of 232** exits (70 %). Median order is about twice the displayed top size.
   * 6 entries and 4 exits cannot be filled even through five levels; 8 + 5 have no usable depth.
   * Where measurable, sweeping costs about **4 bp per side** (Rs 11,580 on buys, Rs 12,669 on sells). Small — but the unmeasurable trades are the biggest orders on the biggest days.
3. **The price basis itself.** The engine books the last traded price, not a quote. At the fill instant, against the bid/ask in the same snapshot:
   * entries: 73 **below the bid** (no buyer can get that), 74 above the ask, 90 inside the spread;
   * exits: 60 **above the ask** (no seller can get that), 73 below the bid, 104 inside.
   * So **147 of 237 entries (62 %) and 133 of 237 exits (56 %) are booked at a price that was not on the book** at that moment. Favourable impossibilities total Rs 1,05,898; adverse ones Rs 1,15,008. They roughly cancel in the sum (paper prints beat ask/bid by 5 bp on entry and 13 bp on exit on average: Rs 26,377 + Rs 40,339), but they do **not** cancel in decisions: stops, the 18 % lock arm, the 10 % trail, the "cheaper re-entry" rule and lot counts all run on these prints.
   * 21 Dec, all 166 books (576 distinct fills): same pattern, entry print above ask on 194, exit below bid on 173.

Net effect on the headline (recomputed from `daily.csv`, Summit, 41 days): gross 19,05,527 → fees at paper prices 17,95,815 → ask/bid + fees 17,13,839 (−10.1 % from gross) → +25 bp/side 15,29,599 (−19.7 %). Depth: only 28 common days, 7,26,514 vs 7,35,160 touch on those days (−1.2 %); **the 13 excluded days hold Rs 9.79 lakh, 57 % of the touch total.** The depth test is therefore silent on most of the money.

---

### 4. The three 21 Dec trades, to the paisa

All four accounts (`conductor`, `trial_summit`, `trial_plan_pressure`, `trial_entry`) hold identical records on source, contract, t_in/t_out, entry, exit, qty, lots, entry ask/bid, exit bid/ask, P&L, reason, capital, trigger time, fill delays and peak. Only `best_prem` and `exit_plan` labels differ (bookkeeping). The four `.jsonl` journals agree. **VERIFIED.**

| | 09:21:00→09:29:20 25650 PE | 09:59:36→10:03:03 25600 CE | 10:09:48→10:31:46 25650 PE | Total |
|---|---:|---:|---:|---:|
| Source | noise_brk | ts_c20_9y | spot_orb45 | |
| Units (lots) | 975 (15) | 1,040 (16) | 715 (11) | |
| Paper entry → exit (LTP) | 102.20 → 113.95 | 102.00 → 86.10 | 123.40 → 110.30 | |
| Ask at entry / bid at exit | 102.10 / 113.95 | 102.50 / 86.70 | 122.15 / 110.30 | |
| Size at best ask / best bid | 260 / 390 | 2,275 / 910 | 1,105 / 585 | |
| Swept buy / swept sell | 102.1667 / 113.92 | 102.50 / 86.6937 | 122.15 / 110.2909 | |
| Paper gross | +11,456.25 | −16,536.00 | −9,366.50 | **−14,446.25** |
| Paper prices + fees | +11,150.80 | −16,802.95 | −9,604.90 | **−15,257.04** |
| Ask/bid + fees ("net at quotes") | +11,248.35 | −16,700.38 | −8,710.74 | **−14,162.77** |
| Charges (ask/bid) | 305.40 | 268.38 | 237.99 | 811.77 |
| Swept depth + fees | +11,154.12 | −16,706.87 | −8,717.23 | **−14,269.97** |
| +25 bp per side + fees | +10,722.15 | −17,191.99 | −9,125.97 | **−15,595.81** |

Every Doc 162 §09 figure reproduces. Capital: 1,00,000 → 1,11,456.25 → 94,920.25 → 85,553.75 (gross); after-cost 1,11,248.35 → 85,837.23; giveback 25,411.12. Lot checks: 1,00,000/(102.20×65)=15.05→15; 1,11,456.25/(102.00×65)=16.81→16; 94,920.25/(123.40×65)=11.83→11.

**Why "net at quotes" is better than paper gross, and whether that is legitimate.** Trade 3 was booked at an LTP of 123.40 while the ask in the same snapshot was 122.15 (print stamped ~1.2 s before the fill step; quote received 0.19 s before it; depth 1.18 s old showing 1,105 at 122.15). Repricing at the ask improves that trade by 1.25 × 715 = Rs 893.75. Trade 2 goes the other way on entry (print 102.00 under a 102.20 bid, −Rs 520) and back again on exit (print 86.10 under an 86.70 bid, +Rs 624). Net of all six legs the quote basis is Rs 1,094 better than "paper prices + fees".

It is a legitimate sensitivity and Doc 162 discloses it. It is **MISLEADING as the headline** for two reasons:
1. The honest after-cost value of what the paper account did is **−15,257.04** (its own prices plus fees). Doc 162 never states that number.
2. The repriced path is not a path the engine could have taken. With a 122.15 entry the −10 % stop sits at 109.94, and the trade was stopped at a 110.30 bid because the stop was computed from 123.40; the 18 % lock would have armed (144.137 against a 144.85 high bid). The quote ledger changes the price but keeps decisions made on a different price. Doc 155 says this; Doc 162's table does not.

The same basis split is visible inside the live policy: Pressure's "losing" test compares the bid with `entry_ask` (journal 10:12:41: bid 123.10 vs paid 122.15 → "not losing") while the account's own P&L at that moment was negative against 123.40.

---

### 5. Freshness, alignment and what happens to an order

* **Freshness gates** use quote-packet receipt age (`recv_ns`), 5 s for exits and the entry model. Depth has its own stamp (`depth_ns`), checked ≤5 s by `liquid`, `summit_entry.friction` and the study.
* **Bid/ask vs depth alignment:** `liquid` and `sweep` require the first depth price to equal the quote within Rs 0.011. On 21 Dec all six fill snapshots aligned; depth was 0.01–1.18 s old.
* **Next-print execution:** really "next quote packet". On 21 Dec the last-trade stamp was never more than 2 s older than the trigger (576 distinct fills: 126 between 1 and 2 s, 0 beyond), so for liquid near-the-money weeklies the practical error is the ~1 s exchange-stamp jitter plus print/quote divergence, not minutes-old prints. LOW observed impact, but the docstring claim is not what the code does.
* **Unfilled entry:** lapses after 3 s (10 s if the engine stalled); logged; the account releases the owner. No partial fills anywhere.
* **Unfilled Pressure exit:** `pressure_unfilled`, the signal is dropped, not retried (summit_policy.py:290-293). Signal expires after 5 s; fill needs a quote received ≥1 s after the signal (289).
* **Depth short on entry:** nothing happens in the engine — the paper order is always filled in full at LTP. `summit_entry.friction` returns None → "fallback" → trade kept (by design: "never trim for depth").
* **Which price drives later decisions:**

| Decision | Price used |
|---|---|
| Lot count, capital carry | LTP entry, LTP exit, no fees |
| Stop, target, lock arm, trail, peak | LTP vs LTP entry |
| Summit "cheaper re-entry" | previous LTP exit vs new reference price |
| Pressure "losing" | best bid vs entry **ask** |
| Late take +3 % | best bid vs LTP entry |
| Advanced Entry friction | swept ask and bid for `cash // (ask×65)` lots, fees not reserved (can differ by a lot from the engine's own quantity) |
| Study net | ask/bid (touch), swept (depth), ±25 bp (stress), quantities recomputed with fees reserved |

Five different bases. None of them is wrong alone; together they mean no number on the screen is the money a real account would hold.

---

### 6. How the execution model should be corrected (design only)

One function, used for the decision, the booking and the capital:

```
def executable(side, snap, contract, qty, now):
    q = quote(contract)                       # bid, ask, sizes, recv time
    if not (0 < q.bid <= q.ask) or now - q.recv > MAX_QUOTE_AGE:   return None, "stale quote"
    d = depth(contract)                       # up to 5 levels, own stamp
    top_px, top_sz = (q.ask, q.ask_sz) if side == BUY else (q.bid, q.bid_sz)
    if qty <= top_sz:                         return Fill(top_px, qty, levels=1), ""
    if now - d.recv > MAX_DEPTH_AGE or abs(d.px[0] - top_px) > TICK or not monotone(d):
                                              return None, "depth unverified"
    value, left = 0, qty
    for px, sz in d.levels:
        take = min(sz, left); value += take * px; left -= take
        if left == 0:                         return Fill(value / qty, qty, levels=k), ""
    return None, "visible depth short by %d" % left

def buy_all_in(cash, ...):                   # all-in preserved, never trimmed for liquidity
    lots = floor(cash / (ask * LOT))
    while lots > 0:
        f = executable(BUY, ..., lots * LOT, now)
        if f is None: return None, reason     # record; do NOT fall back to LTP
        if f.value + fees(f, BUY) <= cash: break
        lots -= 1                             # affordability only
    book entry = f.avg ; cash -= f.value + fees

def mark(position):  executable(SELL, ..., position.qty, now).avg   # what stops/locks/peaks read
def sell(position):  f = executable(SELL, ...); cash += f.value − fees(f, SELL)
```

Rules: (a) the entry basis stored on the position is `f.avg`; (b) stops, lock arm, trail, peak, Pressure "losing" and the late take all read `mark()` against that basis; (c) capital is net of charges, so the next lot count is honest; (d) when `executable` returns None the engine records an explicit "unpriceable" state and keeps the LTP figure only as a labelled shadow, never as capital; (e) keep the current LTP ledger running side by side for at least 20 sessions so the difference is measured, not assumed.

Validation plan (no replay needed for the first three):
1. Unit cases: qty ≤ top; qty spanning 2, 5 levels; short depth; stale depth; top mismatch; crossed quote; lot boundary where fees remove one lot.
2. Recompute the 237 Summit trades from saved `depth.csv`: the function must reproduce `depth_entry` / `depth_exit` to 1e-6.
3. 21 Dec: must give 102.1667/113.92, 102.50/86.6937, 122.15/110.2909 and −14,269.97.
4. Shadow in live for 20 sessions: log, per fill, LTP price, quote price, swept price, sizes, ages. Report the distribution, the count of unpriceable fills and the number of decisions (stops, locks, lot counts) that differ between the two bases. Only that last count tells whether the basis matters to profit.

What five-level depth cannot tell you, whatever the code does:
* **Queue priority and latency.** Displayed size is what was there up to 1 s ago for everyone. A retail order arriving 200–500 ms later meets what is left.
* **Hidden and replenishing liquidity** (iceberg orders, market makers refilling) — can make real fills better than a sweep; cancellations ahead of a momentum order make them worse. Entries here are momentum triggers, the adverse case.
* **Market impact** of a Rs 1 lakh order is small for near-the-money weeklies (1–2 levels, ~4 bp measured). The study's large days are different: orders up to 9,945 units (about Rs 4.9 lakh) and those are exactly the trades the depth test could not price.
* **Order type risk.** A market order sweeps; a limit at the ask may be left partly unfilled on a moving premium. The paper engine has neither concept.
* Freeze-quantity slicing adds legs and time between legs.

---

### 7. Claim ledger

#### §06 (execution part)

| Claim | Verdict | Evidence |
|---|---|---|
| Plan + Pressure vs Summit: 17,13,839.34 / 17,51,187.86 / +37,348.52 (ask/bid, 41 days) | VERIFIED | `daily.csv` sums |
| Depth 28 days 7,26,513.73 / 7,57,010.31 / +30,496.59 | VERIFIED WITH LIMITATIONS | Recomputed. The 13 missing days hold 57 % of the money |
| +25 bp: 15,29,598.56 / 15,65,597.85 | VERIFIED | Recomputed |
| Intact 34: 12,23,169.82 / 12,63,424.75 | Not recomputed by me | — |
| Only three distinct Pressure exits, all Opening Range puts | VERIFIED | 12 rows = 3 events × 4 accounts |
| 30 Oct 585 vs 390; 13 Nov 520 vs 195; swept 159.2833 / 169.8188 vs 159.30 / 169.85 | VERIFIED | `depth.csv` levels |
| Third trade had a buy-side depth mismatch | VERIFIED | depth top 132.00 vs ask 134.80 |
| `liquid` approves aggregate depth, `_own_exit` books the top bid for the whole order | VERIFIED | summit_policy.py:131-150, 291-295 |
| "Verify the effect on capital and subsequent lots" | Answered: Rs 9.75, Rs 16.25, Rs 0; no lot changed | Section 3 |
| (Implied) this is the main execution weakness | **MISLEADING by omission** | Same error with no check at all in the late take (Rs 1,186); 70–74 % of all fills exceed top size; 56–62 % of fills are booked off the book |

#### §09

| Claim | Verdict |
|---|---|
| Four accounts match on source, contract, fill times, prices, units, ask/bid, gross, exit reason | VERIFIED |
| Each finished at 85,553.75 gross | VERIFIED |
| Per-trade gross, ask/bid, units, net at quotes; totals −14,446.25 / −14,162.77 | VERIFIED to the paisa |
| After-cost balance 1,11,248.35 → 85,837.23; giveback 25,411.12 | VERIFIED |
| Best bid showed 390 of 975, 910 of 1,040, 585 of 715; all three exits needed deeper levels | VERIFIED |
| Swept −14,269.97; stress −15,595.81; charges 811.77 | VERIFIED |
| Opening winner: 11,456.25; 11,553.75 at the ask; fees 305.40; 260 at the ask; swept 11,154.12 | VERIFIED |
| "Net at quotes" presented as the after-cost result | **MISLEADING**: the paper account's own prices plus fees give −15,257.04, never stated; the quote path keeps decisions made on another price |
| "The new verifier … did not … verify broker queue priority" | VERIFIED (honest limit) |

#### §22

| Claim | Verdict |
|---|---|
| Rs 1,00,000 each session; whole 65-unit lots; compounding inside the day | VERIFIED (1,948 trades, 0 mismatches) |
| Charge formula | VERIFIED as coded; rates match the current published schedule |
| "Fixed study assumption. No broker contract notes" | VERIFIED; brokerage is Zerodha's while the feed is ICICI |
| 3,510-unit slice | INSUFFICIENT EVIDENCE on the current exchange/broker cap; effect ≤ Rs 2,266 in 41 days |
| Touch = ask/bid; depth sweeps; stress ×1.0025 / ×0.9975; missing depth stays missing | VERIFIED (score.py:84-126) |
| "A reprice can recompute affordable quantities while holding decisions fixed. It cannot regenerate the decision path." | VERIFIED, and it is the central limit: decisions ran on LTP and fee-free capital |

---

### 8. Findings by severity

| # | Severity | Finding | Where |
|---|---|---|---|
| F1 | HIGH (reliability of every conclusion, not a coding slip) | Engine books and decides on last traded price; 62 % of entries and 56 % of exits in the 41-day Summit ledger are outside the bid/ask of the same snapshot. Stops, locks, re-entry rule and lot counts inherit it. | paper.py:1500, 1597-1604, 991-1002; conductor.py:820, 875 |
| F2 | HIGH (evidence gap) | Depth pricing exists for 28 of 41 days; the missing 13 carry 57 % of the result. Full-size executability is unproven where the profit is. | daily.csv; Doc 150 says so, Doc 162 §06 table hides the proportion |
| F3 | MEDIUM | Engine capital is gross of charges; lot counts for later trades are computed from money a real account would not have (≈0.28 % per round trip, compounding intraday). Study ledgers correct the money but not the decisions. | paper.py:1803 |
| F4 | MEDIUM | Account exits at the best bid for the whole quantity with no size check: late take, takeover, no-underlying exit. Rs 1,186 over-credit on 10 late takes. | conductor.py:1626, 715, 758 |
| F5 | LOW money / MEDIUM design | Pressure approves on aggregate depth and books the top bid. Rs 26 across all saved events; no lot or decision changed; zero live occurrences. | summit_policy.py:131-150, 295 |
| F6 | MEDIUM (presentation) | 21 Dec headline uses the quote basis (−14,162.77), which is better than the account's own prices after fees (−15,257.04). | Doc 162 §01, §09 |
| F7 | LOW | "Next print" is "next quote packet"; LTP can be up to ~1–2 s older than the trigger. No larger staleness seen on 21 Dec. | engine_main.py:1979; feed_core.py:195-223 |
| F8 | LOW | Five price bases across decisions (table in section 5); Pressure "losing" uses the ask while P&L uses LTP. | summit_policy.py:302 |
| F9 | LOW | Freeze/slice figure unconfirmed; brokerage assumes a broker the system is not connected to. | config.py:51; score.py:43 |

### 9. Self-challenge of the three strongest findings

* **F1.** Could the bid/ask in `depth.csv` be from a different instant than the fill? No: the event is written in the same engine step from the same row that supplied the LTP (`conductor.step` 496-500, `_live_depth`), and the study rejects events more than 0.01 s from the fill. Could it be harmless? In the sum, largely yes (prints are on average 5–13 bp better than quotes, already removed by the touch ledger). In decisions, unknown — nobody has counted how many stops/locks flip. **Survives as a reliability finding; its profit effect is unmeasured, and I do not claim a direction.**
* **F5 (Pressure).** I tried to make it matter: lot boundaries after each exit are Rs 5,025 and Rs 6,540 away against an over-credit of Rs 9.75 and Rs 0. **It does not matter in any saved case.** Survives as a code defect only.
* **F7.** My first reading suggested stale prints could be booked. The 21 Dec data (0 of 576 fills with a print more than 2 s older than the trigger) does not support material staleness. **Downgraded to LOW.**

### 10. What ChatGPT did well here

* The fee schedule is right and current, including the 0.15 % STT.
* Four pricing scenarios with quantities recomputed after fees, unpriceable days left unknown rather than zero, and same-date comparisons. The arithmetic reproduces exactly.
* It found and disclosed the Pressure/top-bid inconsistency in its own code, and the print-versus-ask difference on 21 Dec.
* Depth events are matched to raw packets and rejected when stale or misaligned.

### 11. Not verified

* The current NSE freeze quantity and any ICICI brokerage plan (no primary PDF opened, no contract note).
* The "intact 34 recordings" row, and the raw-tape alignment of depth packets (I trusted the `aligned` flag; replays and tapes were out of bounds).
* Whether any historical stop, lock or lot count would differ on a quote basis — this needs the shadow ledger in section 6, not a replay.
* Real fills: there are none. Everything above is paper.


---

# Appendix A04: Advanced Entry, option mathematics and Greeks

## A04 | Advanced Entry, option mathematics and Greeks — independent audit of Doc 162 §07, §08, §10, §12

Auditor: Agent 4. Read-only. No project code was run or imported; every number below was either read from a saved
file or recomputed in my own scratch scripts (`audit162/a04/bs.py, mc.py, fp.py, ex.py, tr.py, em.py`, outside the repo).
No web pages were fetched; literature references at the end are cited from memory and should be treated as pointers.

### 0. Bottom line

1. **The mathematics on the page is right.** Sign conventions, units, the quadratic root, the worked example and the
   delta clamp are all correct, and the logged Greeks reproduce from Black-76 to the third decimal. The
   delta-gamma approximation itself is *not* a weak point: over a ±40-point move at T = 1.23 days its error is
   ≤ ₹0.03 on a ₹114 premium.
2. **The decision rule built on that mathematics has no demonstrated ability to decline anything, and good structural
   reasons why it rarely will.** In every saved record that exists (21 Dec live, the completed 18 Dec replay, the
   partial 3 Nov replay) there are 22 readings, 11 on eligible triggers, and **0 actual declines**. Every Leader
   (`ts_c20_9y`) trigger with data — the book that supplied 24 of the 43 target non-movers — was "protected" (8 of 8).
3. **The path counts are statistically indistinguishable from a coin-flipping random walk.** A driftless Brownian
   null with the recorded Greeks gives reach ≈ 0.32–0.42 and clear ≈ 0.62–0.67 under the code's own 15-second
   sampling; the six logged 21 Dec values are reach 0.23–0.56, clear 0.56–0.69. Under that null the code's "weak"
   flag still fires 30 % of the time at n = 6 and 6–13 % at n = 13–30. The thresholds (1/3, 1/2, six paths, ±3 %,
   3 minutes, 15 s, 90 min) are not derived and were not fitted to any data; Doc 151 itself calls them "initial
   hypotheses".
4. **The 43 / 32 objective has never been tested.** Advanced Entry has been evaluated historically on exactly one
   complete date (18 Dec: identical trades and P&L to Summit) and the morning of one more. Nothing in the repository
   shows how many of the 43 non-movers it would decline or how many of the 32 runners it would keep.
5. Doc 162's own description of all this is, with small exceptions, accurate and candid. The fault is not in the
   reporting; it is that an untested veto with arbitrary thresholds was made part of the live `conductor` policy.

---

### 1. Independent derivation and unit audit

#### 1.1 Premium change

For a long option with value V(F, σ, t), a second-order expansion in the forward and first-order in σ and t:

    dV ≈ Δ·dF + ½Γ·dF² + 𝒱·dσ + Θ·dt        (+ vanna·dF·dσ + ½volga·dσ² + charm·dF·dt + ⅙speed·dF³ …)

Call: Δ > 0. Put: Δ < 0. Γ ≥ 0, 𝒱 ≥ 0, Θ ≤ 0 for both. Define the *favourable* move x = s·dF with s = +1 (CE),
−1 (PE). Then Δ·dF = |Δ|·x for both rights and dF² = x². Buying at the swept ask A and liquidating at the swept
bid, with per-unit fees, the net result is

    net(x, v, m) = |Δ|x + ½Γx² + 𝒱v + θ_min·m − F,     F = A − B_bid + fees/unit

`summit_entry.py:161-170` implements exactly this (`d = abs(delta)`, `sign*(z.future-start.future)` at line 143,
`pnl = underlying + vega*div + theta*minutes - cost`). **Signs: correct for calls and puts.**

#### 1.2 Units, traced to source

| Quantity | Where produced | Unit | Verdict |
|---|---|---|---|
| delta | `apex/greeks.py:155`, Black-76 N(d1) / N(d1)−1 on the **synthetic forward** (ATM parity, `greeks.py:167-180`, `engine_main.py:1059`) | premium ₹ per forward point | correct |
| gamma | `greeks.py:156` pdf/(F·σ·√T) | ₹ per point² | correct |
| vega | `greeks.py:159` F·pdf·√T / 100 | ₹ per 1 vol **point** | correct; consistent with `iv` stored as `iv_all*100` (`engine_main.py:1072`) |
| theta_min | `greeks.py:157-158` θ_year / 365 / **375** | ₹ per **trading minute**: one calendar day's decay spread over the 375-minute session | see 1.4 |
| T | `greeks.py:43-47` calendar seconds to 15:30 on expiry / (365·86400), floor 600 s on expiry day | calendar years | correct |
| IV | bisection/Newton on the option **mid**, forward = synthetic (`engine_main.py:1046-1070`) | % points, rounded to 0.01 | correct |
| underlying in the entry model | **futures mid** `(bid+ask)/2` of `fut_id` (`summit_entry.py:92-101`) | points | proxy, see 1.3 |
| rounding | delta 3 dp, gamma 5 dp, theta 4 dp, vega 2 dp (`engine_main.py:1079-1083`) | | immaterial (<0.3 %) |

Check against the journal: 21 Dec 09:59:35, 25600 CE, mid 102.475, IV 14.63, T = 1.2295 d. My Black-76 gives
delta 0.5562, gamma 0.00182, theta_min −0.0932, vega 5.875. Logged: 0.556, 0.00181, −0.0933, 5.88. **Match.**
The implied synthetic forward is 25,629.8 against a futures mid of 25,655.85 (the monthly future carries ~26 points
more basis than the weekly forward).

#### 1.3 Futures versus the option's forward

The Greeks are sensitivities to the weekly synthetic forward; the model multiplies them by changes in the monthly
futures mid. Level differences cancel; what is lost is the *change* in basis over 15–180 s (typically ±1–3 points
of noise, i.e. ±₹0.5–1.7 at |Δ| ≈ 0.55). Because the IV series is solved against the synthetic forward, the identity
"mid change = Δ·dF_syn + 𝒱·dIV + Θdt" holds for the forward, not the future, so the model's revaluation of a past
path differs from what the option's mid actually did by ≈ Δ·(dF_syn − dF_fut). Magnitude: comparable to the
friction term (₹0.57), small against the ₹3 barrier. Doc 151 discloses the proxy. **LOW.**

#### 1.4 Theta: trading-minute convention, a double count, and expiry day (LOW–MEDIUM)

* `theta_min` is 3.84× the calendar-minute rate (1440/375). Doc 162 §07 says "theta the per-minute premium change"
  and "at unchanged IV" without stating this; Doc 151 does say "theta per trading minute".
* **Internal inconsistency.** IV is computed on the calendar clock. If premiums really decay on the session clock,
  the calendar-clock IV of a fixed contract must drift down intraday by (θ_trd − θ_cal)/𝒱 per minute. The path
  revaluation then charges `theta*minutes` **and** `vega*div`, i.e. it counts the excess decay twice. If premiums
  decay on the calendar clock instead, IV is flat and the model simply charges 3.84× too much. Either way the excess
  is (θ_trd − θ_cal)·t = 0.74·|theta_min|·t.
  * Magnitude at 21 Dec values (theta_min −0.093): **₹0.21 per 3 minutes**, 0.2 % of premium, 7 % of the ₹3 target.
  * Evidence consistent with the double count: the 25650 PE's logged IV fell from 15.81 (09:20:59) to 14.41
    (11:01:59), −0.042 vol points per 3 minutes; session-clock decay predicts −0.036. One contract, one day,
    confounded with a genuine fall in volatility — suggestive, not proof.
* **Expiry day.** On a 0-DTE contract all remaining life is session time, so the calendar rate is the correct one
  and `theta_min` is overstated 3.84×. The repository already knows this: `apex/engine/cmt_hold.py:20-22` and
  `apex/engine/reach.py:17-19` (measured 0.22 of theta_min on expiry days). `summit_entry.py` applies no such
  correction. Consequences (my Black-76, ATM, IV 14 %):

  | Time to expiry | Premium | 3 % target | 3 × theta_min (model) | 3 × calendar theta (correct) |
  |---|---|---|---|---|
  | 5.5 h (10:00) | 35.9 | 1.08 | 0.63 | 0.16 |
  | 3 h (12:30) | 26.5 | 0.80 | 0.85 | 0.22 |
  | 1 h (14:30) | 15.3 | 0.46 | 1.47 | 0.38 |

  From about midday on expiry day the model's three-minute decay charge exceeds the whole +3 % target, so the
  displayed `break_even_points` / `target_points` are inflated: by about a third at 10:00, about 55 % at 12:30 and
  over 100 % by 14:30 (shortfall C 1.91 vs 1.44, 1.78 vs 1.15, 2.02 vs 0.93). I tested whether this also
  distorts the veto: under a driftless null P("weak") rises only from 0.18 to 0.23 at one hour to expiry, because
  the barriers there are a few ticks wide and are hit within the first sample anyway. So this is a **reporting error
  on expiry day and a modest decision bias**, not a critical defect. It matters because **82 of the 237 archived
  trades and 20 of the 32 runners are expiry-day trades** (`doc150/results/trades.csv`, `dte` = 0).
* On expiry day ±3 % of a ₹15–35 premium is ₹0.5–1.0, i.e. one to two futures points. The "+3 % before −3 %"
  outcome there is decided by sub-15-second microstructure noise. It cannot discriminate anything.

#### 1.5 Intrinsic versus extrinsic

Not modelled separately and it need not be at these moneyness levels (|Δ| 0.52–0.66). `greeks.py:160-164` substitutes
delta ±0.99 and zero gamma/theta/vega when IV cannot be solved (premium ≤ intrinsic + 0.05); `decision` then
requires `iv > 0` and `vega > 0` (`summit_entry.py:206-208`), so such a contract falls back rather than being
mis-modelled. Correct.

---

### 2. Break-even and +3 % formulas

Shortfall to recover over three minutes at unchanged IV: C_BE = F − 3θ, C_3% = F + 0.03B − 3θ. Since θ < 0,
−3θ = +3|θ| is **added** — sign correct (`summit_entry.py:221-222`: `cost-3*theta`, `cost+TARGET*premium-3*theta`).

Solve ½g x² + d x − C = 0, x > 0: x = (−d + √(d² + 2gC))/g. Multiply by the conjugate:
x = 2C / (d + √(d² + 2gC)). This is the positive root, numerically stable as g → 0 (→ C/d).
`required_points` (`summit_entry.py:37-42`) is exactly this. **Algebra verified.**

Worked example (B 100, F 0.60, d 0.5, g 0.002, θ −0.10/min):

* Break-even: C = 0.60 + 0.30 = 0.90 → x = 1.8/(0.5 + √0.2536) = **1.794** ✔ (doc: 1.79)
* +3 %: C = 3.90 → x = 7.8/(0.5 + √0.2656) = **7.682** ✔ (doc: 7.68); check 0.5·7.682 + 0.001·7.682² = 3.900 ✔
* IV −0.5 point × vega 4: C = 5.90 → 11.53 points ✔ ("adds ₹2" is correct)

The live record agrees: 09:59:35, F 0.5662, B 102.6, θ −0.0933, d 0.556, g 0.00181 → 1.518 and 6.979 logged; I get
the same. **Code matches the document.**

One inconsistency of basis, not of algebra: the formula's "at unchanged IV" uses session-clock theta (1.4).

---

### 3. Constant Greeks, the delta clamp and neglected terms — magnitudes

#### 3.1 How much do the Greeks move? (Black-76, K 25600 CE, F 25650)

| T, IV | Δ at −40 / 0 / +40 | Γ change at ±40 | Delta-gamma error at ±20 | at ±40 |
|---|---|---|---|---|
| 1.23 d, 14.6 % | 0.520 / 0.593 / 0.662 | +2.8 % / −6.0 % | ₹0.003 | ₹0.02–0.03 (0.02 % of premium) |
| 5.23 d, 13 % | 0.513 / 0.553 / 0.592 | +1.0 % / −2.0 % | ₹0.001 | ₹0.005 |
| 0.23 d (expiry 10:00), 14 % | 0.545 / 0.712 / 0.842 | +16 % / −29 % | ₹0.03 | ₹0.21–0.28 (0.3–0.4 % of premium) |

Delta moves a lot (that is what gamma is for) but the *second-order* expansion already captures it. **"Constant
Greeks over three minutes" is an adequate approximation at T ≥ 1 day and tolerable on expiry morning.** It degrades
in the last 1–2 hours of expiry day.

#### 3.2 The clamp to delta ∈ [0, 1]

`u = clamp(dx, −d/g, (1−d)/g)`, value flat below zero local delta and slope 1 above delta one
(`summit_entry.py:167-169`). With d 0.556, g 0.00181 the clamp binds at −307 and +245 points — unreachable in three
minutes. It can bind only when Γ ≥ ~0.01 (last hour of expiry). When it binds it is the right shape (it stops the
parabola turning upward on an adverse move). **No material consequence. Sound.**

#### 3.3 Neglected terms for a 20-point move with ±0.3 vol-point IV change over 3 minutes

| Term | T = 1.23 d | T = 0.23 d |
|---|---|---|
| vanna·dF·dσ | ₹0.036 | ₹0.081 |
| ½ volga·dσ² | ₹0.001 | ₹0.002 |
| charm·dF·dt | ₹0.002 | ₹0.017 |
| ⅙ speed·dF³ | ₹0.003 | ₹0.032 |
| full reprice vs 2nd-order | ₹0.03–0.05 | ₹0.08–0.11 |

All below a tenth of the friction term. The Taylor truncation is **not** where the model's error is. The material
unmodelled effects are, in order:

1. **IV measurement noise through vega.** Logged inter-quartile range of 3-minute IV change is 0.25–0.69 vol points;
   at vega 5.4–6.0 that is ₹1.5–4 of premium — the same size as the ±₹3 barrier. IV here is solved from a
   two-sided mid and a two-strike parity forward, so much of this is quote noise, and it is applied as if it were a
   real, repeatable premium move.
2. **Discrete monitoring** (section 4.5): ₹1.1 effective barrier shift.
3. **Session-clock theta / double count** (1.4): ₹0.2 per 3 minutes, more on expiry day.
4. **Futures-versus-forward basis noise** (1.3): ₹0.5–1.7.
5. **Spread widening and depth at exit.** The friction F is the spread *now* for the full size. It is held constant
   along every historical path. A 1-tick widening on exit (₹0.05–0.10 per side) is small; the loss of depth in a
   fast move is not modelled at all.
6. **Skew moving with spot.** Captured implicitly, because the same contract's historical IV change is replayed
   alongside the futures move, but at the moneyness the contract had *then*, with the vega it has *now*.
7. **Jumps.** Not modelled; only the past 90 minutes of this session are resampled, so a jump enters only if one
   already happened.

---

### 4. The path-counting design: what is derived and what is arbitrary

| Design element | Code | Status | Comment |
|---|---|---|---|
| 3-minute horizon | `HORIZON = 180` | **Arbitrary** | Not tied to any book's holding time. Archived non-movers: median hold 264 s; runners: median 834 s (`trades.csv`). |
| 15-second samples | `STEP = 15` | **Engineering choice** (memory) | Costs barrier accuracy, 4.5. |
| 90-minute history | `HISTORY` | **Arbitrary** | Caps n at 30. Mixes the open with late morning. |
| Non-overlapping windows | `range(end, end-HISTORY, -HORIZON)` | **Sound heuristic** | Avoids counting one push many times; does not make windows independent (volatility clusters). |
| Latest minute excluded | `end = (now-60)//15*15` | **Sound** | Guarantees no look-ahead. I confirmed no path uses data later than now − 59 s. |
| Minimum six paths | `MIN_PATHS = 6` | **Arbitrary** | See 4.3: at n = 6 a one-third reading has a 95 % interval of 4 %–78 %. |
| Match prior one-minute direction | lines 146-149 | **Heuristic** | Conditions on one bit; no evidence it carries information. Halves n. |
| Current Greeks on earlier moves | line 142-144 | **Approximation, disclosed** | See 4.4. |
| ±3 % barriers | `TARGET = .03` | **Borrowed from the label**, not derived | +3 % matches the non-mover label; −3 % corresponds to no stop any book uses (−10 % / −15 %). |
| reach ≤ 1/3 and clear ≤ 1/2 | line 261 | **Arbitrary, unfitted** | Doc 151: "initial hypotheses, fixed before the comparison". Not derived from the barrier geometry: under a driftless walk the expected values are ≈ 0.39 and ≈ 0.64 (4.2), so the rule asks for "a bit below random" on both. |

Nothing in this table was fitted to historical data. That is a virtue for hindsight-avoidance and a vice for
validity: the numbers have neither a derivation nor an empirical basis.

#### 4.1 What the path count actually measures

The paths are the last 90 minutes of *unconditional* futures and IV moves, signed toward the candidate's side. They
are not past occurrences of this setup. The statistic therefore answers: "in three-minute blocks this morning, did
the tape move my way by more than cost + 3 % before moving against me by 3 % − cost?" That is a trailing
trend-plus-realised-volatility reading. For the same history a call's reach and a put's reach are near-complements.

#### 4.2 Null behaviour (my Monte Carlo, the code's own evaluator, 21 Dec 09:59:35 parameters)

Driftless Brownian futures, σ per √minute as shown, IV random walk 0.25 vol-point per 3 min with −0.04 drift:

| σ (pts/√min) | reach, continuous | reach, 15-s | clear, continuous | clear, 15-s |
|---|---|---|---|---|
| 5 | 0.355 | 0.322 | 0.766 | 0.666 |
| 7 | 0.400 | 0.393 | 0.759 | 0.643 |
| 9 | 0.410 | 0.422 | 0.749 | 0.622 |

Logged on 21 Dec: reach 0.43, 0.23, 0.56, 0.33, 0.26, 0.27; clear 0.57, 0.69, 0.56, 0.67, 0.63, 0.60.
**Every clear rate sits inside the null band; the reach rates scatter around it by less than their sampling error.**
The same is true of the 18 Dec replay readings (clear 0.50–0.69). There is no sign that these counts contain
information beyond "the market has roughly its usual volatility".

Probability that the code declares `weak` under that null:

| n | σ = 5 | σ = 7 | σ = 9 |
|---|---|---|---|
| 6 | 0.30 | 0.32 | 0.32 |
| 9 | 0.13 | 0.17 | 0.19 |
| 13 | 0.10 | 0.12 | 0.14 |
| 19 | 0.06 | 0.08 | 0.10 |
| 30 | 0.04 | 0.06 | 0.08 |

So at the minimum sample the flag is a 30 % false alarm. Power: with a sustained adverse drift of 3 futures points
per minute (270 points against the side over the 90-minute history) `weak` fires only 40–77 % of the time; at
6 points per minute 69–99 %. **`weak` is in practice a detector of "the market has trended hard against this side
all morning".**

#### 4.3 Sampling error of "k of n" (Clopper–Pearson 95 %)

| n | k/n near 1/3 | interval | k/n near 1/2 | interval |
|---|---|---|---|---|
| 6 | 2/6 | 0.04 – 0.78 | 3/6 | 0.12 – 0.88 |
| 9 | 3/9 | 0.07 – 0.70 | 4/9 | 0.14 – 0.79 |
| 13 | 4/13 | 0.09 – 0.61 | 6/13 | 0.19 – 0.75 |
| 19 | 6/19 | 0.13 – 0.57 | 9/19 | 0.24 – 0.71 |
| 30 | 10/30 | 0.17 – 0.53 | 15/30 | 0.31 – 0.69 |

Even at the maximum of 30 paths, an observed one-third cannot be distinguished from one-half. These intervals assume
independent paths; volatility clustering makes the effective n smaller.

Concrete illustration from the saved data: 18 Dec 12:25:05 `spot_pb45` PE had 9 of 17 paths clearing cost. The
threshold is ≤ 8. **One path decided the outcome**; the trade was kept and lost ₹22,200.75.

#### 4.4 Are the paths comparable to the present state?

* Current Greeks are applied to moves made when the contract had different moneyness. A 100-point index move over
  90 minutes changes ATM delta by ~0.18 at T = 1.2 d; revaluing with today's delta is harmless (it asks "what would
  *this* option do on that move"). Applying today's **vega to that contract's old IV change** is not harmless: the
  old IV change reflects where the strike sat on the smile then.
* The paths are not conditioned on a trigger of any kind, on time of day (the open is in the sample for most of the
  morning), or on volatility state.
* One missing 15-second sample (a stale futures quote, a blackout, an engine step skipping that exact second, or the
  contract lacking a fresh quote or IV at that second) discards the whole 3-minute path (`summit_entry.py:138-140`,
  "never forward-fill"). On 21 Dec little was lost (13 of a possible 14 at 09:59:35).
* The tape lives only in memory (`EntryTape`, no persistence). **An engine restart puts the model back into fallback
  for 19+ minutes.**

#### 4.5 Does 15-second sampling miss barrier touches?

Brownian-bridge probability that the premium crossed a barrier between two samples both lying a distance
g below it: exp(−2g²/σ₁₅²), with σ₁₅ ≈ 0.556 × 7 × √0.25 = ₹1.95:

| Both samples below the barrier by | P(crossed in between) |
|---|---|
| ₹0.5 | 0.88 |
| ₹1.0 | 0.59 |
| ₹2.0 | 0.12 |
| ₹3.0 | 0.01 |

The Broadie–Glasserman–Kou continuity correction puts the effective barrier shift at 0.5826·σ₁₅ ≈ **₹1.13**, against
barrier distances of ₹3.64 (target), ₹2.51 (adverse) and ₹0.57 (cost recovery). In simulation the 15-second grid
misses 13–15 % of true +3 % touches, mislabels reach on 7–15 % of paths and mislabels **clear on 15–26 % of paths**
(clear rate 0.75 continuous → 0.62–0.67 sampled). The cost-recovery count — the condition that actually blocked
every near-decline in the saved data — is the one most distorted by the sampling.

#### 4.6 Warm-up and fallback share

Six paths need 6 × 180 s of frames plus the excluded 60 s: with the tape starting at 09:15:00 the earliest
non-fallback reading is **09:34:00** ("about 19 minutes" — VERIFIED; `engine_main.py:2417` shows the same
`required_s`). It also needs the candidate contract to have had a fresh two-sided quote and solvable IV at every
sample since 09:15.

* Archived Summit trades triggering before 09:34 (guaranteed fallback): **36 of 237 (15 %)**; 4 of the 43
  non-movers; **9 of the 32 runners**; by book: Breakout 13 of 24, Pullback 17 of 42, Leader 6 of 128.
* Saved readings: fallback on 5 of 22 (4 for path count, 1 for depth); on eligible triggers 4 of 11.

---

### 5. The decision rule

#### 5.1 Exactly what the code does (`summit_entry.py:187-266`)

Fallback (never a veto) if any of: no tape; stale candidate or opposite quote (age > 5 s); invalid Greeks; untrusted
future; depth cannot fill the whole all-in quantity through five levels on both sides or is older than 5 s; fewer
than two fresh peers; no stored frame at exactly −15 s and −60 s holding both contracts; fewer than six paths.

    own_L      = bid_now − ask_L            (own premium rose through its spread)
    sold_L     = ask_now − bid_L            (own premium fell through its spread if < 0)
    opposite_L = oppbid_now − oppask_L
    cover_L    = oppask_now − oppbid_L
    push_L     = sign × (fut_now − fut_L)                    L ∈ {15 s, 60 s}

    protected = backing ≥ 2  OR  any_L( own_L > 0  OR  (cover_L < 0 AND push_L > 0) )
    weak      = 3·reached ≤ n  AND  2·cleared ≤ n
    reversal  = push_15 < 0 AND opposite_15 > 0 AND sold_15 < 0            (15 s only)
    absorbed  = any_L( push_L ≥ break_even_points AND own_L ≤ 0 )
    DECLINE   = NOT protected AND against ≥ 2 AND weak AND (reversal OR absorbed)

Doc 162 §08 describes this correctly.

#### 5.2 How often can a decline even occur?

Logically, 3 of the 32 combinations of (protected, against ≥ 2, weak, reversal, absorbed) decline. Practically:

* **Protection fires on noise.** "Own bid above the ask of 15 or 60 seconds ago" needs a premium rise of one spread
  (₹0.25–0.30) on an option whose 15-second standard deviation is ≈ ₹2. For a pure random walk P(own₁₅ > 0) ≈ 0.45,
  P(own₆₀ > 0) ≈ 0.48, **P(either) ≈ 0.63**, before peer backing and the cover test are added. Entry books fire in
  the direction of a recent move, which pushes this higher.
* **The peer vote has no dead-band and mostly restates the futures' own last minute.** `x < 0` / `x > 0` on raw
  one-minute returns (`summit_entry.py:226-227`). At 11:11:39 Fin Nifty's return was −0.0000245 (0.6 of an index
  point) and counted as a full vote against. Bank Nifty, Fin Nifty and a NIFTY heavyweight basket are close to
  NIFTY itself: in 19 of the 21 saved readings the peer majority has the same sign as the futures' 60-second push;
  in the two exceptions either the peer returns or the push were close to zero. "Peers", the direction-matched path group, `reversal` and `absorbed` are
  all functions of the futures' last 15–60 seconds. The three conditions are not three independent pieces of
  evidence.
* **`weak` requires clear ≤ ½ while the null value is ≈ 0.64.**

Empirical count over all 22 saved readings (21 Dec live 7; 18 Dec replay 9; 3 Nov partial replay 6):

| Stage | Readings | Eligible only |
|---|---|---|
| Logged | 22 | 11 |
| Complete inputs and ≥ 6 paths | 17 | 7 |
| Not protected | 5 (4 market events) | 1 |
| …and against ≥ 2 | 5 | 1 |
| …and reversal or absorbed | 5 (all `reversal`; `absorbed` never fired) | 1 |
| …and weak → decline | 2 (one event, 18 Dec 09:50:11, blocked upstream anyway) | **0** |

Zero declines in 11 eligible triggers bounds the true decline rate below 24 % at 95 % — the data cannot say more.
The structure says it will be a few per cent of triggers at most.

**The safeguard did not mark winners in this sample.** Protected triggers that became trades: 8, of which 2 won
(18 Dec 09:21 +1,521; 18 Dec 10:13 +4,621.50) and 6 lost. Unprotected triggers that became trades: 2, one win
(21 Dec 09:21, +11,456.25) and one loss (18 Dec 12:25, −22,200.75). None of the ten was a ≥ 20 % runner, so runner
preservation is untested even anecdotally. The sample is tiny and one of the three dates is an incomplete run.

#### 5.3 The seven 21 Dec evaluations (`data/paper/conductor_2026-12-21.jsonl`; `trial_entry` is identical)

Common: `version entry-v1`. Greeks are for the candidate contract; friction in ₹ per unit.

| | 09:20:59 | 09:58:59 | 09:59:35 | 10:09:47 | 10:31:47 | 11:01:59 | 11:11:39 |
|---|---|---|---|---|---|---|---|
| Book / contract | Breakout 25650 PE | Breakout 25650 PE | Leader 25600 CE | Opening 25650 PE | Filler 25700 PE | Breakout 25650 PE | Leader 25600 CE |
| Upstream | eligible | blocked | eligible | eligible | blocked | blocked | blocked |
| delta / gamma | −0.523 / 0.00168 | −0.540 / 0.00182 | 0.556 / 0.00181 | −0.607 / 0.00174 | −0.656 / 0.00164 | −0.538 / 0.00189 | 0.558 / 0.00190 |
| theta_min / vega / IV | −0.1005 / 5.99 / 15.81 | −0.0937 / 5.91 / 14.63 | −0.0933 / 5.88 / 14.63 | −0.0927 / 5.70 / 14.93 | −0.0910 / 5.42 / 15.20 | −0.0940 / 5.80 / 14.41 | −0.0929 / 5.75 / 14.29 |
| bid / ask | 102.30 / 102.60 | 98.55 / 98.80 | 102.35 / 102.60 | 121.90 / 122.15 | 142.15 / 142.50 | 94.75 / 95.05 | 98.60 / 98.85 |
| units / swept buy / swept sell | 910 / 102.618 / 102.300 | 1105 / 98.803 / 98.518 | 1040 / 102.600 / 102.322 | 715 / 122.150 / 121.832 | 585 / 142.544 / 142.150 | 845 / 95.050 / 94.750 | 845 / 98.881 / 98.600 |
| friction | 0.612 | 0.562 | 0.566 | 0.673 | 0.812 | 0.581 | 0.571 |
| BE / +3 % points | 1.74 / 7.54 | 1.56 / 6.97 | 1.52 / 6.98 | 1.56 / 7.52 | 1.65 / 8.09 | 1.60 / 6.82 | 1.52 / 6.76 |
| peers for / against | 0 / 3 | 3 / 0 | 0 / 3 | 3 / 0 | 0 / 3 | 3 / 0 | 1 / 2 |
| 15 s: push / own / sold / opposite / cover | −7.10 / −3.75 / −3.20 / +2.35 / +2.80 | +10.55 / +4.70 / +5.20 / −4.60 / −4.30 | +1.60 / **+4.55** / +5.10 / −3.30 / −2.85 | +3.60 / +5.50 / +6.05 / −3.05 / −2.70 | −7.45 / −8.00 / −7.30 / +2.55 / +2.75 | +2.20 / +1.25 / +1.75 / −1.25 / −1.05 | +4.35 / +0.95 / +1.40 / −0.85 / −0.45 |
| 60 s: push / own / sold / opposite / cover | −2.45 / −4.50 / −3.85 / +1.50 / +1.95 | +21.65 / +12.05 / +12.55 / −11.40 / −10.95 | −22.75 / −9.80 / −9.25 / +7.35 / +7.75 | +6.10 / +6.80 / +7.35 / −3.80 / −3.55 | −16.00 / −13.95 / −13.20 / +4.15 / +4.45 | +9.50 / +1.90 / +2.40 / −2.40 / −2.10 | +10.30 / +1.80 / +2.25 / −2.20 / −1.80 |
| paths / group | 1 / both | 7 / direction | 13 / both | 9 / direction | 6 / direction | 19 / direction | 15 / direction |
| reached / cleared | – | 3 / 4 | 3 / 9 | 5 / 5 | 2 / 4 | 5 / 12 | 4 / 9 |
| **Protection that fired** | none | peers 3; own 15 s; own 60 s; cover both | **own 15 s; cover 15 s** | peers 3; own both; cover both | **none** | peers 3; own both; cover both | own both; cover both |
| weak (reach ≤ ⅓ and clear ≤ ½) | n/a | no (3/7, 4/7) | **no** (3/13 yes; 9/13 no) | no | **no** (2/6 yes; 4/6 no) | no (5/19 yes; 12/19 no) | no (4/15 yes; 9/15 no) |
| against ≥ 2 | yes | no | **yes** | no | yes | no | yes |
| reversal | yes | no | **no** (push₁₅ = +1.6) | no | yes | no | no |
| absorbed | no | no | **no** | no | no | no | no |
| Action | fallback (1 path) | keep | keep | keep | keep ("insufficient joint evidence") | keep | keep |
| 60 s / 180 s markout, ₹ | −3,555 / +1,749 | −147 / +6,590 | −3,907 / −11,099 | +372 / +2,380 | +5,626 / +7,381 | −3,186 / −7,880 | −3,265 / −988 |
| Trade result | **+11,456** | not taken | **−16,536** | **−9,367** | not taken | not taken | not taken |

(The values under weak/reversal/absorbed for protected rows are my computation; the code returns before computing
them, `summit_entry.py:254-255`.)

Three observations the document does not make:

* **The day's only winner was the trigger closest to a decline among those that traded.** At 09:20:59 it was
  unprotected, all three peers opposed, and `reversal` was true. Only the warm-up fallback (and the unknown `weak`)
  stood between it and a veto.
* The single unprotected, fully evaluated reading (10:31:47, blocked upstream) missed a decline by the clear
  count alone (4 of 6); its markout was +₹7,381 after three minutes.
* The two readings on which the model was most comfortable (peers 3/0, own and cover on both horizons) at
  09:58:59 and 11:01:59 went +₹6,590 and −₹7,880 after three minutes.

#### 5.4 Why the 09:59:35 Leader call was kept

1. **Protection.** `own_15 = 102.35 − 97.80 = +4.55 > 0` (and `cover_15 = −2.85 < 0` with `push_15 = +1.6 > 0`).
   One 15-second bounce is sufficient; the 60-second picture (−9.80, opposite +7.35, futures −22.75, peers 0/3) is
   never consulted once any protection is true.
2. Even with protection deleted, **two of the three decline conditions fail**:
   * `weak` false: 3 of 13 reach (≤ ⅓ ✔) but 9 of 13 clear (needs ≤ 6).
   * `reversal` false (needs `push_15 < 0`; it was +1.6) and `absorbed` false (`push_15` 1.6 ≥ BE 1.518 but
     `own_15` > 0; `push_60` negative).
   * `against ≥ 2` true.

Doc 162 §10 states only the clear-count failure. Doc 155 states both. The fuller statement is that **three
independent changes are needed, not one**: (a) require protection on the 60-second horizon as well, or drop the
15-second one; (b) drop or loosen the clear-rate half of `weak`; (c) evaluate `reversal` on the 60-second horizon
(it would be true: −22.75, +7.35, −9.25).

**Would any single reasonable change have declined it without hindsight? No.** And each of the three is
contradicted by the little evidence that exists:

* 18 Dec 10:13:43, Leader CE: the same shape (peers 0/3, own₁₅ +3.65, own₆₀ −2.10, push₆₀ −6.1). It was a
  **winner** (+₹4,621.50). Removing 15-second protection exposes it.
* Doc 155's proxy screen of this pattern on the archive: 30 Leader entries, 18 wins, net +₹1,12,946.85.
* Loosening `weak` to reach-only raises its null false-alarm rate at n = 13 from 10–14 % to 29–58 %.

A rule assembled to catch this one trade would be fitted to one observation.

---

### 6. The 43 non-movers and 32 runners

**Labels** (`research/audits/doc150/outcomes.py:80-88`, applied to the Doc 150 `conductor` ledger):
non-mover = `touch_pnl < 0` and `peak_pct < 3` (peak of the *paper print* path over the whole trade);
runner = `exit ≥ 1.2 × entry` at paper prices. I recomputed from `doc150/results/trades.csv`: 237 scored trades,
**43 non-movers losing ₹7,91,474.43, 32 runners, 25 long losses**; Leader supplies 24 non-movers and 16 runners.
All match. Note the label is whole-trade and print-based; the model's test is 3-minute and bid/ask-based. Doc 151
acknowledges the mismatch.

**Was Advanced Entry ever evaluated on those 237 trades? No.**

| Evidence | Exists? | Content |
|---|---|---|
| `doc151/results/` (signals.csv, targets.csv, …) | **No** | Never produced. |
| `data/replay/batch/doc151/` | 2 folders | 18 Dec complete; 3 Nov started 14:47, suspended at the owner's pause, incomplete. `coverage.json` lists 42 dates. |
| `doc151/interim_2026-12-18_older_four_accounts.csv` | Yes | 18 Dec: Advanced Entry = Summit (5 trades, −22,275.80 both); Entry + Exits + Pressure = Exits + Pressure. Zero effect. |
| 18 Dec replay journal | Yes | 9 readings: 5 eligible (1 fallback, 3 protected keeps, 1 unprotected keep), 4 blocked (2 diagnostic "decline" at 09:50:11 on one contract, 1 protected keep, 1 unprotected keep). **0 `entry_declined`.** |
| 3 Nov partial journal | Yes, incomplete | 6 readings to 10:14: 3 eligible (2 fallback, 1 protected keep). 0 declines. |

Requested quantities, over everything saved: signals evaluated 22 (11 eligible); with sufficient evidence 17 (7);
protected by the runner safeguard 12 of 17 (6 of 7); vetoable (unprotected, sufficient) 5 (1); actually declined
**0**. How many of these 22 correspond to the 43 / 32: 18 Dec contributes some of the 237 but I did not match
individual rows to labels, and no runner occurred among the ten trades taken.

**Missing observations needed to answer the question** for each of the 237 trigger times: the own and opposite
option bid/ask at t, t−15 s, t−60 s; futures mid at the same instants; five-level depth both sides at t; the
one-minute Bank Nifty / Fin Nifty / basket returns; and the 15-second futures and same-contract IV history for the
preceding 90 minutes. `trades.csv` has none of the lagged quotes. They exist only in the tick tapes, which this
audit may not replay. I have not invented a counterfactual.

**Is the model structurally capable of the goal?**

* *Preserving runners*: largely yes, but for the wrong reason — it preserves almost everything. 9 of the 32
  runners trigger before 09:34 and are untouchable; the rest are protected by any one-spread uptick.
* *Removing non-movers*: structurally very unlikely to matter. 24 of the 43 are Leader trades and every Leader
  reading on record was protected (8 of 8; one-sided 95 % lower bound on the protection rate 0.69). A further 4 of
  the 43 trigger before 09:34. If declines run at a few per cent of triggers and are no better than random at
  picking non-movers (base rate 43/237 = 18 %), the expected removal is of the order of one or two of the 43 —
  an order-of-magnitude argument, not a measurement.
* There is a real conceptual gap: a non-mover is a trade whose premium *never rises 3 % over its whole life*. The
  model asks whether unconditional 3-minute blocks earlier this morning would have. Nothing links the two.

---

### 7. Is the output a defensible probability? And what would be

#### 7.1 Verdict on the current output

As a **cost translation** (friction, break-even points, +3 % points, IV sensitivity) it is correct and useful to a
trader — outside expiry day (1.4). As an **estimate of the chance the premium appreciates** it is not defensible:
the path fractions are consistent with a driftless coin flip, carry ±0.2–0.35 sampling error, depend on 15-second
sampling artefacts, and have never been compared with outcomes. Doc 162 says as much ("No conversion of these
counts into calibrated win odds is justified"). The difficulty is that the code nevertheless **uses them as one leg
of a live veto**. In its present form the veto is closer to decoration than to a filter — which is also why it has
done no harm.

#### 7.2 Formulation A — closed-form feasibility under a local delta-gamma model (honest about what it is)

Map premium barriers to favourable-futures barriers with the same root:

    a = x(+h_up) = 2h_up / (d + √(d² + 2g·h_up)),      h_up = F + p_T·B        (target, net of costs)
    b = 2h_dn / (d + √(d² − 2g·h_dn)),                  h_dn = p_S·B − F        (the book's real stop, e.g. 10 %)

Let σ be futures realised volatility per √minute (trailing 20–30 minutes of 5-second mid returns, subsampled and
averaged to limit bid-ask bounce) and H the horizon. For driftless motion:

    P(reach a before −b, within H) = Σ_{n≥0} [ 2Q((a + 2n(a+b))/(σ√H)) − 2Q((a + 2b + 2n(a+b))/(σ√H)) ],
    Q = upper normal tail.     As H → ∞ this tends to b/(a+b).

I verified the series against a 0.05-second simulation (0.4065 vs 0.411; limit 0.408). With drift ν:
P∞ = (1 − e^{2νb/σ²}) / (e^{−2νa/σ²} − e^{2νb/σ²}); decay enters as ν ≈ θ_cal/d on the *calendar* clock.

What it is good for: it converts "cost and target against current volatility over the book's real holding time" into
one number without any path sampling, sampling error, or 19-minute warm-up (needs ~5 minutes of futures data).
**What it is not: a predictor of direction.** With zero drift it is geometry: b/(a+b). It should be shown, logged as
a feature, and given no veto on its own.

    # pseudocode — O(1), microseconds
    if stale(future) or stale(quote) or depth_unavailable: return None        # no opinion, never a veto
    F  = swept_ask - swept_bid + fees_per_unit
    th = theta_year/365/1440 if expiry_day else measured_session_share * theta_min
    a  = root(F + pT*B, d, g);  b = root_down(pS*B - F, d, g)      # decay enters as drift nu = th/d, not in a
    s  = realised_sigma(fut_mid_5s, 20min)          ;  if s is None: return None
    p  = two_barrier_series(a, b, s, H)             # 5 terms
    return dict(p=p, a=a, b=b, sigma=s, ratio=a/(s*sqrt(H)))

#### 7.3 Formulation B — calibrated empirical distribution of executable premium excursion (the one that could earn a veto)

* **Unit of observation:** every source-book trigger on every recorded tape (eligible or not, taken or not) —
  thousands of events rather than 237 — so that the model is not fitted to the account's own path.
* **Outcome, measured on quotes, not prints:** MFE_H = max over (t, t+H] of (bid − ask_t)/ask_t for the full size;
  MAE_H similarly; y = 1 if MFE reaches +x % before MAE reaches the book's own stop. H = the book's median hold.
* **State (all known at t, all already computed by `decision`)**: own₁₅, own₆₀, opposite/cover, push₁₅, push₆₀,
  friction/B, a/(σ√H) from Formulation A, time to expiry bucket, book. No more than four or five features; monotone
  bins or a regularised logistic; isotonic calibration.
* **Missing data:** any missing input → no opinion → the trigger stands. Never impute.
* **Cost at decision time:** a table lookup. Offline: one pass over stored quotes at trigger times; no engine replay
  of decisions is needed because the outcome is a property of the quote path, not of the account.
* **Validation without hindsight:**
  1. Freeze features, bins and the decision threshold *before* opening outcome data; write them down.
  2. Expanding walk-forward by date; never fit and score the same day; cluster everything by day (block bootstrap).
  3. Report reliability (predicted vs realised by decile), Brier skill against the per-book base rate, and a decision
     table: per 100 triggers at each threshold, non-movers removed, runners removed, rupees of each.
  4. Pass mark stated in advance (for example: removes non-movers at ≥ 2× their base rate while removing runners at
     ≤ ½ of theirs, on dates not used for fitting).
  5. Then log-only on live sessions for a pre-stated number of sessions before any authority.
* **Prior expectation, stated honestly.** Earlier independent studies in this repository (docs 120, 129, 130, 138)
  repeatedly found that entry-time readings do not separate winners from losers. The most likely outcome of
  Formulation B is a null result. That is still worth having, because it would settle whether an entry veto
  deserves any further effort.

I assign no profit figure to either formulation.

---

### 8. Claim ledger

#### Doc 162 §07 "Advanced Entry, step by step"

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 7.1 | 43 losing trades with peak < 3 %; 32 closing ≥ 20 %; 25 losses held ≥ 15 min; labels retrospective | VERIFIED | `doc150/outcomes.py:80-88`, `trades.csv`, `outcomes.csv` (recomputed 43 / 32 / 25, −7,91,474.43) |
| 7.2 | "The decision code never observes the future maximum" | VERIFIED | `summit_entry.py` reads no files or outcomes; latest path ends ≥ 59 s before now (lines 132-140) |
| 7.3 | Step 1: all-in lots at the ask, five-level sweep both sides, fresh and aligned, fees, fallback on incomplete depth, quantity never trimmed | VERIFIED | lines 45-81 |
| 7.4 | Step 2: C = F + 0.03B − 3θ; move = 2C/(d + √(d² + 2gC)); break-even drops 0.03B; IV scenario subtracts vega × change | VERIFIED (algebra); VERIFIED WITH LIMITATIONS (inputs) | lines 37-42, 221-222, 252-253. θ is per *trading* minute, inconsistent with "unchanged IV" and wrong by 3.84× on expiry day (1.4) |
| 7.5 | Step 3: 90 min, non-overlapping 3-min intervals sampled each 15 s, latest minute excluded, ≥ 6 direction-matched else both, < 6 fallback | VERIFIED | lines 130-149, 248-249 |
| 7.6 | "Earliest theoretical warm-up is about 19 minutes" | VERIFIED | 6×180 + 60 s; 09:34:00 from a 09:15:00 start. Not stated: a restart resets it; 15 % of archived trades and 9 of 32 runners fall inside it |
| 7.7 | Step 4: current sensitivities on signed historical futures and same-contract IV moves, decay, friction; delta bounded 0–1; stop at first ±3 %; cost recovery recorded separately | VERIFIED | lines 152-184 |
| 7.8 | Worked example 1.79 / ₹3.90 / 7.68 / "+₹2" | VERIFIED | recomputed 1.794, 7.682; with IV 11.53 points |
| 7.9 | "Limit … No conversion of these counts into calibrated win odds is justified" | VERIFIED, and understated | Section 4: the counts match a driftless null; `weak` false-alarms 6–32 % |
| 7.10 | Implicit: the model is suited to the 43 / 32 objective | **INSUFFICIENT EVIDENCE / IMPLEMENTED BUT UNVALIDATED** | No historical evaluation exists (section 6) |

#### Doc 162 §08 "The full entry decision log"

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 8.1 | Protections: two peers; own bid clears old ask over 15 or 60 s; opposite ask below its old bid with favourable futures | VERIFIED | lines 243-244 |
| 8.2 | Three conditions must all hold (paths; ≥ 2 of 3 peers opposed with 70 % basket coverage; 15-s reversal or absorbed push) | VERIFIED | lines 224-227, 258-263; `summit_policy.py:112` |
| 8.3 | The seven-row table (times, books, upstream, action, counts, peers) | VERIFIED | every cell matches `conductor_2026-12-21.jsonl` and `triggers_21dec.csv` |
| 8.4 | "Only three candidates reached an actionable check … Both fully evaluated eligible trades were kept. The fallback trade won. The two explicitly kept trades lost." | VERIFIED | journal entries and exits |
| 8.5 | 24 of 43 stalled losses and 16 runners from Leader | VERIFIED | `trades.csv` by source |
| 8.6 | Plan + Pressure retained all 32 runners, added one, still 44 stalled losses | VERIFIED | `outcomes.csv` row `trial_plan_pressure` |
| 8.7 | "No result in that experiment demonstrates that the later Advanced Entry check removed those 43 trades" | VERIFIED — and stronger is true | the only completed historical date shows Advanced Entry identical to Summit |
| 8.8 | "This is the complete entry-model log for the lead account"; final event 15:49:01 | VERIFIED | 7 `entry_model` rows; last journal row 15:49:01 |
| 8.9 | "With enough evidence, it preserves a trade when …" (implies an evidential safeguard) | **MISLEADING by omission** | the safeguard fires on a one-spread uptick: ≈ 63 % under pure noise; 12 of 17 readings; 8 of 8 Leader readings |
| 8.10 | Peers presented as a separate test | **PARTIALLY VERIFIED** | no dead-band (a −0.0000245 return is a vote); peer majority equals the sign of the futures' own minute in 19 of 21 readings. Doc 151 does concede the three peers are correlated |

#### Doc 162 §10 and §12, Advanced Entry parts

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 10.1 | 09:58:59 put refused upstream at ₹98.95 despite three supportive peers | VERIFIED | reading: backing 3; upstream text in `triggers_21dec.csv` |
| 10.2 | 09:59:35: bid over 15-s ask +4.55; one minute −9.80; opposite put +7.35; futures −22.75; three peers against; the short push protected entry | VERIFIED | journal reading |
| 10.3 | "Removing that safeguard alone would still leave 9 of 13 paths clearing costs, above the veto threshold" | VERIFIED but **INCOMPLETE** | true; but `reversal` and `absorbed` were also false, so two conditions fail, and three changes are needed (5.4). Doc 155 has it right |
| 10.4 | "The sampled best bid of ₹102.20 stayed below the ₹102.50 ask" | NOT VERIFIED BY ME | depends on the quote reconstruction in `doc155/first_three/quotes.json` (outside my scope) |
| 10.5 | 10:31:47, 11:01:59, 11:11:39 refusals were upstream rules | VERIFIED | `triggers_21dec.csv` upstream column |
| 10.6 | "bounce protection … need[s] a separate falsification test" | VERIFIED as a statement of need | no such test has been run |
| 12.1 | Advanced Entry estimates "count of past three-minute paths clearing cost or reaching +3 % before a loss barrier"; "may veto an eligible trigger" | VERIFIED | code; `summit_policy.py:225-233` |
| 01 | "Zero declines among three eligible triggers" | VERIFIED | 0 `entry_declined` events in `conductor` and `trial_entry` |

---

### 9. Findings by severity

| # | Severity | Finding | Where | Minimal example |
|---|---|---|---|---|
| F1 | **HIGH** (validation gap, not a code bug) | A veto with unfitted, underived thresholds became part of the live `conductor` policy with no historical evaluation; the only completed replay date shows it changes nothing | `run_apex.py:95-96`, `summit_policy.py:225-233`, `data/replay/batch/doc151/` | 18 Dec interim CSV: identical rows for Summit and Advanced Entry |
| F2 | **HIGH** | The runner safeguard is satisfied by a one-spread uptick on either horizon; it protected the losing 09:59:35 call against a 22.75-point adverse minute and protected all 8 recorded Leader triggers | `summit_entry.py:243-244` | own₁₅ = 102.35 − 97.80 = +4.55 → protected; random-walk rate ≈ 0.63 |
| F3 | **HIGH** | Path fractions are consistent with a driftless null; `weak` false-alarms 30 % at n = 6; thresholds 1/3 and 1/2 are arbitrary; one path decided a ₹22,200 loser | `summit_entry.py:17, 261` | 18 Dec 12:25:05: cleared 9 of 17, threshold 8 |
| F4 | MEDIUM | 15-second sampling mislabels cost recovery on 15–26 % of paths (effective barrier shift ₹1.13 vs ₹0.57 distance) | `summit_entry.py:15, 138` | bridge crossing probability 0.59 with both samples ₹1 below |
| F5 | MEDIUM | Peer vote has no dead-band and largely duplicates the futures' own last minute; the "three conditions" are not independent | `summit_entry.py:224-227` | 11:11:39 Fin Nifty −0.0000245 = one vote against |
| F6 | MEDIUM | `reversal` looks only at 15 seconds; a 60-second reversal with a 15-second bounce is invisible | `summit_entry.py:258` | 09:59:35: push₆₀ −22.75 ignored because push₁₅ +1.6 |
| F7 | LOW–MEDIUM | theta_min is session-clock: double-counted with the IV history, and 3.84× too large on expiry day (82 of 237 archived trades, 20 of 32 runners), inflating displayed required moves by ~55 % at 12:30 and over 100 % by 14:30 | `greeks.py:158`, `summit_entry.py:170, 221-222`; acknowledged in `cmt_hold.py:20-22`, `reach.py:17-19` | T = 3 h: 3θ = 0.85 vs 3 % target 0.80 |
| F8 | LOW | Tape is memory-only: a restart gives 19+ minutes of fallback | `summit_entry.py:104-128` | — |
| F9 | LOW | Futures used where the Greeks refer to the weekly synthetic forward | `summit_entry.py:92-101` | forward 25,629.8 vs future 25,655.85 |
| F10 | RESEARCH | Formulations A and B (section 7) | — | — |

Not a defect: delta-gamma truncation, the delta clamp, vanna/volga/charm omission (section 3).

Observation outside my scope, not acted on: `data/replay/batch/doc151/pause` and `history_health.json` (stamped
23:16 on 21 Dec) describe a replay worker, PID 16932, left **suspended in memory** for the 3 Nov date.

### 10. Attempts to disprove my three strongest findings

* **F2/F1 "the veto almost never fires".** Counter-evidence sought: any `entry_declined` event anywhere. None in
  `data/paper/*2026-12-21*`, none in either replay folder. Counter-argument: 11 eligible triggers bound the rate
  only below 24 %; 3 Nov is incomplete. **Survives as "no evidence it declines; strong structural reasons it rarely
  will"; does not survive as "it can never decline".** It did issue two diagnostic declines on 18 Dec.
* **F3 "path counts equal the null".** My null assumes σ = 5–9 points/√minute and Gaussian moves; I did not measure
  21 Dec realised volatility from the tape. If true volatility were far lower, the null reach would be lower and
  the logged values would look *better* than random. The clear-rate agreement holds across the whole σ range tested.
  **Survives as "no detectable information", not as "proven uninformative".**
* **F7 theta.** I expected the expiry-day overstatement to drive many false `weak` flags. My own simulation showed
  only 0.18 → 0.23. **Downgraded from a suspected HIGH to LOW–MEDIUM**; what remains is the inflated display and the
  inconsistency.

### 11. What ChatGPT did well here

* The option mathematics is correct, stable, and matches the document to the digit.
* No look-ahead, no outcome labels, no file reads at decision time; every missing input fails safe to "keep".
* Friction is priced for the **whole all-in order through visible depth on both sides** — the right cost basis for
  this owner, and better than the paper engine's own.
* Every trigger gets an immutable, fully itemised reading plus 60- and 180-second markouts; that logging is what
  made this audit possible.
* Docs 151, 155 and 162 state the limits candidly: scenario frequencies are not probabilities, thresholds are
  hypotheses, zero declines, nothing shows the 43 were removed.

### 12. What I could not verify

* Any effect of Advanced Entry on the 43 non-movers or 32 runners (data does not exist; replay prohibited).
* Realised volatility and IV-noise levels on the tapes (I used the logged quartiles and a σ range instead).
* The post-entry bid path of the 09:59:36 call (₹102.20 best bid).
* That the 21 Dec tape started exactly at 09:15:00 with a usable quote for each contract.
* Behaviour of the synthetic tests in `tests/test_summit_entry_21dec.py` (not run, by instruction).

### References (from memory; not fetched)

* F. Black, "The pricing of commodity contracts", J. Financial Economics 3 (1976).
* M. Broadie, P. Glasserman, S. Kou, "A continuity correction for discrete barrier options", Mathematical Finance 7
  (1997) — the 0.5826·σ√Δt shift.
* C. Clopper, E. Pearson, "The use of confidence or fiducial limits illustrated in the case of the binomial",
  Biometrika 26 (1934).
* A. Borodin, P. Salminen, *Handbook of Brownian Motion* — two-barrier first-passage formulas.
* L. Zhang, P. Mykland, Y. Aït-Sahalia, "A tale of two time scales", JASA 100 (2005) — realised variance under
  microstructure noise.


---

# Appendix A05: Exits, the 21 December session and Document 156

## A05 — Exit logic, profit preservation, the 21 December session, and the Doc 156 experiment

Auditor: Agent 5 of 10. Read-only. Nothing under `D:\ApexOptions` was changed, no project module was imported or run, no replay was started or resumed. All figures below were recomputed in memory from saved JSON/CSV with scratch scripts kept in `...\scratchpad\audit162\a05\` (t1–t5.py, b1–b3.py).

Evidence base used
- Live journal: `data/paper/2026-12-21.json` (166 books, 1,004 trades), `data/paper/conductor_2026-12-21.jsonl` (445 rows), `data/logs/engine.log`.
- Doc 150 archive: `research/audits/doc150/results/trades.csv` (8 accounts; 237 scored Summit trades on 41 days), `management.csv`, `outcomes.csv`.
- Doc 155: `research/audits/doc155/first_three/quotes.json`, `alternative.json`, `screen/cheaper.csv`.
- Doc 156: `research/audits/doc156/*.py`, `control_check.json`, `results/*`, `data/replay/batch/doc156/study.json`, `data/replay/batch/doc151/{events.txt,pause,history_health.json,2026-11-03_*/}`.
- Rule provenance: `research/best15dec/b02_sequence/rules.py`, `summary.json`.
- Code: `apex/engine/paper.py`, `conductor.py`, `summit.py`, `summit_policy.py`, `council/*.py`, `apex/config.py`.

Limits: I did not reopen any tick tape, so second-by-second paths are limited to what the journal, the 60/300/900 s marks and Doc 155's saved quote extracts contain. Line numbers are from the working tree as of 21 Dec 2026 (uncommitted).

---

### 0. Headline findings

| # | Severity | Finding | Where |
|---|---|---|---|
| 1 | HIGH | The Summit "cheaper" refusal that blocked the two later Breakout puts on 21 Dec rests on 6 hindsight trades, cannot be told apart from random removal by its own placebo (16 of 40 random draws "pass"), compares against *any* book's last sale with no time limit, and is confounded by time decay. In the Doc 150 full-engine archive its five refusals were 3 winners and 2 losers, net ₹1,372 saved in 41 days; on 21 Dec it turned away +₹35,370 (Doc 155 figure, arithmetic verified). | `apex/engine/summit.py` L509-519; `research/best15dec/b02_sequence/rules.py` L4, `summary.json`; `research/audits/doc155/screen/cheaper.csv` |
| 2 | HIGH (design, not defect) | Losses are dominated by trades that never work, not by winners given back. Of 85 losing Summit trades in the archive, 43 never reached +3 % (−₹7.91 lakh, 59 % of all loss rupees) and 52 closed at −10 % or worse (−₹11.50 lakh, 86 %). Only 8 trades that had been +10 % closed negative (−₹1.45 lakh, 11 %), and none of 84 that reached +18 %. The 21 Dec Opening Range put is therefore an *atypical* loss. Exit work aimed at "protecting winners" addresses the small bucket. | `research/audits/doc150/results/trades.csv`, account `conductor`, status `scored` |
| 3 | MEDIUM | Exit ownership gap. All three live trades carried `exit_plan = source`. Plan re-manages only Apex Edge / Filler pullbacks (46 of 237 archive trades; it actually changed 10). Pressure needs a same-step `summit_turn` fill, a bid below the ask paid, and two peers; it fired 3 times in 41 days and is blind for up to 30 minutes while `summit_turn` holds its own position. Nothing account-owned acts on an Opening Range or Leader position between −10/−15 % and the arming levels. | `apex/engine/summit_policy.py` L122-128, L273-308; `council/summit_turn.py` |
| 4 | MEDIUM | Thresholds are measured from the paper *print*, which sat +1.25 above the ask on the 21 Dec put (123.40 vs 122.15). The lock missed by ₹0.31. But the print-versus-ask offset is symmetric noise (Opening Range median −0.03 %, mean absolute 0.64 %, n = 33); moving the basis to the ask flips arming in 2 of 33 archive trades, one each way. Doc 162 presents only the favourable direction. | `apex/engine/paper.py` L979-1004; trades.csv columns `entry`, `ask` |
| 5 | MEDIUM | Doc 156 status is understated. A Doc 156 replay of 3 Nov *was* launched at 14:47:13 on 21 Dec, during the live session, reached replay-market 10:16, and was suspended in memory at 15:49. At audit time both the worker (PID 16932, ~160 MB) and its controller (PID 18388) still exist as Windows processes and `history_health.json` is still being rewritten (23:22). Doc 162 says "No historical run was started for this handoff" and that the marker "cannot establish a live process". | `data/replay/batch/doc151/events.txt`, `pause`, `history_health.json` |
| 6 | MEDIUM | Doc 156 "Bounce" is an entry veto in disguise. Its only real discriminator (`vulnerable`) is known before entry; the 15 s / 30 s checks require the full-size bid to be at or above the ask paid, which the spread alone normally prevents. It therefore pays a round trip to act on facts available at the trigger. 15 s / 30 s were read off one trade's path. | `research/audits/doc156/policy.py` L100-103, L228-260 |
| 7 | LOW | Pressure closes the whole quantity at the top bid after `liquid()` approved it from deeper levels. Doc 162 discloses this. Rupee effect on the three cases is tiny (30 Oct: 585 × (159.30 − 159.2833) ≈ ₹10). | `apex/engine/summit_policy.py` L131-150, L291-295 |
| 8 | LOW | The three trial accounts never update `best_prem` (they show the entry price; `conductor` shows 129.5 / 102.2 / 145.3). `_follow` does not copy that key. Cosmetic while exits are source-owned; it would matter if an account-owned premium lock were ever added. | `apex/engine/conductor.py` L836-882; `data/paper/2026-12-21.json` |

Self-disproof of the three strongest findings is in section 7. Finding 2 began as "nothing protects an unrealised winner, and that is the main leak"; the archive counts refuted the second half, so it was rewritten.

---

### PART A — 21 December 2026, reconstructed from saved records

#### A.1 Did all four accounts take identical trades?

**VERIFIED.** `conductor`, `trial_summit`, `trial_entry`, `trial_plan_pressure` match on `src`, `key`, `qty`, `entry`, `entry_bid`, `entry_ask`, `time_in`, `t_in`, `trigger_time`, `fill_delay`, `exit`, `exit_bid`, `exit_ask`, `time_out`, `hold_s`, `reason`, `pnl_rs`, `ret_pct`, `capital_after`. All end at ₹85,553.75. `conductor_s17` is identical too. Differences: `best_prem` (finding 8) and `plan_day` / `exit_plan` / `source_instance` absent on `trial_summit`.

Four copies are one market outcome; Doc 162 says this correctly.

| # | Source | Contract | Units | In (print; bid/ask) | Out (print; bid/ask) | Reason | Gross ₹ | % |
|---|---|---|---:|---|---|---|---:|---:|
| 1 | noise_brk | 25650 PE | 975 | 09:21:00 @102.20; 101.85/102.10 | 09:29:20 @113.95; 113.95/— | COUNCIL RAMP_LOCK | +11,456.25 | +11.5 |
| 2 | ts_c20_9y | 25600 CE | 1,040 | 09:59:36 @102.00; 102.20/102.50 | 10:03:03 @86.10; 86.70/86.95 | COUNCIL SL | −16,536.00 | −15.6 |
| 3 | spot_orb45 | 25650 PE | 715 | 10:09:48 @123.40; 121.90/122.15 | 10:31:46 @110.30; 110.30/110.60 | STOP (premium −10.6 %, hard stop −10 %) | −9,366.50 | −10.6 |

Net-at-quotes check (Doc 162 §09): (113.95−102.10)×975 = 11,553.75 − 305.40 = 11,248.35; (86.70−102.50)×1,040 = −16,432 − 268.38 = −16,700.38; (110.30−122.15)×715 = −8,472.75 − 237.99 = −8,710.74; total −14,162.77, charges 811.77. **VERIFIED** as arithmetic (the fee model itself was not re-derived). Peak 111,248.35 → 85,837.23 = 25,411.12 giveback: VERIFIED.

#### A.2 Event A — 09:21 Noise Breakout put (won)

- Entry model row: action `fallback`, `paths = 1`, reason "insufficient completed three-minute paths". The model needs at least six completed three-minute paths; six minutes into the session there was one. **Yes: limited history meant Advanced Entry contributed nothing to this trade.** That will be true of every signal in roughly the first 20 minutes of every session, which is when the Breakout book most often fires.
- Path: worst −13.55 points (−13.3 %) before it worked; peak bid 129.45 (+26.7 %) at 09:27:21.8; exit at 113.95 on the RAMP_LOCK floor. I reproduced the floor: u = (0.2666 − 0.25)/0.25, keep ≈ 0.467, floor = 102.20 × (1 + 0.467 × 0.2666) = 114.92; first print under it filled at 113.95.
- It gave back about 57 % of its peak gain in two minutes. That is the ladder working as written (keep 45 % at +25 %, rising to 70 % at +50 %).
- Note it survived a −13.3 % drawdown only because the Breakout's stop is −15 % on the bid. With the Opening Range book's −10 % stop it would have been a loss. This single trade illustrates both sides of the stop-width trade-off.

#### A.3 Event B — 09:58:59 put refused as "cheaper" (98.95 vs 113.95)

**The rule** (`apex/engine/summit.py` L509-519): for the Breakout book only, if the account has previously sold the same strike and side today and the current price is below that sale price, refuse.

**Stated purpose**: stop the account buying back into a Breakout contract that has lost value since it was sold, on the theory that a cheaper premium signals a failed move.

**Derivation**: `research/best15dec/b02_sequence/rules.py` L4, `B_breakout_no_cheaper_reentry: book == "B" and s_vs_exit < 0`. `summary.json` shows the rule touched **6 trades in 36 days** (26 Oct −13.6 %, 28 Oct −8.9 %, 12 Nov −9.1 %, 30 Nov −16.6 %, 30 Nov +4.6 %, 9 Dec −9.9 %). Its own placebo: of 40 random removals of the same number of Breakout trades, 16 pass the loose test and 6 the strict one. `summit.py`'s module docstring states that every rule was chosen in hindsight on those 36 days. A sibling rule in the same file applies the *opposite* sign to the Leader, which is a specification search, not a mechanism.

**Does it confuse a deteriorating setup with a fresh opportunity? Yes, for four independent reasons.**
1. *Reference is any source's sale.* `same` is every closed account trade on that strike and side. At 11:01:59 the reference (110.30) was the Opening Range stop-out, not a Breakout sale.
2. *No time limit.* A sale at 09:29 governs a signal at 11:02.
3. *Theta and level confound.* One day before expiry, an at-the-money put at the same index level is mechanically cheaper 30–90 minutes later. "Cheaper" therefore fires on time passing as well as on the move failing.
4. *It contradicts the owner's own 27 Oct rule.* `paper.reentry_check` (L686-721) permits a same-direction re-entry after a TRAIL/LOCK exit only if it is *cheaper* than the exit. The two rules encode opposite beliefs about the same fact.

In this case the index had retraced after the 09:29 sale and then broke the noise band afresh at 09:58:59 with all three peers in support. That is a new signal at a better price, not a continuation of a failed one.

**What happened to that put**: `noise_brk` bought it at 09:59:00 @99.50 and sold at 10:28:25 @132.10 (RAMP_LOCK, +32.8 %, +₹36,023 on its own capital). Doc 155's account-level estimate, 1,105 units, buy 99.75, sell 132.10, charges 377.18, gives **+₹35,369.57**; arithmetic VERIFIED. As Doc 162 says, it cannot simply be added to the ledger: taking it would have displaced both losing trades (it was open 09:59:00–10:28:25, covering the Leader call at 09:59:36 and the Opening Range put at 10:09:48). The shadow accounts that do not carry this rule show the whole-day counterfactual directly: `conductor_alpha`, `conductor_four`, `conductor_m` each took the three Breakout trades and ended at **₹1,49,796.50 (+49.8 %)** against the live account's ₹85,553.75 (−14.4 %).

**"Five earlier matching cases lost about ₹1,372"**: VERIFIED from `screen/cheaper.csv` (26 Oct −10,929.16; 28 Oct −11,235.44; 19 Nov +5,588.70; 2 Dec +9,734.73; 11 Dec +5,469.39; sum −1,371.78). The sentence is accurate but understates the point: the rule had saved ₹1,372 in 41 days while refusing three winners out of five, and then cost about 26 times that in one morning.

Fair caveat: one day is not proof that removing the rule is profitable. The correct statement is that the rule has no statistical support in either direction and a clear mechanism problem.

#### A.4 Event C — 09:59:36 Leader call (−₹16,536)

Entry facts
- Print 102.00 with bid 102.20 / ask 102.50: the fill print was *below the bid*, i.e. stale by the time it was used. A real buyer pays 102.50.
- Advisors at entry: regime RANGE (veto), room veto (wall 17 points away), coherence 0 %, gamma "dampens". Entry model: action `keep`, class `protected`. Own bid +4.55 over 15 s; over 60 s own −9.80, opposite put +7.35, futures 22.75 points against, all three peers against. 3 of 13 comparable paths reached the target, 9 of 13 cleared costs.
- So the one fact in favour was a 15-second bounce; every slower reading opposed it. The "protect on a short push" branch is what let it through.

Exit path (what is saved)
- Peak bid 102.20 at the entry second; it never traded above the ask paid.
- Doc 155 marks: 100.65 at 15 s, 98.35 at 30 s, 99.00 at 60 s, 98.00 at 90 s, 94.60 at 120 s, 92.55 at 180 s; swing-low break logged 10:02:58 at 89.75; stop price 86.70 (= 102.00 × 0.85) touched, filled on the next print 86.10 at 10:03:03, 207 s after entry.
- Attribution at exit: delta −10.0, theta −0.3, residual −4.7 points; futures −20.85.

Why the source exit allowed about 15 % in 3.5 minutes. On a normal (non-expiry) day the Leader's exits are:
- forward trail 40 futures points (≈ 22 premium points at delta 0.55, i.e. wider than the stop);
- premium stop −15 % on the bid;
- time stop 90 minutes; stall exit only after 15 minutes with peak under +8 %;
- profit floors (BE_LOCK, STALL_LOCK, RAMP_LOCK, GIVEBACK) only after the peak has reached +8 %.

There is nothing between the entry and −15 %. With all-in sizing, −15 % on premium is −15 % of the day's capital. This is the design, not a malfunction. It is also the design that produces the big winners: see B.3.

#### A.5 Event D — 10:09:48 Opening Range put (−₹9,366.50)

Verified numbers
- 123.40 × 1.18 = 145.612. Highest print 145.30 (+17.75 % on the print). Short by 0.312. ✔
- Highest bid 144.85 at 10:23:46.8. On the ask paid, 122.15 × 1.18 = 144.137, which 144.85 exceeds. ✔
- Marks: +2.8 % at 5 min, +14.1 % at 15 min (peak +17.75 % a minute earlier), stop requested 10:31:45.
- Futures: best favourable 37.9 points, then gave back 47.65.
- Spot target for the BOOK exit was the previous day's low, 25,543.6; best spot was 25,551.3. **The level target was missed by 7.7 points and the premium lock by ₹0.31, at the same moment.**
- Opposing turn logged 10:12:41 (25550 CE signal): held bid 123.10 vs 122.15 paid, so not losing; peers did not agree. Correctly ignored.
- From 10:12:41 `summit_turn` was holding its own trade, so no further opposing-turn event could be generated while the put fell from 144.85 to 110.30.
- Hard stop is also print-based: 123.40 × 0.90 = 111.06.

Cause classification (each graded)

| Candidate cause | Verdict |
|---|---|
| Entry timing | Not supported. The trade went +17.75 % in 14 minutes. |
| Wrong profit reference (print vs ask) | Contributed on this trade (+1.0 % handicap). Not a systematic bias (finding 4). |
| Trailing design | **Primary.** The lock is binary: nothing at +17.7 %, a floor at +6.2 % (1.18 × 0.90) the instant +18 % prints. Between −10 % and +18 % the book has no premium-based protection at all. |
| Liquidity | Not a cause. Best bid showed 585 of 715 at the exit; the sweep cost is small. |
| No response to fading momentum | Contributed. Futures gave back all 37.9 points over eight minutes; premium attribution turned negative; nothing reads that. |
| Exit ownership | Contributed. `exit_plan = source`; Plan does not cover Opening Range; Pressure cannot act on a position whose bid is above the ask paid, and was blind after 10:12:41. |
| Rational loss | Partly. In the archive, Opening Range trades that peaked between +10 % and +18 % number 9, of which 7 ended as winners (BOOK at a level). Holding at +17 % for the level 8 points away was the historically right play. |

Conclusion: a cliff-edge exit design met a coin-flip at the threshold. It is not a coding defect.

Doc 155's quote-based lock example (+₹6,836.59; ten clock offsets give +4,763.83 to +6,836.59) is one path chosen after the fact. Doc 162 labels it a development example, which is the right label.

#### A.6 Event E — the rest of the session

Every pool-book trigger in `conductor_2026-12-21.jsonl` (there are exactly seven all day):

| Time | Book | Contract | Outcome | Reason logged |
|---|---|---|---|---|
| 09:20:59 | noise_brk | 25650 PE | taken | — |
| 09:58:59 | noise_brk | 25650 PE | refused | Summit `cheaper` (98.95 < 113.95) |
| 09:59:35 | ts_c20_9y | 25600 CE | taken | — |
| 10:09:47 | spot_orb45 | 25650 PE | taken | — |
| 10:31:47 | spot_pb45 | 25700 PE | refused | Summit `filler` (only within 60 min after a losing Leader trade on that side) |
| 11:01:59 | noise_brk | 25650 PE | refused | Summit `cheaper` (95.05 < 110.30; reference was the Opening Range stop-out) |
| 11:11:39 | ts_c20_9y | 25600 CE | refused | regime: same side after the Leader's losing trade |

Classification of flat time
- 09:29:20–09:58:59, 10:03:03–10:09:47: no source signal.
- 10:31:46–11:11:39: three source signals, all refused (two Summit rules, one upstream regime rule).
- **11:11:40–15:30: no pool-book signal at all.** The Leader was in its own losing trade to 11:28:44, the Filler was holding to 12:28:55, Apex Edge never traded, and nothing fired afterwards. This is "no source proposal", not veto, occupancy or stale input. The log has zero `occupied` rows all day.
- Engine health: live from 08:47:53; no tick over one second until after the close; three short GAP notes. I found no evidence of a defect behind the quiet. I did not establish why Apex Edge produced no trade.

What the refused signals did
- 09:59:00 Breakout put: +32.8 % (above).
- 10:31:47 Filler put: +11.1 % (+₹10,270 on its own book) after sitting at −19.8 % and holding 117 minutes. Refusing it cost money on the day; note that Plan's −10 % bracket would have stopped it at a loss had it been admitted.
- 11:02:00 Breakout put: +1.6 % (BE_LOCK).
- 11:11:40 Leader call: −14.9 % (stop). Correctly refused.

So of four refusals, three turned away winners and one avoided a loser.

Source books and shadows on the day (each from ₹1,00,000)

| Book | Trades | Result |
|---|---:|---|
| noise_brk | 3 wins | ₹1,49,796.50 |
| spot_pb45 | 1 win | ₹1,10,270 |
| apex_edge | 0 | ₹1,00,000 |
| spot_orb45 | 1 loss | ₹89,782 |
| ts_c20_9y | 2 losses | ₹72,076 |
| summit_turn (signal book) | 5 | ₹1,32,012.50 |
| conductor_alpha / conductor_four / conductor_m | 3 | ₹1,49,796.50 |
| **conductor (live) and the three trials, conductor_s17** | 3 | **₹85,553.75** |

Was the afternoon an opportunity the system wasted? The 40 shadow books that traded after 11:30 took 433 trades, 194 winners (45 %); the median book with trades ended at ₹1,00,130. It was a choppy afternoon. Silence cost nothing obvious.

Doc 162's "test the missing denominator" recommendation is correct and I have done it for this day: 7 proposals → 3 accepted → 3 filled; 4 hours 18 minutes with no proposal.

---

### PART B — the exit system as a whole

#### B.1 Every exit mechanism, by book, with owner

| Book | Mechanism | Parameter | Reference price | Owner |
|---|---|---|---|---|
| ts_c20_9y (Leader), normal day | Forward trail | 40 futures points | futures | source |
| | Premium stop | −15 % | bid vs entry print | source |
| | BE_LOCK | peak ≥ +8 % → floor +2 % | bid | source |
| | STALL_LOCK | 120 s without a new peak → keep max(+2 %, 55 % of gain) | bid | source |
| | RAMP_LOCK | peak +25 % to +50 % → keep 45 %→70 % | bid | source |
| | GIVEBACK | peak ≥ +50 % → keep 70 % | bid | source |
| | STALL | held ≥ 900 s, peak < +8 %, |return| < 4 % | bid | source |
| | TIME | 5,400 s | — | source |
| ts_c20_9y, expiry day | trail 25 points, hold 900 s, TP +60 % | | | source |
| noise_brk (Breakout) | same ladder as the Leader; normal days only | | | source |
| spot_orb45 (Opening Range) | STOP: spot back through the opposite range edge | on 21 Dec that was 175 points away | spot | source |
| | BOOK: first level ≥ 15 points beyond entry | | spot | source |
| | LOCK: arm +18 %, trail 10 % from best | | print vs entry print | source |
| | Hard stop −10 % (owner changed from −20 % on 1 Dec) | | print vs entry print | source |
| | Flatten 15:00 | | | source |
| spot_pb45 (Filler) | STOP impulse origin; TARGET extension + 1 × range; LOCK 18/10; **no premium hard stop** | | spot / print | source |
| apex_edge | STOP −10 %, TARGET +20 %, TIME 30 min; lock and level booking off | | print | source |
| All council books | forced flat 15:20 (15:00 expiry) | | | source |
| Account: `late_take` | entered from 14:00, from minute 5, first bid ≥ entry × 1.03 | | bid | account (`conductor.py` L1605-1631) |
| Account: Plan | Apex Edge / Filler `SPOT-PULLBACK` only: "structure" on expiry day, else "premium" (−10 / +20 / 30 min) | | print | account (`summit_policy.py` L122-128, L248-264) |
| Account: Pressure | same-step `summit_turn` fill on the opposite side AND held bid < ask paid AND ≥ 2 of bank/financials/basket agree → sell on a quote 1–5 s later if `liquid` | | bid | account (L273-308) |
| Account: `_risk_exit` | data/risk conditions | | | account |

Everything else is `Conductor._follow`: the account copies the source's exit price and reason.

#### B.2 What the archive says (Summit control, 237 scored trades, 41 days, ask/bid with fees)

Net ₹17,13,839; winners 152 (+₹30.48 lakh), losers 85 (−₹13.34 lakh). All figures reproduce `outcomes.csv` and `control_check.json`.

**Trades that were up and closed negative**

| Peak reached (on print) | Trades | Closed negative | Loss on those ₹ |
|---|---:|---:|---:|
| ≥ +3 % | 192 | 42 (22 %) | −5,42,385 |
| ≥ +5 % | 172 | 26 (15 %) | −3,57,031 |
| ≥ +8 % | 147 | 11 (7 %) | −1,59,284 |
| ≥ +10 % | 136 | 8 (6 %) | −1,44,971 |
| ≥ +15 % | 98 | 3 (3 %) | −55,294 |
| ≥ +18 % | 84 | 0 | 0 |

The eight at ≥ +10 %: five Leader trades (two stops on expiry days, three forward-trail exits; −₹96,674), two Opening Range hard stops (20 Nov peak +16.8 %, 27 minutes; 23 Nov peak +11.3 %), one Filler structural stop (18 Dec, peak +17.2 %, −21.7 % after 123 minutes). I did not trace why the Leader's +8 % break-even floor did not hold on those five; that needs the per-second path.

**Where the loss rupees are**

| Losers by peak ever reached | Trades | Loss ₹ | Share |
|---|---:|---:|---:|
| under +3 % | 43 | −7,91,474 | 59 % |
| +3 % to +10 % | 34 | −3,97,414 | 30 % |
| +10 % to +18 % | 8 | −1,44,971 | 11 % |
| ≥ +18 % | 0 | 0 | 0 % |

| Losers by closing return | Trades | Loss ₹ |
|---|---:|---:|
| ≤ −15 % | 15 | −5,30,842 |
| −15 % to −10 % | 37 | −6,19,490 |
| −10 % to −5 % | 17 | −1,40,542 |
| above −5 % | 16 | −42,986 |

**Time in trade of losers**: 10th percentile 1.2 min, quartile 2.9, median 5.7, third quartile 15.0, 90th percentile 24.3, maximum 123.2. Thirty-four of 85 lasted 10 minutes or more, 25 lasted 15 or more, 7 lasted 30 or more.

**Giveback** (peak % minus closing %, all trades): median 10.1 percentage points, third quartile 14.3, 90th percentile 18.5. Winners: median peak +18.9 %, median close +8.6 %, median capture 0.54. `outcomes.csv` puts winner giveback at ₹7.27 lakh.

**Winners that were underwater first**: 65 of 152 winners had been −5 % or worse; 32 had been −8 % or worse. Those 65 carry ₹14.23 lakh of the ₹30.48 lakh won.

By source

| Source | Trades | Losers | Net ₹ | Loser exits |
|---|---:|---:|---:|---|
| ts_c20_9y | 128 | 51 | +8,63,617 | forward trail 22, stop 17, stall 12 |
| apex_edge | 42 | 14 | +2,22,376 | stop 9, time 5 |
| spot_orb45 | 33 | 10 | +2,89,274 | hard stop 10 |
| noise_brk | 24 | 9 | −2,221 | forward trail 7, stop 2 |
| spot_pb45 | 10 | 1 | +3,40,793 | structural stop 1 |

#### B.3 Structural answers

**Why can a position sit 10–15+ minutes without appreciating?** No book has a no-progress exit earlier than 15 minutes (Leader STALL at 900 s; Apex Edge at 30 minutes; Opening Range and Filler have none). This is deliberate after the owner's Doc 143 test, where selling flat trades at minute 10 removed six large winners. The archive agrees: time alone does not separate losers from eventual winners.

**Why is −10 % to −15 % tolerated?** Because 43 % of winners (65 of 152), carrying 47 % of the money won, were at −5 % or worse before winning. A tighter stop converts those into losses. The owner's 1 Dec comment on the Opening Range stop records the same trade-off ("7 trades that dipped past −10 % and then won become stops"). The cost is that 52 losers at −10 % or worse account for 86 % of loss rupees. Under all-in sizing this is a property of the strategy, not a bug in the exits.

**+18 % arming.** A cliff: no protection at +17.7 %, a +6.2 % floor at +18.0 %. In the archive, Opening Range trades peaking between +10 % and +18 % (9) mostly won anyway through level booking (7), so the cliff rarely costs. Two cases in 42 days (20 Nov and 21 Dec) peaked at +16.8 % / +17.75 % and ended at the −10 % stop. Too few to tune on.

**10 % trail after arming.** Locks very little: Opening Range LOCK exits in the archive closed at +9.6, +5.8, +8.4, +4.6, +7.4, +8.3 % from peaks of +18 to +23 %. It gives back more than half. But the same archive shows the trades that ran (BOOK exits at +20 to +93 %) needed that room.

**30-minute allowance (Plan "premium", Apex Edge).** Five Apex Edge losers and 14 Apex Edge trades in all ended on TIME. I have no evidence that 30 is better than 20 or 45; it is inherited from the source book.

**Separate opposing-turn event.** Pressure can only be evaluated on the exact step `summit_turn` fills (`turn["t_in"] == now`). `summit_turn` holds up to 1,800 s, during which it cannot fire again. On 21 Dec it filled at 10:12:41, so from then until about 10:42 Pressure had no possible trigger, which spans the entire decline of the Opening Range put. Coupling an account exit to another book's entry cadence is a design weakness.

**Pressure requires the option to be losing.** The archive *supports* this condition. Of 22 opposing turns logged in 41 days, 18 arrived while the held bid was above the ask paid. In the 11 of those where peers also agreed, selling at the signal bid would have realised about ₹99,000 on the original quantities; holding realised about ₹3,12,000. Extending Pressure to winning positions would have cut, among others, three trades that went on to +61 %, +46 % and +33 %. Keep the condition.

**Pressure's actual record**: 4 losing turns, 3 with peer agreement, 3 exits (−3.0 %, −3.9 %, −3.8 %) against source outcomes of −10.5 %, **+3.1 %** and −11.0 %. Two saves and one cut of a trade that finished positive. n = 3.

**Plan's actual record**: plans assigned were source 191, premium 39, structure 7. Apex Edge results are identical with and without Plan (₹2,22,376), because Plan "premium" is Apex Edge's own bracket. Plan changed only Filler trades (10 in 41 days; +₹26,341 in total, of which +₹24,040 is the single 18 Dec trade). Doc 162 states the 18 Dec dependence honestly.

**Does anything protect an unrealised winner?** For Leader and Breakout: yes, from +8 % (floors). For Opening Range: only the level target and the +18 % lock. For Filler: only the structural target and +18 % lock. For Apex Edge: only the +20 % target. Account level: only `late_take` after 14:00. So between +0 % and the arming level, nothing. The counts above say this gap costs about 11 % of loss rupees.

---

### PART C — alternatives

None of these is validated. Each is a research proposal with the test that would reject it. None uses a universal timeout or a blanket tighter stop. All inputs named are already recorded per second by the engine (own bid/ask and five depth levels, opposite option, futures, delta, IV, theta, peers, levels).

Notation: `B_t` full-quantity sellable value per unit (top bid if size ≥ quantity, else the five-level sweep, as Doc 156's `quote()` computes); `A_0` full-quantity ask paid; `g_t = B_t / A_0 − 1`; `m_t = max g_s`; `F_t` futures move in the trade's direction since entry; `Δ_0` entry delta.

#### C.1 Executable liquidation value as the single reference (plumbing, not a rule)

`g_t = B_t / A_0 − 1` replaces `print_t / print_0 − 1` everywhere a threshold is tested or a result is shown.

Why: print-versus-ask noise is ±0.6 % on average and up to +5.3 % (archive, all sources); prints can be stale (the Leader fill on 21 Dec printed below the bid). A threshold tested on a number nobody can trade at is noise.

Runner safety: it changes no threshold. It moves each threshold by the entry offset and the half-spread, in both directions.

Validation: recompute every archive exit on `g_t`; report how many exits move and the net. Reject if the count of changed trades is under about 10 or the sign of the effect flips when one day is removed. Expected to be roughly neutral in money and to remove one source of arbitrary outcomes.

#### C.2 Conditional expected continuation value

Hold while `E[g_exit | state_t] − g_t > c`, where `c` is the round-trip cost of re-entering.

State (coarse, to keep cells populated): source book; `g_t` bucket; `m_t` bucket; seconds since peak; distance to the next level in points; day type (expiry or not).

Estimator: for each state cell, the mean final return of archive trades of that book that passed through the cell (first passage only, one observation per trade per cell), with shrinkage toward the book mean: `Ê = (n·x̄ + k·μ_book)/(n + k)`.

```
cell = (src, bucket(g), bucket(m), bucket(t - t_peak), bucket(level_dist))
n, xbar = table[cell]
E = (n*xbar + K*mu[src]) / (n + K)
if n >= N_MIN and E - g < -c: signal_exit()
```

Runner safety: a runner's states (new highs, short time since peak) have high continuation value by construction, so the rule holds them. It only fires in cells where history says the trade is worth less than its current value.

Validation: fit on days before a cut-off, score after, then walk forward by week. Count runners (the archive's own 32) retained. Reject if any retained-runner count falls, or if out-of-sample gain is not positive in at least two of three folds. With 237 trades most cells will be empty; the honest expectation is that this needs the two-year option-bar history, not the tapes.

#### C.3 Premium efficiency

`e_t = (B_t − B_0 + θ·t) / (Δ_0 · F_t)` for `F_t` above a minimum (say 8 points); undefined otherwise.

Meaning: how much of the delta-implied gain the premium has actually delivered. `e < 1` persistently means volatility is being sold against the position or the book is thin.

Use as evidence, not a trigger: it feeds C.6. On 21 Dec the Opening Range put's residual went from −1.3 points at the peak to −4.9 at the exit, and the Leader call's residual was −4.7 of a −15 point loss, so the signal existed in both.

Validation: distribution of `e` at 60/300/900 s for eventual winners versus losers by book. Reject if the areas under the two curves do not separate (AUC under about 0.6) on held-out days.

#### C.4 Volatility-scaled trailing

Replace fixed percentages with multiples of the option's own recent noise: `σ_t` = standard deviation of 5-second changes in `B` over the last 5 minutes. Arm when `g_t·A_0 ≥ k_a·σ_t·√(τ_a)`; trail by `k_r·σ_t·√(τ_r)`.

Why: a 10 % trail is three noise units on a quiet ₹200 option and under one on a ₹60 option an hour before expiry. The owner's ladder test failed with fixed steps; this is a different object.

Runner safety: in a strong trend realised noise rises with the move, so the trail widens as the trade runs.

Validation: choose `k` on the earlier half only; a single pair for all books. Reject if runners retained falls below 32 of 32 or if net is not better on the later half. Literature caution: for a driftless process any trailing stop lowers expected return; it only pays if there is momentum in the premium (Kaminski and Lo; Glynn and Iglehart; Leung and Zhang).

#### C.5 Conditional favourable/adverse-excursion hazard

For each book estimate `h(t | m, a)` = probability the trade ends as a loser given it has reached peak `m` and trough `a` by time `t` and is still open. Kaplan–Meier by cell or a discrete-time logistic model on (m, a, t, book).

Use: this is the calibrated version of the owner's in-trade win chance (`winchance.py`, Doc 130), which already held on unseen days but lost money when used as a sell rule. So the proposal is narrower: use it only to *arm* another exit (for example allow C.6 to act only when the hazard is above 0.8), never to sell by itself.

Validation: reliability curve on held-out days; reject if the top-decile hazard bin's realised loss rate is under 0.75.

#### C.6 Sequential evidence on thesis failure (SPRT / CUSUM)

Each second compute a log-likelihood ratio increment `ℓ_t = log f_fail(x_t) / f_work(x_t)` on a small vector `x_t`: 15-second futures change in trade direction; own-bid change minus `Δ`·futures change (C.3 numerator); opposite option's bid change; number of peers against. Densities are fitted per book on archive trades labelled by outcome.

CUSUM: `S_t = max(0, S_{t−1} + ℓ_t)`; signal when `S_t ≥ h`. `h` is set from the false-alarm rate on archive *winners*, not from profit: choose the smallest `h` at which no archive runner is stopped.

```
S = 0
each second:
    x = features(ctx, pos)
    S = max(0, S + llr[src](x))
    if S >= H[src] and g < g_floor_guard: request_exit(next eligible bid, 1-5 s)
```

Runner safety: `h` is defined by "zero runners stopped in the fitting sample", and the statistic resets to zero whenever evidence favours the trade, so a pullback inside a trend does not accumulate.

Why it is better than Pressure: it does not need another book to fill on the same step, it has memory, and it can act before −10 %.

Validation: fit on the first 25 days, freeze, score on the rest. Report losers shortened, winners cut, runners retained, net. Reject if any runner is cut out of sample or if the net effect is inside the block-bootstrap noise. References: Wald (1945); Page (1954); Lorden (1971); Moustakides (1986).

#### C.7 Bayesian online change-point detection

Run Adams and MacKay's run-length recursion on the 5-second drift of `F_t` (and separately on `e_t`) with a constant hazard `1/λ` (λ about 10 minutes). The posterior probability that the run length is under 60 s is a "regime just changed" reading.

Use: an input to C.6 (as one of the features) rather than an exit. On its own it will fire on every pause.

Validation: does the reading, at the time of the peak, separate trades that then lost more than half their gain from those that did not? Reject on AUC under 0.6 out of sample.

#### C.8 Liquidity-sensitive exits

Two pieces.
1. Execution: when an exit is requested and top-of-book size is under the quantity, price the sale as the sweep (as Doc 156 `quote()` does), not the top bid (as Pressure does).
2. Evidence: bid-side depth within 3 ticks falling below the position's quantity, or spread widening beyond twice its 5-minute median, raises the C.6 statistic. It is never a trigger alone.

On 21 Dec the best bid showed 390, 910 and 585 units against 975, 1,040 and 715. All-in sizing means the account is routinely larger than the top of the book, so this is the realistic exit price.

Validation: archive already has `depth_*` columns for 28 days. Reject if depth-priced results differ from ask/bid results by less than fees.

#### C.9 Thesis invalidation, per book

Each source has a stated reason. Exit when the reason is false, not when a percentage is hit.
- Opening Range: the break is void if spot closes back inside the range by more than `x` points for `y` seconds *after* having extended. Today the only spot stop is the far edge (175 points on 21 Dec).
- Breakout: void if the index re-enters the noise band.
- Leader pullback: void if the futures make a new extreme against the pullback's origin.
- Filler: already has it (impulse origin).

Runner safety: runners by definition have not invalidated their thesis.

Validation: this is the one alternative that can be tested today on the 33 archive Opening Range trades and the two years of bars: count trades that returned inside the range and their subsequent outcome. Reject if more than a small share of eventual winners re-entered the range first. Owner's memory notes that 20 exit rules failed on the earlier year (Doc 120); test against that year before anything else.

#### Literature (primary)

- Kaminski, K. and Lo, A. (2014), "When do stop-loss rules stop losses?", *Journal of Financial Markets* 18, 234–254. Under a random walk the stopping premium is negative; stops add value only with momentum or regime switching. [MIT DSpace](https://dspace.mit.edu/handle/1721.1/114876)
- Leung, T. and Zhang, H. (2021), "Optimal trading with a trailing stop", *Applied Mathematics & Optimization* 83, 669–698. [Springer](https://link.springer.com/article/10.1007/s00245-019-09559-0), [arXiv 1701.03960](https://ar5iv.arxiv.org/html/1701.03960)
- Shiryaev, A., Xu, Z. and Zhou, X.Y. (2008), "Thou shalt buy and hold", *Quantitative Finance* 8(8), 765–776. Sell at once or hold to the horizon depending on drift over variance; nothing in between is optimal for geometric Brownian motion. [RePEc](https://econpapers.repec.org/RePEc:taf:quantf:v:8:y:2008:i:8:p:765-776)
- Glynn, P. and Iglehart, D. (1995), "Trading securities using trailing stops", *Management Science* 41. Cited from memory; my search did not return the record.
- Wald (1945) sequential probability ratio test; Page (1954) CUSUM, *Biometrika* 41; Lorden (1971) and Moustakides (1986) on CUSUM optimality; Adams and MacKay (2007), "Bayesian online changepoint detection", arXiv 0710.3742. Cited from memory; not re-fetched.

The common message for this system: a price-only stop or trail cannot add expected value unless premium paths have momentum, and the owner's own tests (ladder trail, minute-10 cut) are consistent with that. Exits that add value must condition on information other than the option's own price path: C.3, C.6, C.9.

---

### PART D — Doc 156

#### D.1 Actual completion status

- `research/audits/doc156/results/verification.json`: `complete: false, finished: 0, expected: 42, decimal_checks: 0`. All seven result CSVs except `coverage.csv` hash identically (empty). `coverage.csv`: 42 days `pending`, 3 with no packets. **Doc 162's "0 of 42, complete = false" is VERIFIED.**
- `control_check.json`: `archived_control_only: true, replays: 42, matched_fields: 2078`, control line 237 trades, 32 of 32 runners, 43 stalls, 33 Opening Range trades. It validates the new scorer against the Doc 150 archive only. **VERIFIED, and Doc 162 describes it correctly as supplying no challenger outcome.**
- 18 Dec four-account comparison (`research/audits/doc151/interim_2026-12-18_older_four_accounts.csv`): Summit and Advanced Entry −22,275.80; both exit-enabled accounts +1,763.92; stress −713.35. **VERIFIED.** One day, one trade.

**The 3 November marker (finding 5).** `data/replay/batch/doc151/events.txt`:

```
2026-12-21 12:02:13 started 2026-12-18 pid 11016
2026-12-21 13:38:40 Doc 156 driver 18388 waiting on serial history pid 12248
2026-12-21 14:45:04 finished 2026-12-18 rc 0
2026-12-21 14:47:07 Doc 156 2026-11-03 with doc151
2026-12-21 14:47:13 started 2026-11-03 pid 16932
```

- `2026-11-03_*/run.json`: `status: running`. `pulse.json`: 72,500 steps, replay-market 10:16:01, four built-in accounts at 3 trades each. No `d156.json`, so no Doc 156 result exists for any day.
- `pause` (15:49): "Owner requested pause… Active research worker suspended in memory… pid 16932 … state stopped".
- A read-only `tasklist` at audit time shows `python.exe` PID 16932 (about 160 MB) and PID 18388 (about 15 MB) both present. `history_health.json` was last rewritten at 23:22, and `driver.lock` is held open.

So: a Doc 156 run was started on 21 Dec, it ran for an hour inside market hours alongside the live engine (as did the 18 Dec run from 12:02), and it is suspended, not finished and not gone. Doc 162's two sentences are narrowly defensible (the handoff document itself started nothing; a file alone proves nothing) but a reader would conclude nothing is in memory. **MISLEADING.** The live engine's tick times show no ticks over one second before the close, so I found no evidence the replays harmed the session, but the owner's standing rule is no heavy jobs 09:15–15:30. I touched neither process.

#### D.2 Does the code match the three documented proposals?

**Lock** (`policy.py` L161, L167-172, L175-192, L243-250, L207-227). Matches the document.
- Basis: full-quantity executable ask at the open (`quote(..., buy=True)`), top of book if size suffices, else a five-level sweep; "Never size down for depth".
- The position's 18/10 print lock is switched off for the account's own `check_exit`; spot stop, level booking and the −10 % hard stop stay.
- Arms when the full-quantity sell value ≥ 1.18 × basis; signals at ≤ 0.90 × peak sell value; fills on a quote received at least 1 s after the signal and within 5 s, at the sweep price.
- Observations: (a) the hard stop still runs on print versus print, so the two thresholds use different bases; (b) bid-versus-ask is *stricter* than print-versus-print by the entry offset plus a half-spread, so marginal archive locks (27 Nov at +18.1 %, 1 Dec +19.1 %, 4 Dec +19.0 %) may no longer arm and would then ride to a level or the hard stop; the variant is not "more protection", it changes which trades arm; (c) the account stops mirroring the source for these trades, so later source signals can be displaced, which `results156.compare` does count.

**Re-entry** (L127-149, L54-98). Matches.
- Fires only when the Summit denial text starts with "summit: Breakout back into a contract at ". It then reruns every other Summit rule and asserts `cheaper` is among the active rules.
- Requires a trigger on the current step, not filled, "NOISE BREAK" in the reason; at least two backing peers; at both 15 s and 60 s: own bid up, opposite ask down, futures in favour.
- Observation: if an earlier rule in the list refuses first, the cheaper text is never seen and the case is not reconsidered; fine, but it means the test measures "cheaper was the first objection".

**Bounce** (L150-151, L162-172, L100-103, L228-260). Matches the document, with the logical weakness in finding 6.
- Qualifies at entry if ≥ 2 peers against, own bid up over 15 s, own ask down over 60 s, futures against over 60 s, opposite bid up over 60 s.
- At 15 s and at 30 s after entry (one-second windows; a missed window disables the rule): if the full-quantity bid ≥ basis ask, or fewer than two peers against, the rule is disabled for the trade. Only if both checks fail does it sell.
- "Bid below the ask paid" is true of almost any trade 15–30 s after entry because of the spread. So the checkpoints mostly re-test the peers; the real selection happened before entry. If `vulnerable` is predictive, refusing the entry is cheaper than buying and selling 30 s later. If it is not, the rule cuts recoveries. Doc 155's own timeout test saved ₹5,691 on the call but would have cut the opening winner (−₹7,338).
- 15 s and 30 s have no derivation beyond the 21 Dec call's saved marks (100.65 at 15 s, 98.35 at 30 s).

#### D.3 Integrity checks

| Question | Assessment |
|---|---|
| Look-ahead | None found. `confirmation` reads history frames with `h.t ≤ now` and the current quote; fills require a quote received ≥ 1 s after the signal. |
| Timestamp alignment | Quote age ≤ 5 s, depth age ≤ 5 s, both checked against the signal time. Reasonable. Latency is a fixed ≥ 1 s; no queue position. |
| Quote/depth alignment | `sweep()` rejects a depth snapshot whose top does not match the quote; evidence rows are re-audited by `bookcheck`. |
| Full-quantity execution | Enforced for the new exits. But quantity is still set by the paper print at entry, and scoring reprices afterwards. Decisions are taken on print-sized positions; Doc 162 flags the same limitation for Doc 150. |
| Trade displacement | Measured: matched / displaced / added, displaced winners, runners retained (`results156.py` L160-226). Good. |
| Shared mutable state | Each candidate has a private conductor and book. Two-level parity: the `reference` candidate must equal the same-pass primary (`worker156.py` L81-82), and the primary must equal the earlier control run (`results156.py` L139-143). That would catch a candidate corrupting source books. It would not catch one candidate affecting another through shared `ctx` objects; I saw no write to `ctx` in `policy.py`, but did not trace every inherited method. NOT FULLY VERIFIED. |
| Overfitting | All three rules, and both checkpoint times, come from three trades on one morning. `check156.py` uses those same three trades as its fixtures (L16). `results156.publish(final=True)` *requires* 21 Dec in the sample (L282) and `summarize` does not exclude it, so the inspiring day would sit inside the headline total. `delta_without_best` is a partial guard only. |
| Power | Opening Range: 33 archive trades, about 12 arming events, 2 basis flips. Cheaper refusals: 5 before 21 Dec. Bounce: an unknown subset of 128 Leader trades. Ten accounts × four price bases × two samples. Whatever comes out will not be distinguishable from noise for Lock and Re-entry. |
| Fragility | Rule selection by matching an English refusal string (L131) and a reason substring `" pb "` (L163). Asserted, but brittle. |

#### D.4 Verdict on Doc 156

**IMPLEMENTED BUT UNVALIDATED.** The harness is careful: private accounts, hash-pinned sources, parity against two controls, explicit gaps instead of invented fills, displacement accounting. The three rules are post-hoc repairs of three trades and the planned sample cannot confirm or reject two of them. If the owner resumes it, the report should (i) exclude 21 Dec from every headline, (ii) show the count of trades each rule actually changed before any rupee figure, and (iii) add an "entry veto on `vulnerable`" account beside Bounce so the two can be compared.

Are the three proposals logically defensible?
- Lock: defensible as plumbing (executable basis), not as a profit improvement. Symmetric noise.
- Re-entry: defensible in direction, because the rule it softens is unsupported. Simpler and equally defensible: retire `cheaper` to a shadow comparison. That is the owner's decision, and one day does not prove it.
- Bounce: weakest. Logically dominated by an entry veto on the same facts.

---

### 5. Claim ledger — Doc 162 §06, §09, §10, §11

| § | Claim | Verdict | Basis |
|---|---|---|---|
| 06 | Plan assigns a method only to Apex Edge / Filler `SPOT-PULLBACK` with pullback metadata; expiry-day uses structure; others −10/+20/30 min | VERIFIED | `summit_policy.py` L122-128, L248-264; plan counts 191/39/7 |
| 06 | Pressure description (15-min range break reversing within 180 s; 15 s confirmation; held bid below original ask; two peers; 1–5 s fill window) | VERIFIED | `summit_policy.py` L273-308; `council/summit_turn.py` |
| 06 | Omitted: the turn must fill on the same engine step, and `summit_turn` cannot signal while holding | MISLEADING by omission | L273-280; summit_turn HOLD 1800 |
| 06 | Plan + Pressure +37,348.52 over 41 days at ask/bid | VERIFIED | trades.csv: 17,51,187.86 − 17,13,839.34 |
| 06 | Only three distinct Pressure exits, all Opening Range puts | VERIFIED | management.csv: 30 Oct, 13 Nov, 23 Nov |
| 06 | Largest gain +24,039.71 on 18 Dec; not attributable to the live session | VERIFIED | interim CSV; Filler net difference |
| 06 | `liquid` approves aggregate depth, `_own_exit` passes the top bid | VERIFIED | L131-150, L291-295 |
| 06 | Not stated: Plan changed 10 trades in 41 days; one of three Pressure exits cut a trade the source closed at +3.1 % | VERIFIED WITH LIMITATIONS (the headline is right; the sample is 13 trades) | b1.py, b3.py output |
| 09 | Four accounts identical; ₹85,553.75 | VERIFIED | journal |
| 09 | Net at quotes −14,162.77; charges 811.77; giveback 25,411.12 | VERIFIED (arithmetic) | recomputed |
| 09 | Best bid showed 390 / 910 / 585 | VERIFIED | `live_sell` levels |
| 09 | Depth −14,269.97; stress −15,595.81; opening winner 11,154.12 swept | INSUFFICIENT EVIDENCE (not recomputed) | — |
| 10 | 98.95 vs 113.95 refusal with three peers in support | VERIFIED | conductor log 09:58:59 |
| 10 | +35,369.57 and "cannot be added to the ledger" | VERIFIED | `alternative.json` |
| 10 | "Five earlier matching cases together lost about ₹1,372" | VERIFIED; MISLEADING in emphasis | `cheaper.csv`; the five were 3 winners, 2 losers; origin rule had 6 trades and fails its placebo |
| 10 | Call: +4.55, −9.80, +7.35, 22.75, three peers against; 9 of 13 clear costs; best bid 102.20 < ask 102.50 | VERIFIED | entry_model row; journal |
| 10 | 145.612 vs 145.30; high bid 144.85 beats the ask-based threshold | VERIFIED | journal; `quotes.json` |
| 10 | Implication that an ask basis would fix the lock | PARTIALLY VERIFIED | true on this trade; symmetric across the archive (2 flips of 33, one each way) |
| 10 | Opposing turn 10:12:41 had neither a losing bid nor peers | VERIFIED | log row |
| 10 | 10:31:47 Filler, 11:01:59 Breakout (95.05 vs 110.30), 11:11:39 Leader refusals | VERIFIED | log rows |
| 10 | Not stated: the 110.30 reference was the Opening Range stop-out, not a Breakout sale | MISLEADING by omission | `summit.py` L511 |
| 10 | "Neither the quality of every skipped move nor the cause of every quiet minute can be inferred from seven rows" | INCORRECT as to what is knowable | the journal has every source book's trades; quiet after 11:11:39 was no proposal; three of four refusals turned away winners |
| 10 | "Three different failure locations" | PARTIALLY VERIFIED | admission: yes. Bounce protection: one case. Exit price basis: noise, not a failure location |
| 11 | Three variants as described; ten accounts; 1 s delay, 5 s expiry | VERIFIED | `policy.py` L8-12, L207-227 |
| 11 | 0 of 42, complete = false; control check 42 runs, 2,078 fields | VERIFIED | JSON files |
| 11 | 18 Dec +1,763.92 vs −22,275.80; stress −713.35 | VERIFIED | interim CSV |
| 11 | "No historical run was started for this handoff"; the marker "cannot establish a live process" | MISLEADING | events.txt, pause, tasklist: a Doc 156 worker is suspended in memory |
| 11 | "The 21 December cases inspired all three rules and cannot serve as independent validation" | VERIFIED, and commendable | but `results156.py` L282 puts that day in the final sample |

---

### 6. Direct answers within my brief

- **Q8. Why did Advanced Entry not change the losing trades on 21 Dec?** Trade 1: fallback, not enough history. Trade 2: its own "protect a short push" branch kept a trade every slower reading opposed. Trade 3: kept, and the entry was fine (+17.75 % in 14 minutes); the loss was an exit outcome. It is a veto model and vetoed nothing.
- **Q9. Are the three Doc 156 improvements logically defensible?** Lock: as plumbing. Re-entry: yes in direction, though retiring the rule is simpler. Bounce: no, an entry veto on the same facts dominates it.
- **Q16. Does the exit system adequately protect accumulated profits?** Per trade, mostly: no trade that reached +18 % closed negative in 41 days and only 8 of 136 that reached +10 % did. Winners keep about half their peak (median capture 0.54), which is the price of the runners. Across trades within a day, nothing protects the account: on 21 Dec it went +11.2 % then −14.4 %, and all-in sizing makes each later loser cost 10–16 % of the day's capital.
- **Q18 (my area). Biggest weakness?** Admission, not exits: 59 % of loss rupees come from trades that never reached +3 %, and the hindsight Summit rule stack decides which trades are admitted.
- **Q21. Retain unchanged**: the Leader/Breakout floor ladder; the −15 % and −10 % stops (evidence says tightening costs 43 % of winners); Pressure's "must be losing" condition; the Doc 156 harness design.
- **Q22. What would change my conclusions?** (a) A pre-registered out-of-sample period in which `cheaper` refusals lose materially more than they win; (b) evidence that the print-versus-ask offset is biased rather than symmetric on a larger sample; (c) a held-out demonstration that any price-only trail beats the current exits with all runners retained.

---

### 7. Attempt to disprove my three strongest findings

1. **"The cheaper rule is unsupported and cost the day."** Tried: does the full-engine archive show it earning its keep? Five refusals, net ₹1,372 saved, three of five were winners. Does the origin study? Six trades, placebo passes 16 of 40. Could the 21 Dec alternative be an artefact of displacement? No: three shadow accounts without the rule finished +49.8 %. **Survives**, with the limit that one day does not prove removal is profitable.
2. **"Nothing protects an unrealised winner and that is the main profit leak."** Tried: count them. 8 of 136, 11 % of loss rupees, none above +18 %. **Failed.** Rewritten as finding 2: the structural gap is real but small; the money is in trades that never work.
3. **"The lock missed because thresholds use the print, not the ask."** Tried: is the offset biased? Median −0.03 %, mean absolute 0.64 %, flips arming twice in 33, once each way. **Partly failed.** Downgraded to MEDIUM and restated: the reference is noisy, not biased; the cliff-edge design is the cause.

---

### 8. Assessment of ChatGPT's work in this area

Done well
- The 21 Dec ledger in Doc 162 §09–§10 is accurate to the paisa wherever I could recompute it.
- It volunteers evidence against its own work: the 18 Dec dependence of the Plan result, the top-bid execution issue, "four copies are three outcomes", "cannot be added to the ledger", "cannot serve as independent validation".
- The Doc 156 harness is the most disciplined piece of research engineering in the set.

Done inadequately
- It built three new rules from three trades the same afternoon, on a sample that cannot test two of them.
- It did not ask whether the `cheaper` rule deserves to exist, only how to add an exception to it.
- It did not count how often the "missed lock" pattern occurs (twice in 42 days) or check the symmetric case before proposing a new basis.
- Plan and Pressure are reported as a +₹37,349 improvement; they changed 13 trades in 41 days and one trade is 64 % of the gain. The document says so, but the headline table leads.

Misunderstood or overlooked
- Where the losses are. The exit work targets winners that turn; the archive says the money is lost on trades that never work.
- Pressure's dependence on another book's fill cadence.
- The suspended Doc 156 process, and that replays ran during market hours.
- That the session's quiet afternoon *can* be classified from the saved journal.

### 9. Could not verify

- Depth-swept and stress totals in §09 (−14,269.97, −15,595.81, 11,154.12).
- Why the Leader's +8 % floor did not hold on five archive trades that peaked above +10 % and closed negative.
- Why Apex Edge did not trade on 21 Dec.
- Whether Doc 156 candidates can affect one another through inherited conductor methods.
- Whether the replays running 12:02–15:49 slowed the live engine (tick statistics show no clear effect).
- Anything requiring a tape: true second-by-second paths, and whether the 09:58:59 signal would have passed Doc 156's `reentry_ok`.


---

# Appendix A06: Probability, calibration and statistical validity

## A06 | Probability, calibration and statistical validity

Audit of Doc 162 section 12 and Doc 152 (held-trade estimate), 21 Dec 2026. Read-only.

**How this was done.** I read `apex/engine/summit_odds.py`, `summit_odds.json`, `research/audits/doc152/fit.py`, `check.py`, `paired.json`, `walk_forward.csv`, `doc162/evidence/checks.json`, `apex/static/app.js` (lines 218-260, 795-1008), `apex/static/panels.js`, `apex/engine/winchance.py`, `apex/engine/tradecard/__init__.py`, `apex/engine_main.py` (1405-1440, 2773-2892). No project code was run or imported. I re-implemented the feature map, the fit and the walk-forward in my own scripts (in `...\scratchpad\audit162\a06\`: `s1.py` to `s5.py`), reading only saved files: `walk_forward.csv`, `doc150/results/trades.csv`, the 1-second quote archives `data/research/ds_v2/*.npz` (quote look-ups only, the same look-up `fit.py` does; no engine, no replay), `data/learning/win_chance*.json` and `data/paper/2026-1[12]-*.json`.

**Reproduction check on my own work.** My re-implementation reproduces the deployed coefficients exactly (max absolute difference 0.0) and all 3,857 walk-forward probabilities in `walk_forward.csv` to 2e-16. So every extra number below comes from the same data and the same model the document describes.

Literature is cited from memory (standard references); I did not re-fetch the papers in this session.

---

### 1. Summary of findings

| # | Finding | Severity | Where |
|---|---|---|---|
| F1 | The headline base rate (64 % net winners; entry reference 61-76 %) comes from a hindsight replay. The live paper account `conductor` closed 179 trades from 9 Nov to 21 Dec with 75 gross winners (41.9 %); the replay used for the labels shows 102 winners of 158 (64.6 %) on the same days. The number on screen describes a policy and fills that the live account has never matched. | HIGH (interpretation), not a code bug | `fit.py:18,51`; `summit_odds.json:12-13`; `data/paper/*.json` |
| F2 | Almost all of the "skill" is the current gain. A two-parameter model (intercept + gain) scores 0.13779 walk-forward against 0.14006 for the ten-parameter model; a two-bin rule (bid above or below entry ask) already gets 0.15236 against 0.23220 flat, which is 87 % of the whole improvement. Source, expiry day, time and the interaction add nothing measurable. | MEDIUM | my `s3.py`; `summit_odds.py:14-17` |
| F3 | The low end is over-confident. Walk-forward readings of 10 % or lower: 19 trades, 6 finished net positive (32 %); decile "said 7.7 %, happened 24.4 %" (90 % interval on the gap +1.7 to +34.9 points). In the full 237: 23 trades touched -12 % or worse between 1 and 30 minutes and 9 of them (39 %) still closed net positive, while the model's floor there is 4-8 % (15 % for the Filler). | HIGH for a trader who might act on it | `summit_odds.py:16` (clip), grid in section 3 |
| F4 | A step at second 60. At second 59 the display shows the source reference (60.7 % for the Leader); at second 60 with the bid exactly at the entry ask it shows 49.0 %. Across the 225 historical trades with a 60-second mark the jump has median -10.5 points; 68 % of trades jump by more than 10 points and 44 % by more than 20. The 60-second readings are biased low (said 56.4 %, happened 63.9 %) and too spread out (calibration slope 0.68). | MEDIUM | `summit_odds.py:66-67,78`; `fit.py:61` (weights) |
| F5 | The published comparison with the earlier display depends on the weighting. Averaging per trade (as reported) the new model is ahead by 0.0023 (not significant). Averaging per reading (each second the trader looks counts once) the new model is behind: 0.15131 against 0.14624. | MEDIUM (reporting) | `walk_forward.csv`, `fit.py:79-83` |
| F6 | Source terms rest on tiny samples. Filler: 10 trades, 10 wins (9 in the walk-forward). Breakout: 24. The 76.1 % Filler reference has a 90 % interval of roughly 79-100 % on the raw rate and no losing example at all. | MEDIUM | `summit_odds.json:89-109` |
| F7 | Other probability displays that mean different things sit on the same screen (reach card +10/+20/stop-first, entry path counts, agreement win rate, premium-held-up chances, LIVE points). Labels are mostly careful; the remaining blur is listed in section 2 (entry reference read as a forecast, the "-17 percentage points" line at second 60, a point % that can contradict its own history band, LIVE points and "interval" beside a %). | LOW-MEDIUM | section 2 |

Nothing in this module can open, veto or close a trade (verified by search: only `engine_main.py:1426, 2773-2778, 2883` and `tradecard/__init__.py:129-133` read it). All findings are about what the owner is told, not about orders.

---

### 2. Inventory: every probability-like number the trader can see

| # | Display (where) | What it actually estimates | Basis | Blur risk |
|---|---|---|---|---|
| 1 | **"Probability of net profit at exit"** headline, position panel (`app.js:851-879`), `summit_odds.chance` | P(final exit bid x qty - entry ask x qty - modelled charges > 0), for a trade still open now, **under the replayed Exits + Pressure policy** | Logistic on 237 replay trades, 41 days | The label does not say "replay" in the headline; the caveat is in a fold and a small line. See F1. |
| 1a | "Entry reference" for the first 59 s (same panel) | Shrunk historical share of net winners for the source book: (w + 20 x 152/237)/(n + 20) | Same 237 | Reads like a forecast for this trade; it is a book average. `netChange` then prints "Entry 61 % · -17.0 percentage points", which presents the 60 s artefact (F4) as news. |
| 1b | "History for 40-60 % estimates: 41.3 % finished profitable, 90 % range 33-51 %" (`app.js:864-868`) | Observed share in a 20-point forecast band, walk-forward, with a day-bootstrap interval for that share | 167 trades | Good and honest. But it can contradict the headline (headline 55 %, history 41 %), and nothing tells the owner which to believe. |
| 2 | **"ENDS IN PROFIT NOW: n IN 100"** half-ring (`app.js:228, 921-931`), `winchance.chance` | P(paper return > 0, **gross**, entry **print** to exit print) for a book's own trade | 470 rows, 313 replay + 157 live, books' own trades, refit nightly | Only shown when the four-account profile is off (`engine_main.py:2774, 2884-2889`). If the profile is switched, the same place on the screen silently changes from a net, ask-to-bid quantity to a gross, print-to-print quantity. |
| 3 | Trade card dial "Chance of ending in profit · now / at entry" (`panels.js:414-437`) | Same as 2, or the book's raw record | as 2 | In the live profile `tradecard.headline` returns early (`__init__.py:129-133`) with "See the position above" and no run record, so the dial (`tcChance`, `panels.js:414-419`) has neither `k10` nor a run: it shows "–" with the words "no counted record yet" under the caption "Chance of ending in profit · at entry". No second number is shown (good), but the wording says there is no record when there is one a few centimetres above. Cosmetic (LOW). Traced by reading, not by running the page. |
| 4 | Reach card: "stop first / neither / +20 % first", "+10 % on the way" (`app.js:933-948`) | P(premium touches +20 % before the stop), P(stop first), P(neither by the clock), P(touch +10 %) - first-passage quantities **fixed at entry** | `reach.py` first-passage v3 + log-odds shift counted on taped trades (`winchance.checked_chips`) | Correctly labelled "set at entry". It is a *touch* probability, not a *finish* probability; it never updates while the headline does. |
| 5 | Distance track "x pts of Nifty to the +20 % target" (`app.js:955-969`) | Not a probability: delta-gamma distance at entry | Greeks at entry | Fine. |
| 6 | Advanced Entry sentence: "In N three-minute scenarios, c covered costs and r reached +3 % before -3 %" (`app.js:886-887`) | A count of same-session historical 3-minute paths re-priced with current Greeks. A scenario frequency for a **3-minute, +3 % / -3 % race** | up to ~19 dependent paths | The text says "They measure a different outcome from profit at exit". Good. The ratio r/N is easy to read as a win chance (5/9 = 56 %); it is not calibrated (Doc 162 s.7 says so). |
| 7 | "Historical win rate by agreement" (`panels.js:341-346`) | Share of past trades that won given how many other books agreed, k minutes in | counted table (`agree.py`) | A third "win rate" for the same open trade, conditioned on something else. Labelled as a count of agreement only. |
| 8 | Premium-held-up panel: "+5 % before -5 %", "+10 % before -10 %", "if bought at the ask now, followed 30 minutes on the bid" with a "likely range" (`panels.js:216-231`) | P(symmetric target before symmetric stop within 30 min) for a *hypothetical new purchase* of a flagged option | `revprob.py` | Clear label. Different contract, different horizon, not the held trade. |
| 9 | Voice line "From here I fired within 10 minutes ..." (`voice.py:21-32, 597`) | P(a trigger fires within 5/10/15 min) by phase | fitted 19 Oct-11 Nov; note says it leans high | A probability of a *signal*, not of profit. |
| 10 | Voice box "CHANCE OF WINNING, AS COUNTED" (`voice.js:151-152`) | A book's live record in words | live trades | Yet another base rate (live, gross). |
| 11 | "Entry score n of 100 (a hand-written score, not a chance)" (`app.js:986`) | Heuristic | none | Correctly disclaimed. |
| 12 | LIVE evidence: balance -100..+100, "coverage %", interval (`insights.js:198,236`; `index.html:128`) | Signed budgeted points; the interval is "missing weight could land either side". No frequency meaning | none | Text says "never win odds". A "+62.87" beside a "63 %" headline invites confusion; the "interval" is not a statistical interval. |
| 13 | Forecast Lab fan / pT, side-now card | P(index up over the horizon); "which side now" (wins about 38 % on normal days per earlier project notes) | separate process | About the index, not the option trade. I did not re-audit these. |

**Quantities nobody shows.** Expected rupee result, expected best gain (MFE), time to target, P(move within time) for the held trade. Given F2 and the payoff shape (section 8), expected rupee result matters more to an all-in buyer than P(win): on the replay ledger the average win is Rs 20,110 and the average loss Rs 15,360, so break-even needs about 43 % winners, and the top 10 trades carry 63 % of the total.

---

### 3. The held-trade model, reconstructed and evaluated

#### 3.1 Formula (from `summit_odds.py:14-31`, `summit_odds.json:111-122`)

For held time s seconds, gain g = 100 x (bid / entry_ask - 1):

- s < 60: p = (w_src + 20 x 152/237) / (n_src + 20). Leader 60.7 %, Opening range 65.7 %, Pullback 65.9 %, Breakout 63.2 %, Filler 76.1 %.
- 60 <= s <= 1800: m = ln(clip(s/60, 1, 30)); G = clip(g, -12, 20)/5;
  logit p = 0.2487 + b_src + 0.1383 x expiry + 0.1782 x m + 1.0803 x G + 0.1408 x G x m,
  with b_src = -0.2881 (Leader), -0.1075 (Opening range), -0.0802 (Pullback), -0.1696 (Breakout), +0.6453 (Filler).
- s > 1800: withheld.

Fit (`fit.py:55-72`): weighted logistic loss, each trade's marks share a total weight of 1 (`w = 1/len(obs)`), ridge penalty 1.0 x sum of squared coefficients except the intercept (features not standardised), last two coefficients bounded >= 0. Intercept plus five source dummies is over-parameterised; the ridge resolves it.

Observations:
- The non-negativity bound is **not binding** (refitting without it gives identical walk-forward numbers), so "the fitted price slopes are nonnegative" is true but is a property of the data, not of the constraint.
- The penalty is fixed at 1.0 whatever the training size (63 trades in the first fold, 237 at the end), so early folds are regularised about four times harder in relative terms. Changing it to 0.1 changes the walk-forward Brier by 0.0004. It is not doing much.
- Model form, clip bounds, prior strength 20 and the weighting were chosen with all 41 days visible. The walk-forward is honest about coefficients, not about design choices. I see no sign of heavy tuning, so I rate the optimism as small.

#### 3.2 Grid (deployed coefficients, my evaluation). Leader, non-expiry; columns are minutes held

| gain | 1 | 2 | 5 | 10 | 20 | 30 |
|---|---|---|---|---|---|---|
| -20 % (clipped to -12) | 6.7 | 6.0 | 5.3 | 4.7 | 4.3 | 4.0 |
| -12 % | 6.7 | 6.0 | 5.3 | 4.7 | 4.3 | 4.0 |
| -8 % | 14.6 | 14.2 | 13.7 | 13.3 | 12.9 | 12.7 |
| -5 % | 24.6 | 25.1 | 25.7 | 26.2 | 26.7 | 27.0 |
| -3 % | 33.5 | 34.9 | 36.9 | 38.4 | 40.0 | 40.9 |
| -1 % | 43.6 | 46.2 | 49.7 | 52.3 | 54.8 | 56.3 |
| 0 % | 49.0 | 52.1 | 56.2 | 59.2 | 62.1 | 63.8 |
| +1 % | 54.4 | 57.9 | 62.5 | 65.7 | 68.9 | 70.7 |
| +3 % | 64.8 | 68.8 | 73.7 | 77.1 | 80.2 | 81.8 |
| +5 % | 73.9 | 77.9 | 82.6 | 85.5 | 88.0 | 89.3 |
| +10 % | 89.3 | 92.0 | 94.6 | 96.0 | 97.1 | 97.6 |
| +20 % and above | 98.6 | 99.2 | 99.6 | 99.8 | 99.9 | 99.9 |

Filler at -12 %: 15.5 % at 1 min; at 0 %: 71.0 %; Breakout and expiry-day rows are within about 3 points of the Leader rows.

**Monotonic in gain?** Yes, everywhere: d logit / dG = 1.0803 + 0.1408 m, between 1.08 and 1.56 per 5 % of gain. No reversal.

**In time?** d logit / dm = 0.1782 + 0.1408 G, which changes sign at g = -6.33 %. Above that, waiting raises the number; below it, waiting lowers it. Sensible in direction.

**Clip edges.** Below -12 % the number freezes at 4-8 % (flag `clipped` shows "model input capped"). Above +20 % it freezes at 99-100 % (displayed ">99 %"). 5.6 % of all historical marks are above +20 % and every one belonged to a net winner, so the top cap is harmless. 0.8 % of marks (39 marks, 18 trades) are below -12 %; 56 % of those marks belong to trades that finished net positive. The bottom of the scale is wrong by a wide margin (F3).

**Thin source.** The Filler term (+0.645) is fitted on 10 wins of 10. It lifts every Filler reading by about 20 points at mid-scale (0 % gain, 1 min: 71 % against 49 % for the Leader). Walk-forward, the Filler's 9 trades all won, so this looked "under-confident" (said 81.8 %, happened 100 %), but nine trades on six days cannot support a 20-point premium. First Filler losses will make it look badly wrong.

#### 3.3 The step at 60 seconds (F4)

| | value |
|---|---|
| Leader, second 59 | 60.7 % |
| Leader, second 60, bid = entry ask | 49.0 % |
| Leader, second 60, bid 1 % below entry ask | 43.6 % |
| Median gain at 60 s across 225 trades (ask to bid) | -0.06 % (quartiles -2.45 %, +2.69 %) |
| Jump (60 s reading minus entry reference), median | -10.5 points |
| 5th / 25th / 75th / 95th percentile of the jump | -48.2 / -23.8 / +3.2 / +28.0 points |
| Trades with a jump over 10 / over 20 points | 68 % / 44 % |

The jump at zero gain carries no information: of trades whose 60-120 s gain was within 1.5 % of zero, roughly 51-69 % finished net positive in the same data (around 60 %), which is what the entry reference says. The model's 49 % is an artefact of three things:

1. **Weighting** (`fit.py:61`). One unit of weight per trade spread over its marks makes a short trade's early marks heavy. Short trades are mostly losers (held 60-300 s: 25 winners of 60; held 300-1800 s: 115 of 158). So early marks, as weighted, look worse than the set of trades a trader actually sees at second 60, where every open trade counts once.
2. **Shape.** One straight line in log-minutes for the level and one for the slope. Fitted on 60-second marks alone the data wants intercept 0.66 and gain slope 0.78 per 5 %; the deployed curve gives about -0.04 (Leader) and 1.08. At 5 minutes: wanted slope 0.89, deployed 1.31. At 10 minutes they agree (1.43 against 1.41).
3. **No join condition.** Nothing ties the logistic at s = 60 to the prior at s = 59.

Walk-forward evidence that this matters: at 60 s the model said 56.4 % on average and 63.9 % happened (166 trades); mark-level calibration slope 0.68 at 60 s, 0.54 for 90-180 s, 0.76 for 210-600 s, 0.96 beyond 10 minutes. A slope below 1 means readings are too extreme: the display over-reacts to the first minutes of bid movement. The earlier display (`winchance`, heavily regularised) has slopes of 1.25-1.9, i.e. it under-reacts, and that is why it scores better at 60 s (0.21034 against 0.22283) and loses later.

At 1,800 s there is no jump, only a cut-off: the estimate disappears ("Beyond the 30-minute validation window"). Eight of 237 trades were held longer (7 winners). Withholding is the right choice with 6 marks at 1,800 s.

---

### 4. Training and validation audit

| Item | Finding |
|---|---|
| Training rows | 237 scored `trial_plan_pressure` trades in `doc150/results/trades.csv`, 41 days, 21 Oct-18 Dec; 152 net winners (64.1 %). Verified. Checksum-guarded (`fit.py:16`). |
| Label | `touch_pnl > 0`: (exit bid - entry ask) x all-in quantity - modelled charges, under the **replayed** Exits + Pressure policy with replay fills. |
| Marks | 60 s then every 30 s to 1,800 s, strictly before exit, quote within 1 s and age <= 5 s. 5,092 marks on 226 trades in the full fit; 11 trades (5 winners) closed before 60 s and contribute nothing. Median 21 marks per trade, range 1-59. |
| Scheme | Expanding window by date; a day is scored by a model fitted on strictly earlier days, after at least 8 days and 60 trades. 32 scored days (3 Nov-18 Dec), 174 entries, 167 with marks, 3,857 marks. Verified by exact reproduction. |
| Leakage | None found between train and test at trade or day level. Marks of one trade never straddle the split. |
| Weighting | 1 per trade in the loss and in the reported Brier. Consistent with each other; not the weighting a viewer experiences (F4, F5). |
| What is excluded from the score | The first 9 days (63 trades with marks) by the warm-up rule; trades under 60 s; everything after 30 minutes. Legitimate, but the in-sample Brier of the deployed model on all 226 trades is 0.171, not 0.140, so the walk-forward figure is on an easier-than-average subset (Oct 0.162, Nov 0.181, Dec 0.165 in-sample). |
| Old comparator | `winchance._fit_model` refitted on `data/learning/win_chance_rows.json` rows before each day. That file was rewritten on 21 Dec 16:36 (now 470 rows to 21 Dec), so `fit.py` would not reproduce the stored `old` column exactly today. Also the old model was trained on a gross label and fed a gain from the entry print; it is graded on the net label. The comparison is slightly tilted against the old model and the new one still does not beat it. |
| Clustering | Win/loss is not clustered by day in this ledger (ANOVA ICC -0.03). Day-level and trade-level bootstraps give the same intervals. Rupee results are very clustered (top three days = 50 % of the total). |

#### 4.1 Recomputed scores (all reproduce the document)

| Measure | Trades | Marks | Comparator | Held estimate | My recomputation |
|---|---|---|---|---|---|
| All eligible | 167 | 3,857 | 0.23220 flat | 0.14006 | 0.232199 / 0.140063 |
| Paired with earlier display | 158 | 3,520 | 0.14492 | 0.14260 | 0.144921 / 0.142604 |
| Paired at 60 s | 157 | 157 | 0.21034 | 0.22283 | 0.210343 / 0.222827 |
| Paired difference, 90 % | | | | -0.01447 to +0.00866 | -0.01404 to +0.00886 (day blocks, my seed); -0.01403 to +0.00973 (trade blocks); 95 %: -0.0167 to +0.0107 |
| 60 s difference, 90 % | | | | -0.00031 to +0.02503 | -0.00041 to +0.02480 (day); -0.00203 to +0.02698 (trade) |

Share of bootstrap samples in which the new model beats the old: 63 % overall, 6-8 % at 60 s.

#### 4.2 Additional scores

| Measure (walk-forward, 167 trades) | Value |
|---|---|
| Brier, per reading instead of per trade | new 0.14834, flat 0.20171 |
| Paired, per reading | **new 0.15131, old 0.14624** (new worse) |
| Log-loss per trade | 0.428 against 0.657 flat |
| AUC | 0.874 trade-weighted, 0.824 per reading; 0.673 at 60 s, 0.759 at 5 min, 0.854 at 10 min |
| Murphy decomposition (deciles, trade-weighted) | reliability 0.0035 (90 % 0.0020-0.0116), resolution 0.0937 (0.075-0.114), uncertainty 0.2302; 0.0035 - 0.0937 + 0.2302 = 0.1400 |
| New minus flat, 95 % | -0.092 (-0.114 to -0.072) overall; at 60 s -0.015 (-0.039 to +0.012), i.e. **not distinguishable from one flat number at 60 s** |
| Entry reference against pooled rate | 0.23166 against 0.23220: no skill, as the document says |
| Nested Platt recalibration on earlier out-of-sample readings (105 trades scorable) | 0.14202 raw, 0.14203 recalibrated: no gain |

Calibration by decile (trade-weighted; interval is a 90 % day-block bootstrap of happened minus said):

| said | readings | trades | mean said | happened | gap | 90 % interval |
|---|---|---|---|---|---|---|
| 0-10 % | 61 | 19 | 7.7 | 24.4 | +16.7 | +1.7 to +34.9 |
| 10-20 % | 166 | 44 | 14.7 | 16.7 | +2.0 | -6.7 to +10.6 |
| 20-30 % | 185 | 65 | 25.1 | 19.7 | -5.4 | -12.5 to +4.4 |
| 30-40 % | 247 | 84 | 35.6 | 24.5 | -11.2 | -18.9 to -0.7 |
| 40-50 % | 317 | 89 | 45.4 | 37.4 | -8.0 | -18.0 to +4.8 |
| 50-60 % | 311 | 102 | 55.1 | 45.1 | -10.1 | -20.7 to +1.1 |
| 60-70 % | 297 | 103 | 65.0 | 63.8 | -1.2 | -10.3 to +8.7 |
| 70-80 % | 407 | 100 | 75.4 | 68.9 | -6.6 | -19.4 to +6.2 |
| 80-90 % | 494 | 100 | 85.1 | 86.0 | +0.9 | -5.5 to +6.9 |
| 90-100 % | 1,372 | 98 | 97.1 | 97.3 | +0.2 | -1.8 to +1.9 |

Reading: reliable above 80 %. Between 30 % and 60 % the display runs about 10 points high. Below 10 % it is far too low. "Ever shown 25 % or lower": 61 trades, 24 won (39 %). "Ever shown 90 % or higher": 98 trades, 93 won.

By source (trade-weighted; interval as above):

| Source | trades | days | said | happened | gap (90 %) | Brier | gain-only Brier | flat |
|---|---|---|---|---|---|---|---|---|
| Leader | 91 | 29 | 66.9 | 59.3 | -7.6 (-14.3 to -1.2) | 0.1525 | 0.1504 | 0.2470 |
| Opening range | 21 | 21 | 60.9 | 61.9 | +1.0 (-12.9 to +14.1) | 0.1671 | 0.1531 | 0.2408 |
| Pullback | 28 | 19 | 71.2 | 75.0 | +3.8 (-2.2 to +9.7) | 0.1026 | 0.0965 | 0.1993 |
| Breakout | 18 | 14 | 59.4 | 55.6 | -3.9 (-14.5 to +6.3) | 0.1265 | 0.1286 | 0.2533 |
| Filler | 9 | 6 | 81.8 | 100 | +18.2 (+9.9 to +30.3) | 0.0955 | 0.1211 | 0.1223 |

The Leader, which supplies over half the trades, is over-stated by about 8 points. Expiry days (62 trades, 7 days): said 70.9, happened 67.7. Other days (105 trades, 25 days): said 64.5, happened 61.9. November: said 67.8, happened 67.7. December: said 65.8, happened 59.5.

Each open trade counted once, by time held: 60 s said 56.4 / happened 63.9; 90-180 s 60.5 / 67.4; 210-300 s 64.0 / 72.0; 330-600 s 72.0 / 74.4; 630-900 s 75.6 / 73.0; 930-1,800 s 80.3 / 81.5. The first five minutes are biased low by 7-8 points.

#### 4.3 Is the skill just "a trade that is up tends to finish up"? (F2)

Same walk-forward folds, same marks, my refits:

| Model | parameters | per trade | per reading | at 60 s | from 5 min |
|---|---|---|---|---|---|
| One flat number | 1 | 0.23220 | 0.20171 | 0.23291 | 0.20309 |
| Bid above / below entry ask (two bins) | 2 | 0.15236 | 0.15887 | 0.22538 | 0.12259 |
| Intercept + gain | 2 | **0.13779** | 0.14615 | **0.21296** | **0.10907** |
| Isotonic in gain | free | 0.13807 | 0.15061 | 0.22303 | 0.10999 |
| Gain, log-minutes, interaction (no source, no expiry) | 4 | 0.13820 | 0.14722 | 0.21535 | 0.10971 |
| **Deployed form** | 10 | 0.14006 | 0.14834 | 0.21815 | 0.11053 |

Deployed minus gain-only: +0.00227 (90 % -0.0012 to +0.0057). Deployed minus two-bin rule: -0.0123 (-0.0187 to -0.0058).

So: yes. The sign of the current gain delivers 87 % of the improvement over a flat number; the level of the gain delivers the rest; source, expiry, time held and the interaction deliver nothing that can be measured on this sample. Doc 152 half-says this ("A move already in profit is informative about the final outcome"); Doc 162 does not. The honest description of the display is "a smooth read-out of how far the bid is above or below your entry ask, expressed as a past frequency".

It follows that the number tells the owner nothing the P&L line does not already show, except the conversion to a frequency, and that conversion is where the errors are (low end, first minutes).

---

### 5. Policy-transfer risk (F1)

**What the label is.** "Net winner" under a full-engine *replay* of Original Summit + Plan + Pressure with touch (ask in, bid out) fills and study charges. That policy did not exist before 20 Dec, has never run live, and predates Advanced Entry. The live lead on 21 Dec was Advanced Entry + Plan + Pressure with next-print fills.

**How far the replay is from the live record.** From the saved journals `data/paper/2026-11-09.json` to `2026-12-21.json`, account `conductor`:

| | trades | winners | share |
|---|---|---|---|
| Live paper account, gross (paper prints) | 179 | 75 | 41.9 % |
| Same, exit bid above entry ask by more than 0.12 % (rough charge allowance) | 179 | 71 | 39.7 % |
| Replay labels used by this model, same 28 days | 158 | 102 | 64.6 % |

Caveats, stated plainly: the live account ran several different rule sets over this period (the Summit rules only from 16 Dec), so this is not the same policy on both sides, and Doc 149 line 17 already acknowledges a gap between recorded decisions and the backtest. But that is the point: the display's base rate belongs to a policy no account has traded, and the only live evidence there is sits 22-25 points lower. For the books' own live trades (the `kind = live` rows in `win_chance_rows.json`, 30 Nov-21 Dec) the gross winning share is 80 of 157 (51 %): Leader 43/89, Pullback 13/28, Opening range 8/15, Breakout 16/25.

With the replay's own payoff sizes (average win Rs 20,110, average loss Rs 15,360) break-even needs about 43 % winners. The live account's 42 % is at break-even; the replay's 64 % is a very profitable system. The display inherits the second world.

**What the number means to the trader then.** "Among replayed trades of this source that stood at about this gain after about this long, this share closed above entry ask plus charges, when a replay engine managed the exit." It is conditional on (a) the replay's exits, (b) the replay's fills, (c) the replay's selection of entries. It is not the chance that *this* live trade makes money. The gain-conditional part (a trade that is +5 % after 10 minutes usually finishes positive) probably transfers reasonably, because it is close to arithmetic once the exit rules are similar. The level part (entry reference, intercept, source terms) is the part most exposed to the transfer gap, and it is the part with no walk-forward skill anyway (0.23166 against 0.23220).

**Sample size per source and what it supports** (raw net-winner share, Wilson intervals):

| Source | n | wins | share | 90 % interval | 95 % interval |
|---|---|---|---|---|---|
| Leader | 128 | 77 | 60.2 % | 52.9-67.0 | 51.5-68.2 |
| Opening range | 33 | 22 | 66.7 % | 52.4-78.4 | 49.6-80.2 |
| Pullback | 42 | 28 | 66.7 % | 54.0-77.3 | 51.6-79.0 |
| Breakout | 24 | 15 | 62.5 % | 45.8-76.7 | 42.7-78.8 |
| Filler | 10 | 10 | 100 % | 78.7-100 | 72.2-100 |
| All | 237 | 152 | 64.1 % | 58.9-69.1 | 57.8-70.0 |

All five intervals overlap. There is no statistical basis for showing a different entry reference per source; the differences between 60.7 %, 63.2 %, 65.7 %, 65.9 % and 76.1 % are noise. These intervals also ignore the replay-to-live gap, which is larger than any of them.

---

### 6. Is one logistic regression adequate? What ~240 trades can support

Effective information: 237 trades, 85 in the smaller class. The usual planning rule of 10-20 events per fitted parameter (Peduzzi et al. 1996; Riley et al. 2019-2020 give stricter criteria based on shrinkage and optimism) allows about 4-8 parameters. The deployed model has 10 (ridge reduces the effective count). The evidence in 4.3 says 2 are enough.

| Option | Verdict for this data size | Why |
|---|---|---|
| **Keep a logistic, but simpler** | Defensible now | Intercept + gain (optionally one time term). Drop source and expiry. Fit per-reading at fixed checkpoints or add a time-specific intercept so the 60 s level is right. |
| **Isotonic or beta calibration on top** (Zadrozny & Elkan 2002; Kull et al. 2017; Niculescu-Mizil & Caruana 2005) | Marginal now | My nested Platt recalibration gave zero gain (0.14202 to 0.14203). Isotonic in gain alone matches the logistic per trade and is worse per reading. With 19 trades in the lowest decile, a free-form calibrator will chase noise. A two-parameter beta/Platt map fitted per checkpoint is the most that is defensible. |
| **Discrete-time hazard / competing risks** (Singer & Willett 1993; Fine & Gray 1999) | Needs more data | Exit reasons on the ledger: forward trail 40, stall lock 27, break-even lock 21, stall 20, council stop 19, target 18, stop 17, time 16, lock 13, +3 % take 9, others. Collapsed to three causes (profit exit, loss exit, time/other) that is about 80 events per cause; a cause-specific hazard with gain and time needs 3 x (2-4) parameters per 30-second step family: borderline. It would give what the owner actually wants (P(target before stop), time to exit) but each cause-specific curve would rest on a few dozen events per time bucket. Worth building as *research* once there are 600+ trades from one fixed policy. |
| **First-passage under drift-diffusion with state-dependent drift** (inverse-Gaussian hitting times; Cox & Miller 1965) | Not as a fitted model | The barriers here are not fixed: trailing locks, stall locks and pressure exits move. A closed-form two-barrier hitting probability with constant drift mu and volatility sigma, P(hit +a before -b) = (1 - e^{-2 mu b / sigma^2}) / (1 - e^{-2 mu (a+b) / sigma^2}), is usable as a *prior* for the reach card (which the project already has). Making drift depend on state adds parameters that 237 paths cannot identify, and option premium is not a diffusion with constant coefficients over 30 minutes near expiry (gamma, theta, IV). This is where false precision would come from. |
| **Conformal intervals** | Not directly; use the binned bootstrap or Venn-Abers | Conformal prediction for a binary outcome gives prediction *sets* ({win}, {lose}, both), not an interval on the probability. The right tool for "a probability with an honest range" is a Venn-Abers predictor (Vovk & Petej 2014), which returns a (p0, p1) pair with a validity guarantee under exchangeability. With about 170 calibration trades the pair would be wide in the tails, which is the truth. The existing 20-point band with a day-bootstrap range is a reasonable poor man's version. Exchangeability fails across a policy change, so neither survives F1. |
| Gradient boosting, neural nets, per-source models | No | 85 losing trades. |

**Recommended form (not implemented, proposal only).**

For checkpoints t in {1, 2, 5, 10, 20} minutes, with one row per trade open at t:

    logit P(net win | open at t, g_t) = a_t + b_t x clip(g_t, -8, +10)/5

with a_t and b_t shrunk towards a smooth function of ln t (a 2-parameter line each, i.e. 4 parameters in all), fitted per reading (each open trade counts once at each checkpoint), and a continuity constraint p(60 s, g = median spread) = pooled entry rate. Display the 20-point band's observed share and range as the primary figure and the model's point value as secondary. Show nothing below "under 1 in 4" and nothing above "over 9 in 10".

**Validation protocol.**

1. Fix one policy and one fill rule. Record, for every live lead trade, the displayed value at 60 s, 5 min and 10 min, the gain at those instants, and the final net result (ask in, bid out, charges).
2. Pre-register: primary metric = calibration-in-the-large and calibration slope at each checkpoint (per reading); secondary = Brier against (i) the pooled live rate and (ii) the gain-only two-parameter model; tertiary = the lowest band's observed share.
3. Nested walk-forward by date: outer loop scores a day with a model fitted on earlier days; any choice of clip bounds, penalty or calibrator is made in an inner walk-forward on the training days only.
4. Score per trade *and* per reading; resample whole days for intervals; report both.
5. Decision rule fixed in advance, e.g. "keep the display if, after 150 live trades, the 90 % interval for happened minus said at 5 minutes lies within +/-10 points and the lowest band's observed share is below 25 %".

**Sample-size arithmetic for that test.** To detect a 10-point calibration error at a base rate near 0.6 (variance 0.24) with 5 % two-sided size and 90 % power needs about (1.96 + 1.28)^2 x 0.24 / 0.01 = 252 trades; a 15-point error needs about 112. At 3-6 lead trades a day that is 20-80 sessions. Proving the new display beats the old one is not feasible: the per-trade paired Brier difference has a standard deviation near 0.088, so detecting the observed 0.0023 would need over 10,000 trades, and even a 0.005 difference needs about 2,400.

---

### 7. How the owner should read each number during a live trade

| Number | One plain sentence | Interval or withhold? |
|---|---|---|
| Entry reference (first minute) | "In a replay of an earlier rule set, about six in ten trades from any of these books closed above cost; the live account has done closer to four in ten." | Show one pooled figure with its range (58-70 % replay) and the live count beside it; do not show per-source differences. |
| Held estimate, 1 to 5 minutes | "This is mostly your current profit or loss restated; in the first minutes it over-reacts and reads about seven points low." | Show the band's observed share and range rather than a point; or withhold until 2-3 minutes. |
| Held estimate, 5 to 30 minutes, above 80 % | "Trades this far ahead closed positive nearly every time in the replay." | Reliable (said 85 / happened 86; said 97 / happened 97). Can be shown as is. |
| Held estimate, 30 to 60 % | "Read it about ten points lower than shown." | Show the band (e.g. 33-51 % for the 40-60 band) instead of the point. |
| Held estimate, under 20 %, and especially under 10 % | "It says almost no chance; in the record about one trade in four to one in three still closed positive." | Withhold the point; show "under 1 in 4". Never a reason to sell by itself (the project's own Doc 130 found selling on a low reading lost money). |
| "Model input capped" | "The gain is outside the range the model was fitted on; the number has stopped moving." | Withhold. |
| After 30 minutes | No number. | Correctly withheld. |
| Reach card (+10 / +20 / stop first) | "Chances of touching those levels, worked out once at entry; they do not update." | Keep as is; it is a different question (touch, not finish). |
| Entry path counts (r of N reached +3 %) | "How many of this morning's three-minute stretches would have paid; not a win chance." | Show as a count only, never as a percentage. |
| LIVE points and its "interval" | "A tally of readings for and against; the range only says how much is missing." | Never beside a % sign; rename the range so it is not read as a confidence interval. |
| Agreement win rate | "How trades did when this many other books agreed." | Fine with its count. |

---

### 8. Statistical hygiene across Docs 148-161

**How many things were tried on the same 41 dates** (counts taken from the documents themselves; earlier work from the project record):

| Document | Alternatives compared on the same tapes |
|---|---|
| 148 | 149 books and accounts ranked on 14 December days; a saved grid of 150 alternatives; signal-combination reconstructions (Pair, Trio) chosen from that view |
| 149 | 3 whole policies (Summit, Pair, Trio), two of them picked after looking at December |
| 150 | 8 accounts (2^3 switches), several cost bases (touch, depth, stress, intact) |
| 151 | 4 accounts; about ten hand-set thresholds in Advanced Entry (one third, one half, 3 %, 3 minutes, 15 s / 60 s, two of three peers, 70 % coverage, six paths), stated as fixed in advance, with no completed historical result |
| 152 | 1 model form reported; design choices (clip, strength 20, penalty 1, weighting) made on all data |
| 155-156 | 3 new rules inspired by the three trades of 21 Dec; 10 study accounts; 0 of 42 runs finished |
| 157-161 | 6 score families, dozens of budgets and thresholds; no outcome test at all |
| Before 148 (project record) | searches over 3,962 conductor choices, 27,840 pools, about 20 hindsight rules behind "Alpha" and "Summit" |

So the Summit baseline itself (Rs 17.1 lakh over 41 days) is the survivor of thousands of comparisons on these same tapes, and everything in 148-161 is measured relative to it on the same tapes.

**Correction framing.**

- For "is A better than the control" among K alternatives on one sample: White's Reality Check (2000) or Hansen's SPA test (2005): bootstrap the *maximum* of the K mean daily differences under the null. For Doc 150 no correction is even needed to reach a verdict: the best alternative's own reported interval for the mean daily improvement (-Rs 238 to +Rs 2,423) includes zero before any adjustment, and 35 of 41 days are ties.
- For "is the surviving strategy's Sharpe real" after N trials: the deflated Sharpe ratio (Bailey & Lopez de Prado 2014) compares the observed Sharpe with the expected maximum under the null, roughly sigma_SR x sqrt(2 ln N). The replay's daily Sharpe is 0.49 on 41 days (standard error about 0.16 before the skew of +2.3 widens it). For N = 1,000 trials the expected best null Sharpe is about 0.16 x 3.7 = 0.58; for N = 4,000 about 0.64. **The headline replay result is not distinguishable from the best of that many random rule sets.** The project's own earlier notes (four-year test break-even; live 12 days up, 15 down) say the same thing from the other side.
- Probability of backtest overfitting (Bailey, Borwein, Lopez de Prado, Zhu 2017) by combinatorially symmetric cross-validation is the right tool for the 149-book and 150-alternative tables in Doc 148; Doc 148 cites this literature, to its credit.
- Harvey, Liu & Zhu (2016): with this much searching a t-statistic near 3 (the replay's daily t is 3.17) should not be treated as evidence.

**What an untouched forward test must look like under all-in sizing.**

1. **Freeze** one lead policy, one fill rule, one charge model, in writing, before the first session. No rule edits during the test; any edit restarts the clock. Comparison accounts may run, but only one pre-named comparison is confirmatory.
2. **Unit of analysis: the day** (Rs 1,00,000 fresh each morning), because all-in compounding inside the day makes trades within a day dependent in rupees.
3. **Primary metric, named in advance:** mean daily net result at ask-in / bid-out with full-quantity depth where recorded. Secondary: share of green days, median day, worst day, result without the best three days, trade-level net winning share.
4. **Length.** Replay daily standard deviation is about Rs 86,000 with heavy right skew. To tell a true mean of Rs 20,000 a day from zero at 5 % one-sided with 80 % power needs about (2.49 x 86,000 / 20,000)^2 = 115 sessions; a true mean of Rs 40,000 needs about 29. For a paired comparison of two policies that take the same trades on most days (35 of 41 ties in Doc 150) the informative days are the few that differ: expect to need well over 100 sessions to see anything. The 15-20 sessions the owner planned for the frozen account on 17 Dec is enough to detect only a very large effect, and that freeze was broken on 21 Dec when the launcher changed the lead policy.
5. **Stopping rule.** Fixed horizon (say 60 sessions) with one pre-planned interim look at 30 using an O'Brien-Fleming style boundary (stop early for benefit only beyond about z = 2.8; stop for harm on a pre-set drawdown the owner chooses). No peeking-and-tweaking: each unplanned look with a rule change is a new hypothesis on the same days.
6. **Report** the sign test on days and a bootstrap interval on the mean, the result without the top three days, and the full list of days. Report the live count first, the replay second.
7. **For the display specifically:** the protocol in section 6, run on the same frozen period.

---

### 9. Claim ledger: Doc 162 section 12 (and the Doc 152 statements it rests on)

| # | Claim | Verdict | Confidence | Evidence |
|---|---|---|---|---|
| 1 | The three numbers (Advanced Entry counts, held estimate, LIVE evidence) estimate different quantities | VERIFIED | High | Code paths and labels, section 2 |
| 2 | Held estimate and LIVE evidence are display only | VERIFIED | High | Only `engine_main.py:1426, 2773-2778, 2883` and `tradecard/__init__.py:129` consume `summit_odds` |
| 3 | Reference table ends 18 Dec: 152 net wins, 237 trades, 41 dates | VERIFIED | High | `summit_odds.json:10-13`; my rebuild from `trades.csv` |
| 4 | First minute shows (w + 20 x 152/237)/(n + 20) | VERIFIED | High | `summit_odds.py:30-31, 59, 66-67` |
| 5 | 60-1,800 s: regularised logistic with source, expiry, log minutes, gain, time x gain | VERIFIED | High | `summit_odds.py:14-17`; coefficients reproduced exactly |
| 6 | Gain clipped to -12 %..+20 % | VERIFIED | High | `summit_odds.py:16` |
| 7 | "It stops extrapolating after 30 minutes" | VERIFIED | High | `summit_odds.py:68-69` |
| 8 | Invalid quotes suppress the estimate | VERIFIED | High | `summit_odds.py:70-76` (key match, finite, 0 < bid <= ask, age <= 5 s) |
| 9 | Target is positive net P&L at eventual close; not +20 %, not runner size, not liquidity | VERIFIED | High | `fit.py:51` |
| 10 | "The training labels predate Advanced Entry" | VERIFIED WITH LIMITATIONS | High | True but understated: the labels are a replay of a policy never traded live; live winning share 42 % against 64.6 % in the labels on the same days (F1) |
| 11 | All eligible: 167 trades, 3,857 marks, 0.23220 flat, 0.14006 | VERIFIED | High | Recomputed 0.232199 / 0.140063 |
| 12 | Paired: 158 trades, 3,520 marks, 0.14492 against 0.14260 | VERIFIED WITH LIMITATIONS | High | Reproduced. Per reading the order reverses (0.14624 old, 0.15131 new) (F5). The stored `old` column cannot be regenerated exactly today (input file rewritten 21 Dec 16:36) |
| 13 | At 60 s: 157 trades, 0.21034 against 0.22283, new worse | VERIFIED | High | Reproduced; cause identified (section 3.3) |
| 14 | "I averaged within each trade, then across trades" | VERIFIED | High | `fit.py:79-83` |
| 15 | "The paired improvement is small"; 90 % interval -0.01447 to +0.00866 | VERIFIED | High | -0.01404 to +0.00886 with my seed; includes zero |
| 16 | "Repeated marks are dependent" | VERIFIED | High | Handled by per-trade averaging and day resampling |
| 17 | Implied: the 0.140 against 0.232 shows the model is informative | MISLEADING by omission | High | A two-parameter gain-only model gets 0.13779; a two-bin sign rule gets 0.15236 (F2). The model's other terms add nothing |
| 18 | Doc 152: "The fitted price slopes are nonnegative" (as a design safeguard) | VERIFIED WITH LIMITATIONS | High | True; the bound never binds |
| 19 | Doc 152: Breakout 15 of 24 shows 63.2 %; ten of ten shows about 76 % | VERIFIED | High | 63.2, 76.1 |
| 20 | Doc 152: 40-60 band said 50.4, happened 41.3; 60-80 said 70.9, happened 66.6 | VERIFIED | High | `summit_odds.json:78-86`; my deciles agree |
| 21 | Doc 152: "The advantage over the old estimator is inconclusive" | VERIFIED | High | And it cannot be made conclusive with any feasible sample (section 6) |
| 22 | Is the display calibrated enough to guide a trader? (Doc 162 does not claim it; the UI implies it by showing a point %) | INSUFFICIENT EVIDENCE above 80 % transfer to live; NOT calibrated below 20 % and in the first five minutes on its own replay data | Medium-High | Sections 3.3, 4.2, 5 |
| 23 | Transfer of the estimate to the Advanced Entry live account | UNVERIFIABLE WITHOUT A FUTURE TEST | High | Three live trades on 21 Dec |

---

### 10. Attempt to disprove my own strongest findings

1. **F2 (gain-only is as good).** Could it be a per-trade weighting artefact? Per reading: gain-only 0.14615, deployed 0.14834, same direction. From 5 minutes on: 0.10907 against 0.11053. By source: gain-only is at least as good for four of five sources (not Breakout, 0.1286 against 0.1265; and not Filler, where nine straight winners reward any upward shift). The interval on the difference includes zero, so the exact claim is "no demonstrable benefit from the extra eight parameters", not "the simple model is better". **Survives in that form.**
2. **F3 (low end over-confident).** Only 19 walk-forward trades sit in the lowest decile and the interval's lower end is +1.7 points, so that alone is thin. But the full ledger agrees (23 trades ever at -12 % or worse, 9 net winners; 36 at -10 % or worse, 11 winners), and so does the earlier table's own proof (`win_chance.json`: 90 trades ever at 25 in 100 or lower, 20 won). "Ever touched" inflates relative to a per-reading rate, yet the per-reading rate is higher still (56 % of readings below -12 % belong to winners, because a few recovering trades sat there for a long time). One of the six low-decile winners made Rs 77,060. **Survives; magnitude uncertain (somewhere between 1 in 5 and 2 in 5 against a displayed 4-8 %).**
3. **F4 (60-second step).** Is the drop real information? At zero gain the data say about 60 %, the model says 49-52 %. Walk-forward at 60 s: said 56.4 %, happened 63.9 % on 166 trades. The earlier display has the same low bias at 60 s (55.4 % against 61.8 %), so the bias alone does not explain why the new one is worse; the over-steep slope does (0.68 against 1.4). **Survives.**
4. **F1 (transfer gap).** The live account ran different rules for most of the window, so the 42 % is not a like-for-like test of this policy. From 16 Dec, when Summit rules were live: 4 gross winners of 11 live on 16-18 Dec against 6 net winners of 12 in the replay on the same three days (5 of 14 live including 21 Dec); far too few to separate. The finding therefore stands as "the display's base rate has never been observed live and the only live evidence is much lower", not as "the true live rate for this policy is 42 %". **Survives in that form.**

---

### 11. What ChatGPT did well here

- The pipeline is exactly reproducible: I regenerated every coefficient and every walk-forward probability from the saved inputs.
- The walk-forward is clean (by date, expanding, no same-day or same-trade leakage), scored per trade, with whole-day resampling.
- It reported the unfavourable results itself: the inconclusive paired difference, the worse 60-second score, the 40-60 band running 9 points high, the entry reference adding nothing. The UI even prints "The previous model did better at 60 seconds".
- It withholds the estimate on stale or crossed quotes, wrong contract, blackout and beyond 30 minutes, and never substitutes a last trade for a bid.
- It shrinks the thin Filler record instead of showing 100 %.
- It keeps the module out of every order path.

### 12. What it did inadequately or missed

- Did not test the obvious baseline (current gain alone), so a ten-parameter model is presented where two parameters do the same job.
- Chose a per-trade weighting that makes early readings biased low, and left a visible step at second 60 that the UI then reports as a change in percentage points.
- Did not look at the bottom of the scale, where a trader is most likely to be misled.
- Reported the comparison with the earlier display only in the weighting that favours the new one.
- Did not quantify the replay-to-live gap, although the live journals were available to do it.
- Left the trade-card dial saying "no counted record yet" in the live profile (cosmetic).

### 13. What I could not verify

- What the display actually showed second by second on 21 Dec (I did not find a saved stream of displayed values; three trades would not be evidence anyway).
- Whether the model form or bounds were tried in several versions before the one saved (no record either way).
- The exact `old` column of `walk_forward.csv` (its input file has since been rewritten).
- Forecast Lab pT and side-now calibration (outside what I re-checked; earlier project notes cover them).
- Any claim about live calibration of the held estimate: unverifiable without a future test.

### References (from memory, not re-fetched)

Brier (1950) Monthly Weather Review; Murphy (1973) J. Applied Meteorology (reliability-resolution-uncertainty); Gneiting & Raftery (2007) JASA (proper scoring rules); Broecker & Smith (2007) Weather and Forecasting (reliability diagrams and resampled bands); Zadrozny & Elkan (2002) KDD (isotonic calibration); Niculescu-Mizil & Caruana (2005) ICML; Kull, Silva Filho & Flach (2017) AISTATS (beta calibration); Vovk & Petej (2014) UAI (Venn-Abers); Van Calster et al. (2016, 2019) (calibration hierarchy, calibration slope); Peduzzi et al. (1996) J. Clin. Epidemiol.; Riley et al. (2019-2020) Stat. Med. / BMJ (sample size for prediction models); Singer & Willett (1993) J. Educational Statistics (discrete-time hazards); Fine & Gray (1999) JASA (competing risks); Cox & Miller (1965) (two-barrier hitting probabilities); White (2000) Econometrica (Reality Check); Hansen (2005) JBES (SPA); Bailey & Lopez de Prado (2014) J. Portfolio Management (deflated Sharpe ratio); Bailey, Borwein, Lopez de Prado & Zhu (2017) J. Computational Finance (probability of backtest overfitting); Harvey, Liu & Zhu (2016) Review of Financial Studies; O'Brien & Fleming (1979) Biometrics.


---

# Appendix A07: AVWAP, Nifty 50 participation, support and resistance

## A07 | AVWAP, Nifty-50 constituents, support and resistance

Agent 7 of the Document 162 audit. Read-only. Nothing in `D:\ApexOptions` was changed and no project code was run. My own scratch scripts (in this folder) are `a07_reg.py`, `a07_fall.py`, `a07_fall2.py`, `a07_swings.py`, `a07_sr.py`, `a07_tape.py`. They read saved JSON/JSONL and re-implement formulas; they import nothing from the project.

### 0. Verdict in one page

1. **None of the three factors has ever run in a live session.** Every file that computes them was last written between 19:53 and 22:25 on 21 Dec, after the close. The feed that ran that day started at 08:47 (`data/logs/feed.log` line 2390). There is no `apex/static/live/nifty_breadth.json`, no `data/learning/observer_close_*.json`, and the last `side_watch.json` of the day (15:30) has no `samples` block. So "all 50 names resolved, subscribed, fresh and contributing" is supported only by a synthetic test with dummy login. Doc 162 says this itself (section 14, last note). Verdict for all three: **IMPLEMENTED BUT UNVALIDATED**.
2. **No outcome test exists for any of the three.** Docs 157 to 161 state it plainly ("No profitability comparison was run", "weights and scales are design choices"). Worse, the core of the AVWAP factor (option price against its previous-session AVWAP, 15-minute candle wholly below) is the Side Watch reading that the project already tested on 38 recorded days and found **did not separate winners from losers** (`apex/engine/sidewatch.py:22-24`, shown on the panel at `apex/static/panels.js:641`). Doc 162 section 15 gives this reading 15 of 100 points and never mentions that result.
3. **As built, they cannot be validated later either.** The 50-stock candles are "transient dashboard data and do not extend historical engine tapes" (doc 158). The frozen entry score lives only in the browser tab's `sessionStorage`, 32 records (`insight-model.js:128,149`). No server-side record of any factor value is kept, so no dataset will accumulate to test them against trade results.
4. **All three are display only. Verified.** No engine module imports `breadth_live`, `dashboard_anchors`, `option_swings` or the `insight-*.js` logic. The engine imports only `dashboard_evidence.attach_quotes` (`engine_main.py:38, 2960`), which adds quote fields to the published state.
5. **The mathematics is mostly correct as arithmetic; the weakness is what the numbers mean.** The multi-session AVWAP algebra is right. The swing selection has no look-ahead. But the swing pivots are local wiggles (measured on 8 real sessions), the support/resistance "reactions" are produced by a random walk at about 79 per session (my simulation), and the stock score is 12.6 times more sensitive to the last minute than to the ten minutes before, so it is a last-minute index-momentum reading.

Defects by severity are in section 5. Claim ledger is section 6.

---

### 1. Factor A | AVWAP (15 points)

#### 1.1 Trace

| Stage | Where | What |
|---|---|---|
| Source | Shared quote table written by the live feed: `avg` (exchange average traded price, raw field 11), `ttq` (cumulative quantity, field 14), `ltp`, `ltt`, `recv_ns` (`feed_core.py:208`) | 84 options + Nifty future already subscribed. No new subscription. |
| Reader | `dashboard_anchors.Anchors.sample` (`:240-277`), inside the idle-priority child process started by `feed_breeze.py:685-699` -> `breadth_live.launch` (`:172-204`) | One pass per second (`breadth_live.py:270-271`), row sequence numbers compared before/after, unstable rows skipped (`:259-262`). |
| Session lines | `Anchors.view` (`:199-238`), `blend` (`:46-49`) | today = ATP; previous = (A1Q1 + A0Q0)/(Q1+Q0); second = three legs. Prior legs from `fall_levels.json` nightly (`option_closes`, `:52-61`) or an `observer_close_<day>.json` snapshot. |
| Futures prior legs | `Anchors.__init__` (`:175-194`) | Snapshot if saved, else 375 one-minute bars of (H+L+C)/3 x volume from `data/paper/avwap_<day>.jsonl` (`average`, `:85-94`). Skipped when the monthly expiry differs (`:184`). |
| Option swings | `option_swings.py` `_Contract.observe` (`:98-123`), `ranked` (`:16-49`) | 45 one-minute bars per contract of sampled LTP high/low plus cumulative turnover = ATP x qty. |
| Futures swings | `dashboard_anchors.swings` (`:101-126`) | Up to 90 contiguous bars from the engine's minute journal. |
| 15/5/1 sequence | `_Contract.timing` (`:64-96`) | Clock-aligned 15-minute, 5-minute and 1-minute windows of per-second gaps to the moving previous-session line. |
| Transport | Child writes `apex/static/live/nifty_breadth.json` once a second (`breadth_live.py:264-267`); gateway serves it read-only (`gateway.py:275,285,294`); browser polls every 1 s (`panels.js:645-651`). |
| Score | `insight-levels.js` `basket` (`:299-411`), `exposure` (`:277-297`) | See 1.3. |
| Points | `insight-model.js` `weight` (`:14-26`) | points = 15 x quality x value/100 = signed net. |

#### 1.2 Properties

| Property | Finding |
|---|---|
| Universe | Nifty future + CE and PE at ATM, ITM1, ITM2, OTM1 (`insight-levels.js:339-341`: steps 0,1,2,-1 x 50). Verified: eight options. |
| Frequency | Table read 1 Hz; file 1 Hz; browser poll 1 Hz; engine state 2 Hz. |
| Freshness | Report <= 3.5 s older than engine publication, not newer (`:302-303`); price mark <= 5 s (`:313`); futures quote and trade age <= 5 s (`:329`); same reconnect count (`:302`). |
| Lookback | Options 45 minutes, futures 90, session lines up to three sessions. |
| Missing data | A missing leg makes `blend` return None (`dashboard_anchors.py:47-48`). A missing family earns neither points nor coverage (`exposure` capacity, `:296`). Correct and conservative. Example found in the data: `avwap_2026-12-16.jsonl` has 374 bars, so that day cannot be a futures prior leg by the HLC3 route and the two following sessions lose that line. Correctly withheld. |
| Direction | Call: calls and futures above a line support, puts above oppose. Put: all signs reversed (`:320,330`). |
| While held | `fit(s.pos.strike)` (`:410`). The eight contracts are still defined by the current ATM, not by the held strike. A held strike outside the eight gets "confirmation unavailable" but the factor's points keep coming from the other contracts. So a held position's AVWAP points can change only because ATM rolled. |
| ATM change | The eight are recomputed every frame from `s.atm`. Each contract keeps its own track in the observer, so history survives for contracts that stay subscribed. If spot oscillates across a strike boundary the scored set alternates (6 of 8 common). |
| Reconnect | `OptionSwings.update` clears every track when `(expiry, generation)` changes (`option_swings.py:144-145`). After a reconnect: 5 minutes to the first swing, 21 to the first sequence. Session lines return at once. |
| Trading influence | None. Verified. |

#### 1.3 Exact formula

For one instrument with price `px`, session lines `[today, D-1, D-2]`, swing lines `[high, low]`:

- Round every line and the price to a 0.05 grid. Skip a line whose tick was already used on this instrument (session family first).
- For each remaining line: gap = tick(px) - tick(line). If |gap| > 1 tick the line votes sign(gap). Otherwise 0.
- family value = sign x scale x (sum of votes / lines counted). scale = 0.5 per option family, 1.5 per futures family.
- Sequence per moneyness pair: +1, 0 or -1 (`path`, `:337-338`), counted as 1 covered point whenever both legs have timing data, even when the result is 0 (`:354`).
- value = 100 x net / covered; quality = covered / 15. So points = net. Maximum 8 + 4 + 3 = 15. Verified against doc 160's table.

#### 1.4 Is "average price x cumulative quantity" a correct anchored VWAP?

**Across sessions: yes, the algebra is correct.** The exchange ATP of a session is that session's turnover divided by its volume. So A x Q is the session turnover (to rounding), and (A2Q2 + A1Q1 + A0Q0)/(Q2+Q1+Q0) is the true volume-weighted price since the open two sessions back. I checked the stored inputs: for the 22 Dec expiry, `fall_levels.json` holds 25,500 CE 245.60 on 18 Dec and 135.79 on 21 Dec, 25,700 PE 109.02 and 144.75, 58 contracts for 21 Dec and 50 for 18 Dec. These match doc 158. **VERIFIED.**

Limits that are real:
- It anchors at the session's first trade, not the 09:15 candle. Disclosed.
- The previous-day leg must be the final ATP and final quantity. The nightly figure is the last valid sample (`research/conductor/fall_levels.py:77`). The optional close snapshot is taken in the last 35 seconds (`dashboard_anchors.py:226`) and "can precede the last trade". Small error. Disclosed.
- Futures prior legs by HLC3 stop at 15:30 while futures trade to 15:45 since 7 Dec. Disclosed.

**Mid-session (swing) anchors: correct algebra, but with a rounding problem that is not disclosed with its size.** The line is (A_now x Q_now - A_p x Q_p)/(Q_now - Q_p) (`option_swings.py:43-48`). The raw feed carries ATP to two decimals at most (my check of 54,608 packets in the 21 Dec tape: 42,681 with two decimals, the rest fewer). Each ATP is therefore uncertain by up to 0.005, and that uncertainty is multiplied by the whole day's quantity and divided by only the quantity since the pivot:

    worst error = 0.005 x (Q_now + Q_p) / (Q_now - Q_p)

Worked example with the 21 Dec scale (25,600 CE traded 669.9 million units that day):

| Time of day | Q_now | Units since a pivot 4 minutes old | Worst error | Typical (one sd) |
|---|---:|---:|---:|---:|
| 09:48 (tape: one option already at 71 m) | 71 m | 8.6 m | Rs 0.08 | Rs 0.03 |
| Early afternoon | 500 m | 4.8 m | Rs 1.04 | Rs 0.43 |
| Same pivot 40 minutes later | 550 m | 50 m | Rs 0.10 | Rs 0.04 |

The score treats a gap of more than Rs 0.05 as directional (`exposure`, `:287-288`). So in the afternoon a freshly confirmed swing line on a busy contract carries noise 4 to 20 times the band that decides its vote. The code checks only `turnover > 0` and does not check that the line lies inside the traded range since the pivot. Severity MEDIUM (display correctness), economic effect nil while display only. Smallest correction: withhold a swing line until (Q_now - Q_p)/Q_now exceeds a floor, or widen the neutral band to the computed error.

**Error from minute sampling.** Pivot location uses the high and low of 60 one-second LTP snapshots, so a wick shorter than a second is missed. The line itself does not depend on the sampled prices (it uses exchange turnover), so sampling error affects which minute is chosen, not the level, beyond the rounding above. For futures the line is HLC3 x volume per bar. On 21 Dec's bars a four-bar window gave HLC3 25,656.29 against close-weighted 25,656.45 and high/low bounds 25,660.29/25,652.11 (`a07_swings.py`). So the young futures swing line is good to about +-1 point, against a neutral band of 0.05 point: the futures comparison is in effect a pure sign test.

#### 1.5 Swing selection: look-ahead and significance

**No look-ahead. VERIFIED.** A pivot at index i needs bars i+1 and i+2 complete (`range(2, n-2)`, `option_swings.py:28`; `range(start+2, end-2)`, `dashboard_anchors.py:115`). `known` = pivot minute + 3. The browser rejects a pivot whose `known` is later than the data clock (`insight-levels.js:419, 463`). A 10:00 pivot is first usable at 10:03, as claimed.

**But the pivots are not significant swings.** The rule ranks candidates; it has no minimum. `if strength > rank` starts from zero (`option_swings.py:27,37`), so any strict five-bar local extreme qualifies, by as little as one tick. I applied my re-implementation of the futures rule to the eight saved sessions 10 to 21 Dec:

| Day | Minutes with a "swing high" / "swing low" (of 371) | Times the chosen pivot changed, high / low | Median margin over neighbours, high / low (points) | Median 1-minute range |
|---|---|---|---|---|
| 10 Dec | 371 / 368 | 23 / 20 | 3.90 / 3.20 | 7.2 |
| 11 Dec | 367 / 364 | 28 / 25 | 3.00 / 1.60 | 8.8 |
| 14 Dec | 365 / 368 | 20 / 28 | 1.40 / 3.40 | 7.8 |
| 15 Dec | 371 / 361 | 17 / 22 | 3.00 / 2.95 | 7.9 |
| 16 Dec | 357 / 362 | 30 / 29 | 3.90 / 1.75 | 7.9 |
| 17 Dec | 370 / 368 | 26 / 20 | 3.90 / 2.25 | 8.2 |
| 18 Dec | 360 / 370 | 25 / 24 | 0.90 / 1.90 | 7.2 |
| 21 Dec | 370 / 371 | 25 / 18 | 2.55 / 3.50 | 6.0 |

Reading: a "swing" exists 96 to 100 % of the time, it is replaced every 13 to 20 minutes, and the chosen one clears its neighbours by less than half of an ordinary one-minute range. On 18 Dec two thirds of the chosen highs cleared by under 2 points. This is the best of the noise, not a swing a chart reader would mark. The line also repaints: the line shown at 11:00 may come from a different pivot than the one at 10:45. That is not look-ahead, but the phrase "prominence against typical range" in doc 162 overstates it.

#### 1.6 Does the data prove a whole 15-minute candle stayed below?

No, and doc 162 says so. `below()` (`option_swings.py:81-82`) requires that the largest of 900 per-second gaps (LTP at the sampling instant minus the moving line at that instant) is negative, and that the highest sampled LTP is under the ending line. It is 900 snapshots, not the exchange candle high. A print above the line that lasts under a second is invisible. The UI wording "full 15m sample" is honest. **VERIFIED WITH LIMITATIONS.**

Two things the documents do not say:
- The sequence is tied to clock-aligned bars (15-minute bars from 09:15, 5-minute bars on the 5s). The same market path shifted by two minutes can pass or fail.
- A completed sequence is visible for at most five minutes (until the next 5-minute bar is evaluated, `five = (end-1)//5*5`). So the 4 sequence points will be zero at almost every trigger, while still counting as 4 covered points. They mostly raise coverage, not direction.

#### 1.7 Conflicts and double counting

- Calls against puts: handled by sign reversal, and both sides are kept for the conflict measure (`record`, `:333-336`). When theta pulls both calls and puts under their multi-session lines (normal the day before expiry) the option votes cancel and futures decide. Sound.
- Options against futures: `disagree` (`:365`) forces "pending", which blocks a strong grade. Sound.
- Double counting: an option premium is a function of the future, time and IV. "Call above its AVWAP and put below its AVWAP" is, to first order, "future above its own VWAP path". So the 8 option points largely repeat the 3 futures points inside the same factor, and repeat the stock factor and the futures part of support/resistance. Doc 160 admits "no claim of nine statistically independent predictions". The budget caps the arithmetic, not the economics.

#### 1.8 Fragility found in the code (not in the documents)

**F-A1 (MEDIUM). One late second wipes every option history.** `OptionSwings.update` clears all tracks if the new slot is not the previous one or the next (`option_swings.py:144-145`). The loop targets second + 0.8 (`breadth_live.py:270`). If one iteration starts more than about 0.2 s late, the slot jumps by two and all eight contracts lose up to 45 minutes of bars and the 15/5/1 windows. The process runs at Windows idle priority (`breadth_live.py:186`), which is the class that waits whenever the engine, gateway, browser or Forecast Lab want the processor. The engine itself logged 456 steps over 300 ms on 21 Dec (doc 162 section 14). An exception in `sample` pauses 10 s (`:262`), same result. The synthetic test reported wake delays of 2 to 4 ms at p95; nobody has measured this in a session. Minimal example: samples at 10:00:00.8, 10:00:01.8, 10:00:03.05 -> third call sees slot 3 after slot 1 -> `tracks.clear()`.

**F-A2 (LOW to MEDIUM). A contract that does not trade for 5 seconds loses its history.** `observations` only passes a sample when the last trade is at most 5 s old (`dashboard_anchors.py:147`); `update` keeps only the contracts sampled this second (`option_swings.py:167`) and restarts a contract only at second 0 (`:157-158`). On busy days near expiry this never bites. On quieter days it will: on 2 Dec the 25,550 CE traded 105,560 units in the whole session (about 4 lots a minute). So swing and sequence coverage depends on liquidity and will be thinnest for ITM2 early in the week.

#### 1.9 Counterexamples (invented inputs)

1. **Trend already spent.** 11:40, Nifty has fallen 150 points since 09:20 and is flat for 40 minutes. All four puts trade above today's, D-1 and D-2 lines and above both swing lines; all four calls below; future below its three lines. For a put: options +8, futures +3, sequences 0 -> **+11 of 15**, the factor's practical maximum, at the moment the move is over and put premium is decaying. The factor describes where price has been.
2. **Afternoon rounding.** 13:30, 25,600 CE, Q_now = 500,000,000, pivot confirmed three minutes ago with 4,800,000 units since. True swing AVWAP 61.40, price 61.60. Reported line can be anywhere from 60.36 to 62.44. The vote for "above the swing line" (+0.25) can come out as -0.25 with nothing wrong in the market.
3. **Clock alignment.** The put spends 09:17 to 09:32 wholly under its line, then pokes above for two seconds at 09:33. The aligned bar 09:15-09:30 passes and 09:30-09:45 fails, so "latest" is false at 09:45 and the sequence is void. Shift the poke to 09:29 and the first bar fails instead. Same market, different answer.

#### 1.10 Supported by data or assumed

Supported: the algebra; stored prior-session inputs; no look-ahead; the count of eight contracts. Assumed: that option AVWAP location carries information; the 0.5/0.5/1/3 split; the 0.05 band; the 45/90-minute windows; that the sequence means anything. Tested against outcomes: only the older Side Watch form, and it failed (38 days; refused trades lost 25 of 85, allowed 26 of 101). The owner's 5 Dec studies also found AVWAP alignment did not cut losers.

---

### 2. Factor B | Nifty stocks (20 points)

#### 2.1 Trace

| Stage | Where | What |
|---|---|---|
| Weights | `apex/rules/nifty50_20261125.csv` (file written 21 Dec 20:50) | 50 rows, 50 ISINs, weights sum to 100.00 (my sum), banks 31.22. `roster()` enforces this (`breadth_live.py:24-32`). |
| Identity | `resolve()` (`:35-63`) against the broker's NSE master, EQ series, ISIN must match, ambiguous names rejected | Cannot be checked without the master and a login. |
| Subscription | `listen()` (`:131-169`): second socket to `breezeapi.icicidirect.com`, path `ohlcvstream`, `join` of 50 rooms `4.1!<token>`, event `1SEC` | I compared this with the installed SDK (`breeze_connect.py:75,112-131,485`; `config.py:16,247-258`). URL, path, auth fields, join and the comma layout all match. **Protocol VERIFIED against the SDK; delivery UNVERIFIED.** |
| Acceptance | `Basket.receive` (`:82-106`) | Today, 09:15 to 15:30, 0 <= age <= 5 s, positive close and volume, newer than the last for that name. |
| Transport | Same once-a-second JSON file as the anchors. |
| Score | `insight-stocks.js` `universe` (`:31-55`), `snapshot` (`:57-89`), `stocks` (`:145-213`) | See 2.3. |

#### 2.2 Properties

| Property | Finding |
|---|---|
| Universe | 50 names, dated weights. Fallback per name to the engine's own cash quote with the same dated weight (only 23 names exist there). If the whole report is absent, falls back to the engine's 14 weighted names (61.36 %). |
| Freshness | Report <= 3.5 s, price <= 5 s (`:40,47,7`). |
| Lookback | 15 minutes, one frame per second in a 905-slot ring (`:13`). Lives in the browser tab only: a new tab or reload starts from nothing, one minute to the first score, 15 minutes to full coverage. |
| Missing data | Missing weight stays unallocated (quality = covered/100). Correct. |
| Direction | Returns multiplied by +1 for a call, -1 for a put (`:164`). |
| While held | Same calculation, side fixed by the position. |
| ATM change | No effect. |
| Reconnect / gap | Ring reset when mode, day, reconnect count or blackout count changes (`:152-153`). A return never spans a change of price source or socket generation (`:96,190`). |
| Trading influence | None. |

#### 2.3 Formula and what it implies

For each stock i with weight w_i (percent) and call/put sign d:

    s_i = 0.60 x clip(d x r1_i / 0.10 %) + 0.25 x clip(d x r4_i / 0.20 %) + 0.15 x clip(d x r10_i / 0.316 %)
    points = 20 x sum(w_i x s_i) / 100

r1 = last minute, r4 = the four minutes before, r10 = the ten before that. Clips at +-1. Verified at `:185-199`. The windows are disjoint, as claimed. The caps scale with the square root of time (0.10 x sqrt 4 = 0.20, 0.10 x sqrt 10 = 0.316), which is a coherent choice: each cap is the same number of "typical moves" wide.

Derived consequences:

- **Sensitivity per Nifty point (uniform move, index near 25,600):** last minute 12 points per 0.10 % = 0.47 score points per Nifty point; preceding four minutes 0.098; preceding ten 0.037. Ratio 12.6 : 2.6 : 1. The factor is a last-minute reading with a faint memory.
- **Saturation:** 21 Dec futures one-minute changes had a standard deviation of 6.5 points = 0.025 % (`a07_swings.py`). Single stocks are noisier, roughly 0.04 to 0.08 % a minute. So the 0.10 % cap sits at about 1.5 to 2.5 single-stock standard deviations: most minutes are in the linear part, strong minutes are clipped.
- **It measures breadth, not index contribution.** Because each name is clipped separately, the same index move scores very differently depending on how it is spread (counterexamples below). That is a legitimate design, but the panel prints "bp" contributions beside it and a reader will take the score for index push.
- **Correlated heavyweights are not exaggerated.** Each name's weight is counted once; five banks moving together spend at most their 31.22 % of the budget. The clip in fact understates a concentrated bank move.
- **Double counting with futures: yes, by construction.** The weighted sum of constituent returns is the index return, and the future tracks the index within seconds. The same last-minute move also lifts the future above its AVWAP lines (factor A), moves the eight premiums (A and C), and makes bids follow (order flow). Doc 161 says the factors are "economically related". There is no measurement of how much new information the stock factor adds once futures are known.

#### 2.4 Are all 50 names really participating?

- In **trading decisions: no.** Advanced Entry and Pressure use `summit_policy.Peers` (`summit_policy.py:69-119`): Bank Nifty futures mid, Fin Nifty spot, and the engine's domino basket (`domino.eq_ids`, weights `wn > 0`). I listed that basket from `data/instruments.json`: 14 names, weights summing to 61.36 (HDFCBANK 10.38, ICICIBANK 9.05, RELIANCE 7.58, BHARTIARTL 5.10, LT 4.20, SBIN 3.79, AXISBANK 3.37, INFY 3.35, KOTAKBANK 2.93, M&M 2.52, TCS 2.52, ITC 2.52, BAJFINANCE 2.20, HINDUNILVR 1.85). On the 25 Nov weights the same 14 are 63.20 %. The 70 % rule is 70 % of that basket's weight being fresh at both ends of the minute (`:105-113`; `summit_entry.py:223-225`), about 43 % of the index. Doc 162's "important boundary" paragraph is **VERIFIED**.
- In the **dashboard: only in a synthetic test.** See section 0, point 1.

Is the engine ignoring information the dashboard has? In a narrow sense yes: 36 names and about 37 % of index weight never reach a decision. In practice the missing names are the small ones and the basket return would change little. The larger issue in the peer rule is different and outside my scope to settle: the three peers are close to one factor. Five banks are 29.52 of the basket's 61.36 (48 %), Bank Nifty is all banks, and Fin Nifty is mostly the same banks. And a peer "votes" on the sign of its one-minute return with no minimum size (`supports`, `:117-119`), so a return of +0.0001 % is a vote. I flag this for the agent covering Advanced Entry. MEDIUM, modelling.

#### 2.5 Weights file

- Date 25 Nov, 26 days old on 21 Dec. Drift over a month is a few hundredths of a percent per name. LOW.
- Identity against the current index: I cannot verify 2026 membership from inside the repository. The file's sources are named in doc 158. UNVERIFIABLE here.
- **The check that the basket is current is a fixed string.** `VERIFIED = "2026-12-21"` is a constant (`breadth_live.py:19`), and the browser demands exactly `asof === '2026-11-25'` and `verified === '2026-12-21'` (`insight-stocks.js:35`). Two consequences. (a) The basket never expires: after the next index change the code will keep accepting the November list for ever. (b) Anyone who refreshes the CSV and the Python constants without editing the JavaScript will silently drop the dashboard to the 14-name fallback. LOW to MEDIUM, maintainability.

#### 2.6 Connection and entitlement risk

- The child reuses the day's session token over a private pipe; nothing is written to disk, arguments or environment (`:172-204`). Good practice.
- Whether the broker allows a second concurrent socket with 50 one-second rooms alongside the 143-stream tick socket, and whether it counts against any allowance, is unknown. **UNVERIFIABLE WITHOUT A FUTURE TEST.** If it disturbs the primary feed the kill switch is `APEX_NIFTY50=0` (`:176`).
- **Clock-skew sensitivity (MEDIUM).** A candle is rejected unless `0 <= now - t <= 5` using the PC clock and the broker's stamp (`:95`). There is no tolerance below zero. If the PC clock is slow by more than the candle's delivery delay, or fast by more than about 4 s, every candle is refused and the panel shows 0/50 with status "Waiting for cash candles". The anchors reader allows -2 s for the same kind of comparison (`dashboard_anchors.py:139`); this one does not. Nobody has seen what stamp the broker puts on a one-second candle (start or end of the second) or how late it arrives.
- The loop reconnects with back-off 2 to 60 s and breaks after 35 s of silence in market hours (`:158`). Reasonable.

#### 2.7 Counterexamples (invented inputs)

1. **Two banks carry the index.** Last minute: HDFCBANK +0.30 %, ICICIBANK +0.30 % (20.72 % weight), the other 48 names -0.02 % each. Index change about +0.046 % (roughly +12 points, a large minute). Score for a call: support 0.6 x 20.72 = 12.43, opposition 0.6 x 79.28 x 0.2 = 9.51, points = 20 x 2.92/100 = **+0.58 of 12**. Panel text would read "2 support and 48 oppose". The index rose 12 points and the factor is nearly neutral.
2. **Same index move, nine times the score.** All 50 names +0.10 % in a minute: index +0.10 %, score **+12.0**. HDFCBANK alone +1.0 %, others flat: index +0.109 %, score 20 x 0.6 x 10.87/100 = **+1.30**.
3. **The top of a spike.** Nifty jumps 26 points in 60 seconds on all names, then stalls. Score for a call is +12 (the one-minute maximum) at the instant the ask is highest and IV has popped. The factor rewards chasing; nothing in docs 157 to 161 tests whether the next three minutes continue.

#### 2.8 Supported or assumed

Supported: weights sum, 50 unique ISINs, formula as described, coverage arithmetic (12 of 20 after one minute; 7.36 for the 61.36 % fallback), protocol match with the SDK. Assumed: the 60/25/15 split, the caps, that breadth predicts option premium. Not tested against outcomes. Earlier independent work in this repository found the existing heavyweight fields did not separate winners at the trigger (`docs/research/13nov/R08_heavyweights_weighted.md`).

---

### 3. Factor C | Dynamic support and resistance (15 points)

#### 3.1 Trace

| Stage | Where |
|---|---|
| Futures price | `s.fut_ltp` from the engine state, once per whole second (`insight-levels.js:221-222, 116`) |
| Option prices | Observer `marks` (LTP with trade time <= 5 s) for the eight contracts (`:245-260`) |
| Zones and reactions | `observe` (`:109-204`), kept in browser memory per instrument |
| Score | `structure` (`:206-271`), `account` (`:211-219`) |
| Points | 15 x quality x value/100 = 15 x (pos - neg)/100 |

#### 3.2 How a zone lives (verified line by line)

- **Width w.** Futures: `sigma15/2` clipped to 1.5 to 6 points, else 3. Options: 0.4 % of premium clipped to Rs 0.15 to 3 (`:119-120`). For a Rs 100 option, w = Rs 0.40.
- **Created** from: session high, session low, previous close (futures only); the round number below and above (100 for futures, Rs 5 under Rs 100, Rs 10 above); a swing from five closed 15-second buckets each with at least 10 observed seconds, where the middle bucket is the extreme, beats the outer buckets by more than w, and price is now at least 2.5 w away (`:153-175`).
- **Merged** when within 2 w of an existing zone (`:123`).
- **Armed** when price is at least 2.5 w away. **Touched** when it comes back within w. **Reaction recorded** if it then leaves by 2.5 w on the same side within 90 s (`:135-152`). A pivot alone earns nothing. Claim verified.
- **Weakened** by age (exp(-age/900)) and distance (1/(1 + distance/6w)) (`:188-192`). Reactions older than 15 minutes dropped (`:137`); at most 8 kept (`:131`).
- **Invalidated** when price reaches 2 w through it after a touch (arm cleared) and, once price is 2.5 w on the other side, all its reactions are deleted (`:142-150`). Untested zones die after 15 minutes; 48 kept (`:182-183`).
- **Scored:** only the nearest zone on each side that has a reaction on that side (`:184-195`). Futures weight 0.6, each premium 0.05, each halved between support and resistance, scaled by min(1, 0.5 + 0.125 x (count-1)).

Maximum actually reachable: one tested futures side with 5+ reactions at distance zero is 15 x 0.3 = 4.5 points. The headline "9 points for futures" needs both sides tested, and then they offset each other. Doc 162's numbers are right; the practical ceiling is about half the budget.

#### 3.3 Properties

| Property | Finding |
|---|---|
| Frequency | 1 Hz. Lookback 15 minutes of reactions. |
| Lives where | Browser tab memory. A reload, a new tab, a reconnect, a blackout gap or more than 5 s without a frame erases every zone (`:110-115`). Nothing is rebuilt from history. So the factor is empty for some minutes after any of these, and two tabs opened at different times show different support and resistance. |
| Direction | Call: support below is positive, resistance above negative. Put: reversed. Put-premium support opposes a call (`:257`). |
| While held | Unchanged; side from the position. |
| ATM change | Option histories for contracts leaving the eight are deleted (`:262`). |
| Breakouts | **Not modelled.** When price passes a tested resistance the zone stops being resistance; because its reactions are "from below" it is not counted as support either; 2.5 w beyond, its reactions are deleted. There is no role reversal and no failed-breakout logic. The factor is at its most negative for a call just before a breakout and blank just after. |
| Trading influence | None. |

#### 3.4 Supply and demand, or a description of past wiggles?

I re-implemented the futures logic and fed it a driftless random walk with the 21 Dec per-second volatility (0.84 point), w = 3, 60 simulated sessions (`a07_sr.py`):

| Measure on pure noise | Result |
|---|---|
| Touches that became a "confirmed reaction" | 4,750 of 9,649 resolved = **49 %** |
| Confirmed reactions per session | **79** |
| Share of seconds with a "tested support" / "tested resistance" / both | 47 % / 46 % / 19 % |
| Futures points when present: median, 90th percentile, maximum | 0.56 / 1.18 / 3.01 (of 9) |
| Correlation of points with the next three-minute move | -0.008 (zero, as it must be) |

A random walk has no supply or demand, yet the rule finds a tested level on one side or the other most of the time. The reason is arithmetic: after a touch, price must travel about 1.5 to 3.5 w (4.5 to 10.5 points) in 90 seconds, and a 90-second move has a standard deviation near 8 points. So the "reaction" test cannot tell a defended level from ordinary movement. It is a **scored description of past wiggles**. That does not make it wrong on real data (real levels may add to this), but the rule gives no way to tell, and no test has been run.

The second finding from the same run is reassuring in an odd way: the factor is nearly inert. Its typical contribution is about half a point. Its main effect on the LIVE grade is through coverage (a tested side adds up to 4.5 covered points towards the 75 needed), not direction.

#### 3.5 Is "support on a premium" meaningful?

Not as a stationary level. Three reasons, each from the code or the data:
- **Scale.** For a Rs 100 option w = Rs 0.40, and a reaction is a Rs 1.00 move after a touch. At delta 0.5 that is 2 Nifty points. Every Rs 5 or Rs 10 round premium is "tested" continuously by noise.
- **Decay.** The day before expiry an at-the-money premium loses of the order of Rs 0.1 to 0.2 a minute, so Rs 1.5 to 3 in the 15 minutes a reaction is remembered: four to seven zone widths. A premium "support" at Rs 100 at 11:00 and at 11:15 corresponds to different index levels.
- **Echo.** A premium is a function of the future. Call-premium support and put-premium resistance are the same event as futures support, seen through delta. The eight premiums (6 points) mostly repeat the futures reading (9 points) with added noise. The rule against importing AVWAP or OI levels (verified, `:243-244`) prevents one kind of duplication, not this one.

#### 3.6 Counterexamples (invented inputs)

1. **Fourth push at resistance.** Futures have turned down from 25,650 three times in ten minutes and are at 25,648 again. Zone count 3 -> budget 0.225; strength about 60; for a call: value -60, quality 0.225, **-2.0 points**. Price breaks to 25,658: the zone is erased and the factor reads zero, at the moment a chart reader would call the breakout bullish.
2. **Noise as support.** A random walk (simulation above) shows "tested support" 47 % of the time. A put buyer reads "support 25,600, 2 reactions, strength 55" and a point against the put, with no market structure behind it.
3. **Two tabs.** Tab A open since 09:15 shows resistance 25,680 with 4 reactions. Tab B opened at 11:00 shows "Resistance needs an observed reaction". Same market, same second, different S/R points and different coverage, so possibly a different grade.

#### 3.7 Supported or assumed

Supported: every mechanical statement in doc 162 section 17 matches the code. Assumed: that a 2.5-width departure in 90 seconds indicates defence; all the constants; that premium levels mean anything. Not tested against outcomes. The owner's 13 Dec study found OI "walls held no better than round numbers" (`panels.js:394`), and the factor uses round numbers as candidates.

---

### 4. Trying to disprove my three strongest findings

| Finding | How I tried to break it | Result |
|---|---|---|
| No live run, no outcome test | Looked for any artefact a live run would leave: the breadth JSON, close snapshots, `samples` in Side Watch, observer lines in `feed.log`; compared file times with the session start. | Survives. Nothing found. The documents agree. |
| Core AVWAP reading already failed a 38-day test | Checked whether the new factor is the same thing. It is wider: eight contracts, futures, swings, an ordered sequence. | Survives in a narrower form: the previous-session location and 15-minute-below pieces were tested and failed; the additions are untested. I do not claim the whole factor was refuted. |
| Swing-line rounding noise | The stored nightly values are rounded by the nightly script (`fall_levels.py:77`), so I checked the raw tape instead: ATP has at most two decimals in 54,608 packets. Then checked scale: early in the day the error is under Rs 0.08; it reaches Rs 0.4 to 1.0 only when cumulative quantity is in the hundreds of millions and the swing is minutes old. | Survives, with the size stated honestly: an afternoon problem on busy contracts, not an all-day one. |

Also checked and withdrawn: I suspected a crash in `dashboard_anchors.observations` (`"NIFTY|OPT|" + expiry` with `expiry` None). The `or` short-circuits first. No defect.

---

### 5. Defects and gaps by severity

| # | Severity | Finding | Where |
|---|---|---|---|
| 1 | HIGH (validation gap) | Three factors worth 50 of 100 LIVE points have never run in a session and have no outcome test; the one tested precursor failed. They are presented to a trader as "evidence". | Whole of docs 157-161; `sidewatch.py:22-24` |
| 2 | HIGH (validation gap) | No factor value is recorded anywhere durable, so validation cannot start even after live sessions. | `insight-model.js:128,149`; doc 158 "transient" |
| 3 | MEDIUM | Idle-priority observer plus "one skipped second clears all option histories". | `option_swings.py:144-145`; `breadth_live.py:186,270` |
| 4 | MEDIUM | Swing AVWAP from two-decimal ATP: error grows as Q_total/Q_since_pivot, up to about Rs 1 in the afternoon, against a Rs 0.05 decision band. No sanity bound. | `option_swings.py:43-48`; `sidewatch_samples.py:84-87`; `insight-levels.js:287-288` |
| 5 | MEDIUM | Candle acceptance has zero tolerance for a slow PC clock; could silently give 0/50. | `breadth_live.py:95` |
| 6 | MEDIUM (modelling) | Swing pivots have no minimum prominence; on 8 real sessions they are sub-range wiggles replaced every 13-20 minutes. | `option_swings.py:27-38`; `dashboard_anchors.py:113-122` |
| 7 | MEDIUM (modelling) | S/R reaction rule fires on a random walk 49 % of touches, 79 times a session. Breakouts unmodelled. | `insight-levels.js:135-152` |
| 8 | MEDIUM (modelling) | Engine peer vote is near one bank factor and has no size threshold (for the Advanced Entry auditor). | `summit_policy.py:89-119` |
| 9 | LOW-MEDIUM | Weight-file "verified" date is a constant duplicated in JavaScript; never expires; a CSV refresh without the JS edit drops to 14 names silently. | `breadth_live.py:17-19`; `insight-stocks.js:35` |
| 10 | LOW-MEDIUM | A contract with no trade for 5 s loses its swing history; coverage will be thin on quiet ITM strikes. | `dashboard_anchors.py:147`; `option_swings.py:157-167` |
| 11 | LOW | S/R and stock histories live in one browser tab; two tabs disagree; reload empties them. Disclosed for S/R ("while this tab is open"), consequence for the grade not spelled out. | `insight-levels.js:107-115`; `insight-stocks.js:13` |
| 12 | LOW | Stock score is breadth, shown beside index-bp text; easy to misread. | `insight-stocks.js:185-212` |
| 13 | RESEARCH | Measure what each factor adds once the futures move over the same minute is known. Until then treat A, B and the futures part of C as one reading. | n/a |

What I would keep unchanged: the missing-data discipline (missing weight stays missing, no leg is stitched from another strike, cross-expiry joins refused), the freshness and same-connection checks, the causal `known` stamp on pivots, the private credential handoff, and the plain statements of limits in the documents.

---

### 6. Claim ledger

#### Doc 162 section 15 (AVWAP)

| Claim | Verdict | Evidence |
|---|---|---|
| Eight options (ATM, ITM1, ITM2, OTM1 each side) plus futures, 2 chart + 1 sequence per pair, futures 3 | VERIFIED | `insight-levels.js:339-358, 330`; arithmetic 8+4+3 |
| Session anchors from summed turnover / summed volume; ATP x quantity as turnover proxy | VERIFIED (algebra); VERIFIED WITH LIMITATIONS (rounding, first-trade anchor) | `dashboard_anchors.py:46-49, 213-221`; stored inputs match doc 158 |
| Missing intermediate session invalidates an older anchor | VERIFIED | `blend`, `:47-48` |
| Futures fallback: 375 one-minute HLC3 bars, cross-expiry joins limited | VERIFIED | `:85-94, 184-194`; 16 Dec has 374 bars and is correctly unusable |
| Options keep 45 minute summaries, futures 90 | VERIFIED | `option_swings.py:58`; `dashboard_anchors.py:105` |
| Strict extreme, two minutes each side, positive pivot volume | VERIFIED | `option_swings.py:28-34` |
| "Score prominence and retreat relative to typical range, temper by age and volume" | VERIFIED as a ranking; MISLEADING as a description of significance (no threshold; measured sub-range pivots) | section 1.5 |
| Subtract turnover and volume just before the pivot | VERIFIED; undisclosed rounding amplification | section 1.4 |
| A 10:00 pivot is first knowable at 10:03 | VERIFIED | `known = minute+3`; browser check `:419` |
| Ordered confirmation uses sampled marks and clock-aligned bars; short excursions can be missed | VERIFIED WITH LIMITATIONS (also short-lived and alignment-dependent) | `option_swings.py:64-96` |
| 0.5 session + 0.5 swing, coincident ticks once, one event per pair, extra strikes no points | VERIFIED | `exposure`, `:277-297`; `:378-380` |
| Heading "from display to decision evidence" | MISLEADING | It informs no decision in the system; it is display only, and its tested precursor did not separate winners. |
| That any of this works in a session | IMPLEMENTED BUT UNVALIDATED | section 0 |

#### Doc 162 section 16 (Nifty stocks part)

| Claim | Verdict | Evidence |
|---|---|---|
| Dated allocation from 25 November, 50 names, each once at its own weight | VERIFIED (file: 50 rows, sum 100.00) | `nifty50_20261125.csv`; `roster()` |
| "identities checked on 21 December" | UNVERIFIABLE here; the check is a hard-coded date | `breadth_live.py:19` |
| 60 % latest minute, 25 % previous four, 15 % preceding ten; caps 0.10, 0.20, about 0.316 % | VERIFIED | `insight-stocks.js:185` |
| Cumulative windows, sectors, concentration are context only | VERIFIED | `:166-176` feed text only |
| Report expires after 3.5 s, prices after 5 s; endpoints must match symbol, weight, source generation, tag | VERIFIED | `:40,47,96,190` |
| Smaller basket can remain if the observer is absent | VERIFIED | `:60` |
| Unanimous one-minute move spends 12 of 20; 61.36 % coverage about 7.36 | VERIFIED | 20 x 0.6; 20 x 0.6 x 0.6136 |
| Advanced Entry / Pressure peers still use the engine basket + Bank Nifty + Fin Nifty; 70 % is relative to that basket; the 50-stock display does not enter the peer formula | VERIFIED | `summit_policy.py:69-119`; `summit_entry.py:223-225`; basket = 14 names, 61.36 |
| Section 14: "A separate low-priority process requests one-second candles for the 50 constituents" | IMPLEMENTED BUT UNVALIDATED; protocol matches the SDK; live delivery, entitlement and clock behaviour UNVERIFIABLE WITHOUT A FUTURE TEST | `breadth_live.py:131-169`; no live artefact exists |

#### Doc 162 section 17 (support and resistance part)

| Claim | Verdict | Evidence |
|---|---|---|
| Futures 9, each premium 0.75, split between support and resistance, one side can score alone | VERIFIED (practical ceiling about half) | `:211-219, 223, 257` |
| A pivot creates a candidate and cannot award itself a retest | VERIFIED | `:125, 135-152` |
| Candidates: round prices, observed extrema, futures session levels and prior close | VERIFIED | `:153-173` |
| New swing needs five closed 15-second buckets with at least ten observed seconds | VERIFIED | `:166` |
| Approach from outside, touch, depart at least 2.5 widths within 90 s | VERIFIED | `:139-151` |
| Nearby candidates merge; nearest tested level per side; travel, delay, repetition, age, distance affect strength | VERIFIED | `:123, 184-193` |
| 48 zones, eight reactions, 15 minutes | VERIFIED | `:131, 137, 183` |
| Support on a put premium opposes a call | VERIFIED | `:257` |
| No AVWAP, queue or OI level imported | VERIFIED | `:243-245` |
| Title "Independent support and resistance" | MISLEADING | Premium zones are a transform of the futures path; the reaction rule fires on noise (section 3.4) |

#### Doc 162 section 19 (Side Watch row)

| Claim | Verdict | Evidence |
|---|---|---|
| Shows exact expiry, anchor dates, pivot and confirmation times, tested barriers | VERIFIED in code; not seen in a session | `insight-levels.js:449-490`; `sidewatch_samples.py` |
| Cannot establish trade-by-trade highs and lows between sampled marks | VERIFIED | one-second sampling throughout |
| "Market evidence ... cannot establish a calibrated win rate" | VERIFIED, and understated: for these three factors there is no measured relation to outcomes at all, and one negative result |

---

### 7. What ChatGPT did well here

- Stated limits honestly and repeatedly: synthetic tests, dummy login, no profitability claim, sampled marks, design-choice weights.
- Conservative data handling. I could not make a missing or stale input produce points in any path I read.
- Kept everything out of the trading path, and proved the boundary in code rather than in words.
- No look-ahead in pivots or in the frozen entry snapshot.
- Corrected its own earlier design (cumulative windows counted a move three times; fixed to disjoint segments).

### 8. What it did inadequately or missed

- Built and weighted three factors without first asking whether any of them relates to trade results, when the repository already held a negative answer for the main one.
- Left no way to find out: nothing is recorded.
- Tested arithmetic and layout thoroughly (thousands of synthetic cases) and tested meaning not at all. A random-walk null test for the S/R rule and a real-bar check of the swing rule each take minutes and were not done.
- Did not quantify the ATP rounding error it mentions in passing.
- Chose idle priority for a process whose correctness depends on never missing a second.

### 9. Could not verify

- Whether the broker delivers 50 one-second candle rooms on a second socket, with what stamp and delay, and whether it affects the main feed.
- Whether all 50 symbols resolve against the live security master (the master is downloaded at login).
- Current index membership and weights for late 2026.
- Live timing of the observer loop under real load.
- Any JavaScript test result (I did not run the `.cjs` files, as instructed).


---

# Appendix A08: Order flow, open interest, seller pressure and microstructure models

## A08 · Order flow, open interest, seller pressure and the microstructure models

Independent read-only audit of Document 162 sections 16 (order flow, open interest) and 17 (seller pressure), with
Documents 157, 160 and 161. Auditor 8 of 10. 21 December 2026.

Nothing in D:\ApexOptions was changed, no project code was run or imported, and no replay was started. My two scratch
scripts (own code, outside the repository) are:

- `C:\Users\Ankit Madhogaria\AppData\Local\Temp\claude\s\656832260553\scratchpad\audit162\a08\extract.py`
- `C:\Users\Ankit Madhogaria\AppData\Local\Temp\claude\s\656832260553\scratchpad\audit162\a08\analyse.py`

They read the recorded tick file `data/ticks/2026-12-21.jsonl.gz` once (4,313,529 lines), build a one-second table
for the future and the weekly options, and re-implement the three browser formulas. That is a statistical read of a
saved file, not an engine replay: no book, account or fill is simulated. It covers ONE session (21 December, the day
before the 22 December weekly expiry), so every number from it is descriptive and exploratory, not a validation.

---

### 1. Short answers

1. The three formulas in `apex/static/insight-flows.js` do what Document 162 says they do. The arithmetic claims in
   sections 16 and 17 are VERIFIED against the code, line by line (ledger in section 9).
2. None of the three has any outcome test. Documents 157 and 161 say so themselves ("No profitability comparison was
   run", "weights and scales are design choices and have no measured win-rate interpretation"). The only tests are
   synthetic unit tests (`research/design157/live_flows.cjs`, `score_checks.cjs`) that check the code against itself.
3. The code was written after the 21 December close. It has never run in a live session, so there is no live record.
4. The "Order flow" factor is not order-flow imbalance in the published sense. It is the change in a five-level
   queue imbalance between two instants about ten seconds apart, counted only when the bid and midpoint moved the
   same way. On the 21 December tape that reading describes the move that has just happened (correlation +0.40 with
   the index move over the same ten seconds) and says nothing measurable about the next 10 to 180 seconds
   (correlations between -0.01 and +0.01, hit rates 0.49 to 0.51). It holds 30 of the 100 points and is also the gate
   for the whole grade.
5. The owner's own earlier work had already tested these ideas and rejected them, and the new documents do not
   mention it: Cont order-flow imbalance and L1/L5 book imbalance "no edge, sign flips by day" (docs/18 lines 44-45;
   the verdict is even written in `apex/engine/ideas/i06_aggressors.py:20`); order-book entries "flips sign between
   levels, nothing" (3 December tape bench); open interest "follows the index, never leads, 0 of 72"
   (docs/131 lines 12-25, 74, 253-262); following the OI shift "loses at every level" (3 December).
6. "Seller pressure" cannot be supported by the data this system receives. The reading is a change in fixed-strike
   implied volatility at the wings. A plain move of the index along a curved smile produces it. On the tape, 77 % of
   the non-zero readings pointed against the futures move of the same minute, which is what that artefact predicts.
7. None of the six models the owner named (Almgren-Chriss, Avellaneda-Stoikov, Kyle, square-root impact,
   Glosten-Milgrom, Roll) was implemented or used in the 19-21 December work. Document 162 names only Kyle, in a
   sentence saying it is not claimed. A Kyle lambda on the future already existed from 8 November.
8. What ChatGPT did well here: honest wording of limits, careful input checks (stale, crossed, duplicate, wrong
   expiry, reordered chain), no trading authority, and tests that match the code. What it did not do: check any of
   the three readings against what the market did next, or against the owner's earlier negative results.

---

### 2. What the feed actually delivers (measured, 21 December tape)

Source of the layouts: `apex/feed_core.py:5-14` (packet shapes), `:212-219` (fields stored), `:235-254` (depth).

| Item | What exists | Evidence |
|---|---|---|
| Quote packet, F&O | last price, best bid and size, best ask and size, last traded quantity (`ltq`, index 10), cumulative volume (`ttq`), open interest, total buy and sell quantity, last trade time | `feed_core.py:5-12` |
| `ltq` | arrives in every packet but is NOT stored in the table | `feed_core.py:212-219` (no `ltq` column written) |
| Depth packet | five levels a side, each with price, quantity and NUMBER OF ORDERS | `feed_core.py:13-14, 239-254` |
| Which contracts get depth | Nifty future, Bank Nifty future, six stock futures, weekly options within 3 strikes of the BAND CENTRE | `feed_breeze.py:436, 446-447, 468, 487` |
| Trade tape with individual prints | none. Only cumulative volume and the latest price per packet | same |
| Order identifiers, cancels, modifications | none | same |

Measured cadence, 09:15 to 15:30 (22,500 seconds), from my extract:

| Instrument | Quote packets per second | Depth packets per second | Seconds with no depth packet |
|---|---|---|---|
| Nifty future | 0.90 (never more than 3) | 0.60, never more than 1 in a second | 40 % |
| ATM weekly call or put | 1.60 (never more than 3) | 0.60, never more than 1 in a second | 40 % |

So depth is a throttled snapshot roughly every 1.7 seconds, not a stream of book events. The engine samples the table
ten times a second (`apex/engine/market.py:14`), publishes to the dashboard every 0.5 s
(`apex/engine_main.py:67`), and the browser keeps one frame per second (`insight-flows.js:79-81`).

How much happens between two snapshots (same tape):

| Contract | Volume traded in 10 s (median) | Visible five-level book, both sides (median) | Ratio |
|---|---|---|---|
| 25600 CE | 238,778 units | 25,090 units | 9.4 times |
| 25600 PE | 265,720 units | 22,490 units | 11.3 times |
| 25650 PE | 91,650 units | 13,000 units | 6.9 times |
| Nifty future | 260 units | 2,535 units | 0.1 times |

In an ATM weekly option the day before expiry, the whole visible book is traded through about ten times inside the
ten-second window the factor uses. Two endpoints ten seconds apart are two unrelated books. The future on this feed
is the opposite problem: about four lots trade in ten seconds, its median quoted spread is 5.5 points and the best
bid shows 130 units (docs/131 line 180 had already recorded "its quote on the feed is stale").

Open interest cadence (same tape): the open-interest field inside the option quote packets changed every 60 seconds
(5th to 95th percentile of the gap: 60 to 61 s, 3,726 changes). The whole-chain REST poll arrived every 98.9 s
(median; 96 to 104 s; 228 polls in the session; the day's allowance of 500 calls ran out at 15:43:33,
`data/logs/feed.log`). This agrees with docs/131 line 74 ("The exchange publishes OI about once a minute"). I could
not open NSE's own feed specification (the NSE archive did not answer), so the one-minute figure rests on the tape
and on the owner's earlier study, not on an exchange document.

#### What this data can and cannot tell apart

| Question | Possible with this feed? | Why |
|---|---|---|
| A trade versus a cancellation | Only roughly, per side, over several seconds | A fall in resting quantity can be compared with the volume traded in the same window. `apex/engine/flow.py:193-199` already does this ("PULLED" = the side shrank fast and trades explain under 25 % of it). The new browser factor does not use it. With ten books' worth of volume per ten seconds it cannot be done per price level. |
| Aggressive buying versus aggressive selling | Approximately | Lee and Ready's rule needs each print and the quote before it. Here one packet can cover hundreds of lots at both sides. `flow.py:92-103` assigns the whole volume step to one side; `i06_aggressors.py:8` calls it "Lee-Ready on snapshots". |
| Aggressive execution versus passive refill | Only as a net | A bid that is hit and refilled between two snapshots looks unchanged. |
| Spoofing or layering | No | Needs order-by-order data with order identifiers and lifetimes. |
| Absorption (heavy selling into a bid that holds) | Roughly | Sell-classified volume high while the bid price and size hold. Needs the volume field, which the browser factor ignores. |
| Hidden (disclosed-quantity) orders | No | Only displayed size is sent. |
| Who is acting (writer, buyer, hedger) | No | Nothing in the feed identifies a participant. |

#### Which published measures this feed can support

| Measure | Reference | Needs | Supportable here? |
|---|---|---|---|
| Order-flow imbalance, top of book | Cont, Kukanov, Stoikov (2014) | Every change of best bid, best ask and their sizes | Only a snapshot version at about 1.6 per second (options) and 0.9 (future). `apex/engine/edge.py:127-150` already computes it at 1 Hz for the future. Events between snapshots are netted out. |
| Multi-level order-flow imbalance | Xu, Gould, Howison (2019) | The same for each of several levels | A snapshot version at 0.6 per second, levels matched by PRICE (a level index moves when the best price moves). Not built anywhere. |
| Micro-price | Stoikov (2018) | Best quotes and sizes, plus a fitted transition model | Yes from the tapes. The simple weighted mid already exists (`edge.py:135`, `indicators.py:36,1193`); the owner's docs/18 found no edge. |
| Queue imbalance | Gould, Bonart (2016) | Best bid and ask size | Yes (`bqty`, `aqty`). It predicts the next one-tick move, a horizon of well under a few seconds, shorter than the feed-plus-human delay. |
| Trade-sign classification | Lee, Ready (1991) | Each trade and the prevailing quote | Not properly. Only the snapshot approximation above. |

The factor in `insight-flows.js` is none of these. Section 3 shows why.

---

### 3. A. Order flow (30 points)

#### 3.1 The exact formula (reconstructed)

Inputs per contract come from the engine's published `heroes` rows (`engine_main.py:2788-2803`) and
`dashboard_evidence.attach_quotes` (`dashboard_evidence.py:42-48`):

- `imb_q = (sb - ss) / (sb + ss)` where `sb`, `ss` are the SUMS of the five bid and five ask quantities
  (`market.py:65-71`, `flow.py:141`), published rounded to two decimals.
- `imb_o` the same on order counts (`market.py:72-73`, `flow.py:142`).

For one contract, with `old` the frame 10.0 to 11.0 s earlier (`insight-flows.js:86-94, 311`):

```
force  = 0.6 * (imb_q_now - imb_q_old) + 0.4 * (imb_o_now - imb_o_old)          line 103
db     = bid_now - bid_old ;  mid = (db + ask_now - ask_old) / 2                 line 104
if force*db <= 0 or force*mid <= 0:  response = 0                                line 105
scale  = max(0.05, average of the two spreads)                                   line 106
response = 100 * tanh(2*force) * tanh( min(|db|,|mid|) / scale )                 line 107
```

Combination for a side and strike (`orderFlow`, lines 110-167): the selected contract 0.40; the other seven of
{ATM, ATM-50, ATM-100, ATM+50 calls; ATM, ATM+50, ATM+100, ATM-50 puts} 0.35/7 each, with the sign flipped for the
opposite right (lines 143-155); the future 0.25, flipped for a put (line 156). Reading = (positive - negative) /
weight present; quality = weight present. Points = 30 x quality x reading / 100. 30 x (0.40, 0.35, 0.25) =
12, 10.5, 7.5, as Document 162 states.

Gate: the grade is withheld unless the selected contract has a response AND
`min(quote bid size, depth bid size) >= quantity` (lines 116-121; `insight-model.js:41,100`).

#### 3.2 Why this is not order-flow imbalance

Cont, Kukanov and Stoikov add up one signed contribution per book event. When the best bid price rises, the
contribution is the whole new queue; when it falls, minus the whole old queue; otherwise the change in size. Because
of the price-change cases the sum does not collapse to a difference of two levels.

The factor uses `imbalance_now - imbalance_old`. Any number of intermediate values cancel exactly:
(i3 - i2) + (i2 - i1) = i3 - i1. So nothing between the two endpoints can affect it, by construction, and adding
more samples would not help. It is a two-point difference of a noisy level, not a flow.

It also sums five levels with equal weight. In Xu, Gould and Howison deeper levels add explanatory power but each
level gets its own fitted coefficient; an equal-weight sum lets a far resting order count as much as the touch.

#### 3.3 What the tape says (single day, exploratory)

All figures from `analyse.py`, sections D, D2 and F. "Non-overlapping" means every tenth second.

**(a) The queue change does not confirm the price move.** Among seconds where the bid had moved over ten seconds:

| Contract (while ATM) | Bid moved (n) | Queue change agreed | Queue change disagreed |
|---|---|---|---|
| 25600 CE | 1,138 | 501 (44.0 %) | 635 (55.8 %) |
| 25550 CE | 944 | 430 (45.6 %) | 513 (54.3 %) |
| 25600 PE | 1,142 | 537 (47.0 %) | 601 (52.6 %) |
| 25550 PE | 934 | 462 (49.5 %) | 471 (50.4 %) |
| Nifty future | 1,458 | 607 (41.6 %) | 778 (53.4 %) |

"Require the bid and midpoint to follow" therefore keeps a little under half of all ten-second price moves, chosen
by something that looks like a coin toss (slightly worse than one). The likely mechanical reason: after the bid
steps up, the new best bid level is thin and the offer stack above is intact, so the imbalance tends to FALL after a
rise.

**(b) The response does not predict the same contract's next move.**

| Contract | Hit rate of the response's sign, next 10 s / 30 s / 60 s | Plain ten-second bid momentum, same horizons | Momentum when the queue DISAGREED |
|---|---|---|---|
| 25600 CE (n=501) | 0.503 / 0.490 / 0.489 | 0.490 / 0.476 / 0.469 | 0.481 / 0.466 / 0.454 |
| 25550 CE (n=430) | 0.491 / 0.508 / 0.501 | 0.497 / 0.516 / 0.509 | 0.504 / 0.524 / 0.515 |
| 25600 PE (n=537) | 0.497 / 0.493 / 0.486 | 0.495 / 0.490 / 0.478 | 0.493 / 0.488 / 0.473 |
| 25550 PE (n=462) | 0.508 / 0.514 / 0.513 | 0.511 / 0.518 / 0.521 | 0.513 / 0.520 / 0.528 |
| Nifty future (n=607) | 0.499 / 0.513 / 0.512 | 0.490 / 0.490 / 0.502 | 0.484 / 0.481 / 0.500 |

With about 500 samples one standard error is about 0.022, so none of these differs from 0.50, and "queue agreed" is
not better than "queue disagreed". An edge smaller than about four percentage points could hide in this sample; a
useful one is not visible.

**(c) The 30-point composite.** For the ATM call and ATM put through the day:

| | ATM call | ATM put |
|---|---|---|
| Correlation with the option's bid change over the NEXT 30 / 60 / 180 s | -0.007 / +0.009 / -0.010 | +0.012 / +0.009 / -0.009 |
| Correlation with the index move over the PAST 10 s | +0.402 | +0.394 |
| Non-zero readings with the same sign as that past move | 69.4 % | 69.6 % |
| Correlation between the own-contract response and the average peer response | +0.461 | +0.481 |
| Share of seconds with a reading of 10 or more either way | 41.3 % | 42.8 % |
| Points moved by the factor: median / 90th / 99th percentile | 2.3 / 8.6 / 13.1 | 2.4 / 8.6 / 13.0 |

The cash index print itself trails the options by 5 to 15 seconds on this feed (docs/131 line 179), so +0.40
understates the link to the move already made. The factor is a noisy copy of "the index moved in the last ten
seconds".

#### 3.4 The 40 / 35 / 25 split

- No source. Document 161 calls the weights "design choices" with "no measured win-rate interpretation". The split
  changed from 55/20/25 (Document 157) to 40/35/25 the same day with no data behind either.
- The peers are not independent witnesses. All eight premiums and the future are driven by the same index move. A
  put's premium falls when a call's rises (put-call parity), so flipping the sign of the put counts the SAME move a
  second time. Measured: own and peer responses correlate +0.46 to +0.48. Sixty per cent of the factor is "the index
  moved", measured eight more times.
- The 25 % futures share rests on the thinnest book in the set (median 260 units traded per ten seconds, 5.5-point
  spread, 130 units at the best bid). With a spread scale of 5.5 points the `tanh(move/scale)` term is small unless
  the future jumps, so the future contributes weakly and noisily (response of 30 or more in 3.3 % of seconds).
- The engine already publishes, per contract, a "book leads price" score that says whether the book has been
  predicting that contract's price at all (`flow.py:25-30, 147-163`, published as `lead`,
  `engine_main.py:2798`), plus signed aggressive volume (`agg_b`, `agg_s`) and the drain classes. The new factor uses
  none of them.
- 60 % quantity and 40 % order count: no basis given. Both come from the same five-level snapshot.

#### 3.5 Two coverage defects that affect this factor

**Depth follows the band centre, not the money (MEDIUM).** Depth is subscribed for weekly options within three
strikes of the band centre fixed at start-up (`feed_breeze.py:487`, `depth=abs(k) <= HERO_BAND + 1`), and the band
moves only when the index has been four strikes away for 30 s (`feed_breeze.py:746-757`, `config.py:55, 87`). The
dashboard's ten "hero" contracts are ATM plus and minus two (`engine_main.py:2005-2015`). On 21 December the centre
was 25,750 from 08:47 and the money sat at 25,600 to 25,700 until the re-centre at 10:14:44. Measured share of
seconds with depth no older than 3 s:

| Hero contract | Before 10:14:44 | After |
|---|---|---|
| ATM-2 (call and put) | 0.9 % | 99.9 % |
| ATM-1 (call and put) | 20.5 % | 100 % |
| ATM, ATM+1, ATM+2 | 97 to 100 % | 99.7 to 100 % |

For a call that removes three of the seven peers (first ITM call, second ITM call, OTM put), and if the selected
contract is the first ITM call there is no reading and no grade at all. Document 161 describes the peer set as
always present. The same thing happens to the put side whenever the money sits 100 or more above the centre. This
is older feed behaviour, not ChatGPT's code, but the new factor depends on it and the documents do not mention it.

**The full-size best-bid gate fails about half the time (MEDIUM).** The grade needs the best bid alone to show the
whole all-in quantity. With Rs 1,00,000 at the current ask:

| Contract | Best bid covered the all-in quantity | Best bid size / quantity, median | Five-level bid total / quantity, median |
|---|---|---|---|
| ATM call | 41.7 % of seconds | 0.79 | 8.0 |
| ATM put | 51.8 % | 1.04 | 9.8 |
| First ITM call | 31.6 % | 0.64 | 6.2 |
| First ITM put | 44.6 % | 0.83 | 8.7 |

On one of the most liquid days of the week the display would say "Insufficient evidence" in roughly half of all
seconds for the money contract, switching on and off as the top level refills, while five levels hold six to ten
times the order. Document 162 does say "The full-quantity best-bid test is stricter than a multi-level sweep"; it
does not say how often it fails. All three exits on 21 December needed deeper levels (Document 162 section 09). A
cost in rupees from walking the five levels would be both truer and steadier than a yes/no on the first level.

#### 3.6 Invented-number examples where the score misleads

1. **Paying for a move that is over.** 25600 CE bid 100.00 to 101.00, ask 100.20 to 101.20, quantity imbalance
   -0.10 to +0.20, order imbalance 0.00 to +0.10. force = 0.6 x 0.30 + 0.4 x 0.10 = 0.22; tanh(0.44) = 0.41; move
   1.00 against a 0.20 spread, tanh(5) = 1.00. Response +41. If peers and future look the same the factor shows
   about +12 of 30, "Supportive queues". It has reported that the premium rose one rupee. The buyer now pays 101.20.
2. **One far resting order.** Ten seconds ago 5,000 units each side. Now a 20,000-unit bid sits four ticks below the
   best. imb_q = (25,000 - 5,000) / 30,000 = +0.67. Bid and ask each up one tick (0.05) on a 0.10 spread.
   force = 0.6 x 0.67 = 0.40; tanh(0.80) = 0.66; tanh(0.5) = 0.46. Response +31, about 3.7 points from an order that
   may never trade and can be withdrawn a second later. The factor cannot see the withdrawal until that endpoint
   rolls out of the window.
3. **Absorption scored as nothing.** Sellers hit the bid for 100,000 units in ten seconds; a buyer refills every
   time; the bid does not move. db = 0, response 0, "No net confirmation", although a large seller was absorbed.
4. **A real sweep scored as nothing.** Buyers lift three offer levels; market makers re-post larger offers one tick
   higher; the imbalance falls while the price rises. force x db < 0, response 0. On the tape this is the more
   common case (52 to 56 % of moves).
5. **Volatility bid on both sides.** Calls and puts both rise with heavier bids before an event. Own call +40, the
   four puts -40 after the sign flip: near zero, although a long option gains either way.

#### 3.7 Verdict

IMPLEMENTED BUT UNVALIDATED, with earlier evidence against it. The formula is coded as described. Nothing shows it
helps a buyer, the owner's earlier tests of the same family found no edge, and one day of tape agrees with them.
Severity HIGH for reliance (30 of 100 points and the gate for the grade), not for trading, since it is display only.

---

### 4. B. Open interest (12 points)

#### 4.1 The exact formula

`chain()` (`insight-flows.js:31-56`) stores one snapshot per distinct chain time stamp, only when the chain is the
current weekly expiry, not rejected, and no older than 135 s. `net()` (lines 172-190) takes the 21 strikes centred on
round(spot / 50) x 50 (round-half-even, line 199), needs the centre and at least two more with positive call and put
OI in both snapshots, and returns the summed change and the summed starting OI per side. Then (lines 210-215):

```
ce = -direction * dC / C0 ;  pe = +direction * dP / P0        direction = +1 for a call, -1 for a put
gross = |ce| + |pe| ;  reading = (ce + pe) * 100 * tanh(10 * gross) / gross
quality = (matched strikes / 21) * min(1, (180 - age) / 90)
```

A 1 % net change on one side reads about 10; 10 % reads 76.

#### 4.2 Checks

| Item | Finding |
|---|---|
| Strike alignment | Correct. Strikes are matched by value; a duplicate strike or a zero on either side drops that strike (lines 49-53). |
| Expiry matching | Correct. `chain_expiry` must equal the weekly expiry (line 33); the engine separately rejects a chain whose expiry is before today (`levels.py:118-121`). |
| ATM or centre moving | Handled, with a small side effect. Each snapshot holds the 21 strikes around the centre at the moment it was first seen (`engine_main.py:2918`, `levels.py:45-58`). After the centre moves one strike, 20 match and quality falls to 20/21. An unchanged chain reads zero whatever the centre does. But the centre is recomputed on every frame, so the matched set, and with it the reading, can change between polls with no new OI. |
| Two distinct receipts | Correct (lines 42-47). A repeated or out-of-order stamp is refused. |
| History reset | A gap over 200 s clears the history (line 47). The poll interval measured on 21 December was 96 to 104 s, so ONE missed poll (about 198 to 208 s) sometimes clears it and sometimes does not. LOW. |
| Not atomic | Calls and puts are fetched in two REST calls one after the other (`feed_breeze.py:648-654`), so the two sides can come from different exchange minutes. LOW. |
| Staleness | The exchange figure changes once a minute. The poll arrives every ~99 s. The reading then stays fixed until the next poll. So the number on screen describes a change that ended between 0 and about 60 s before the latest poll and is shown for up to 99 s more: the information is roughly one and a half to four minutes old when read, and the comparison interval began a further 99 s before that. |
| Fresher data ignored | Every subscribed weekly option carries its own OI in the quote stream, updated each minute (`feed_core.py:216-218`); the engine keeps it at 1 Hz (`engine_main.py:701`). The browser comment (`live_flows.cjs`, "Do not give credit for fresh websocket messages") deliberately ignores it. |

#### 4.3 Economic validity

Every open contract has one long and one short. A rise in OI means a new long AND a new short were created; a fall
means one of each was closed. OI alone never says which side wanted the trade. The usual four-way reading adds the
price: OI up with price up = buyers opening (long build-up); OI up with price down = writers opening; OI down with
price up = shorts covering; OI down with price down = longs leaving. For options the "price" has to be the premium
after removing the part explained by the index move (or the implied volatility), otherwise it is just the index
again.

The factor uses no price at all. "Call reductions and put additions support calls" is the retail reading "put
writing is support". Document 157 is frank ("The direction assigned to relative changes is a hypothesis"); Document
162 states it as the rule without that sentence.

The owner's own evidence points the other way:

- docs/131 lines 12-25 and 253-262: OI money follows the index by 1 to 30 minutes and never leads ("OI leads" 0 of
  72 tests); only about 11 % of option volume is a net change in OI (line 185); fresh writing turning the index,
  trapped writers, walls and pinning all failed on held-back days.
- 3 December tape bench (memory note and `research/tapes3dec/bench.py:33`, rule `oi_shift`): following the
  15-minute put-minus-call writing "loses at every level"; the opposite side was positive on 9 to 57 trades.
- docs/131 line 189: on a push down, calls are opened and puts closed. So this factor mostly re-reports the last
  index move a few minutes late, with the sign convention the owner's test found losing.

What can be inferred about writers from this data: the net number of contracts at each strike, minute by minute,
and (with assumptions) the average price at which the open contracts were put on (`apex/engine/moneymap.py`).
What cannot: who wrote them, whether they are hedged or part of a spread, whether a fall is a writer covering or a
buyer selling, and anything inside a minute.

#### 4.4 Invented-number examples

1. **Put-buying fall read as support for calls.** Index sliding. Put OI across the band +4 % (buyers hedging,
   volatility up), call OI -2 % (call holders selling out). For a call: ce = +0.02, pe = +0.04, gross 0.06,
   tanh(0.6) = 0.54, reading +54, about +6.4 of 12 points "Supportive OI change" in a fall led by put buyers.
2. **A roll out of the band.** Writers move short 25,700 calls up to 26,200 (eleven strikes away). In-band call OI
   -3 %: reading about +29 for a call. Net call writing has not changed.
3. **A bullish call spread read as bearish.** Someone buys 10,000 lots of the 25,600 / 25,700 call spread. Call OI
   rises at both strikes; the factor scores "call additions", against the call.
4. **Expiry-day wind-down.** Call OI -5 %, put OI -8 % as positions are closed. For a call: ce = +0.05, pe = -0.08,
   reading about -20, "Opposing OI change", from routine closing.
5. **Old news.** The index fell from 10:00 to 10:02 and has since recovered. At 10:05 the panel still shows the
   10:02-10:04 chain comparison.

#### 4.5 Verdict

Arithmetic VERIFIED. Direction: IMPLEMENTED BUT UNVALIDATED and contradicted by the owner's own tape results.
Severity MEDIUM (12 points, display only). Outcome test: none.

---

### 5. C. Seller pressure (8 points)

#### 5.1 The exact formula

Per contract, with `old` the frame about 60 s earlier (`legCost`, `insight-flows.js:237-243`):

```
move  = iv_now - iv_old (percentage points)      vega = old vega (rupees per point)
noise = 0.5 * (spread_now / vega_now + spread_old / vega_old) + 0.01
```

Per strike (`pair`, lines 254-264): weights w = 1 / noise^2 over the call and the put; move, vega and noise are the
weighted means; q = legs / 2. With `center` the ATM strike (lines 265-283):

```
v(x)    = vega_x * (move_x - move_center)             rupees of premium from the wing's EXTRA volatility change
risk(x) = vega_x * (noise_x + noise_center)
h = max(0, v(high) - risk(high)) ;  l = max(0, v(low) - risk(low))
magnitude = tanh( (h + l) / max(0.10, risk(high) + risk(low)) )
weight = 0.5 * q_center * min(q_high, q_low)            for each of the distances 50 and 100
for a call: positive += weight * magnitude * h / (h + l) ; negative += ... l / (h + l)
reading = 100 * (positive - negative) / total weight
```

So a rise in implied volatility at the HIGHER strikes, beyond the ATM change and beyond the spread allowance,
supports calls; at the LOWER strikes, puts. Falls are ignored (the `max(0, ...)`).

#### 5.2 The mathematics

- Inverse-variance weighting of the call and put estimate: correct for the mean. The combined uncertainty should be
  sqrt(1 / sum of weights); the code returns the weighted mean of the two noises (line 263), which is larger (by
  root 2 for equal legs). `risk` then adds the wing and centre noises linearly instead of in quadrature (line 267).
  Both errors make the allowance bigger, so they suppress readings rather than create them. LOW.
- The quoted spread is treated as a standard deviation. Reasonable as a guard, not as statistics.
- Units are consistent: volatility points times rupees per point gives rupees, compared with rupees.

#### 5.3 Put-call parity

The engine takes ONE forward for all strikes: the mean of strike + call mid - put mid at the two strikes nearest
the index (`apex/greeks.py:167-180`, `engine_main.py:1055`), recomputed every 0.25 s (`engine_main.py:664-666`).
At any other strike, if that strike's own parity forward differs from the common one by e rupees, the call's implied
volatility is pushed by about +delta_call x e / vega and the put's by -|delta_put| x e / vega. So a difference
between call and put IV at one strike is forward or quote error, not information, and the 60-second CHANGE in that
error moves the two legs in opposite directions.

Is it handled? Partly:

- Combining the call and the put cancels much of it, but only fully where the two weights times deltas match (near
  the money). At a wing the out-of-the-money leg has the tighter spread, so the larger weight, and the smaller
  delta; a residual of roughly e x (w_call x delta_call - w_put x |delta_put|) rupees remains.
- The common forward itself jumps when "the two nearest strikes" changes (measured one-second jumps: median 0.28,
  99th percentile 2.9 rupees).
- The spread allowance filters most of it. Measured on the tape: the 60-second change in a wing strike's parity
  error has median 0.26 to 0.36, 90th percentile 1.0 to 1.2 and 99th percentile 2.4 to 3.1 rupees; the allowance
  (`risk`) is 0.37 to 0.52 rupees. The raw wing residual v(x) has 5th and 95th percentiles of about -0.32 and +0.32
  rupees, i.e. it normally sits inside the allowance.
- Same-strike call-minus-put 60-second IV change at the wings, which parity says should be zero: median 0.06, 90th
  percentile 0.20, 99th percentile 0.46 volatility points.

So the factor is silent most of the time and speaks in the tails, where parity noise and fast index moves live.

#### 5.4 What moves the wings besides seller stress

1. **The index moving along a curved smile.** The comparison is at FIXED strikes. If the smile simply travels with
   the index (the "sticky delta" or sticky-moneyness regime of Derman 1999), then after a 20-point fall the strikes
   above have moved further out along the upward-curving part and the strikes below have moved toward the money. With
   f the smile as a function of distance from the money, the higher-strike residual is about 20 x (f'(60) - f'(10)),
   positive for any convex smile, and the lower-strike one is negative. The factor then says "stronger at higher
   strikes", supportive of a CALL, straight after a fall, with nobody under pressure.
2. Net buying pressure by option BUYERS (Bollen and Whaley 2004; Garleanu, Pedersen, Poteshman 2009): the same
   volatility change whether a writer is covering or a new buyer is paying up.
3. The forward and parity effects of 5.3.
4. Expiry: as time runs out vega collapses, spread / vega explodes, and the engine publishes vega to two decimals
   (`engine_main.py:1084`). A back-of-envelope with one hour left and 12 % volatility puts the vega of a strike 100
   points away near 0.01, at the edge of rounding to zero, where the leg is dropped (`insight-flows.js:239-240`).
   The account's best days are expiry days (owner's note of 15 December); that is when this factor is least
   available. (Illustration, not measured.)
5. Quote noise and one stale leg.

#### 5.5 What the tape says (single day, my own Black-76 on the same conventions)

| Measure | 21 December |
|---|---|
| Reading available | 99.6 % of 5-second steps |
| Reading non-zero | 7.7 % |
| Reading of 30 or more either way | 0.4 % |
| Points moved: 90th / 99th percentile / maximum | 0 / 1.6 / 3.35 of 8 |
| Correlation with the futures move over the SAME past 60 s | -0.21 |
| Non-zero readings with the SAME sign as that past futures move | 23.2 % (so 76.8 % opposite) |
| Correlation with the futures move over the next 60 s / 300 s | +0.11 / +0.14 on 345 overlapping non-zero readings; mean next-300 s move -1.6 points after a positive reading and -4.1 after a negative one on a falling day. Not distinguishable from nothing. |

Three quarters of the non-zero readings point against the move of the same minute. That is the signature of item 1
above (the smile travelling with the index), not of sellers being squeezed in the direction of the move. My
recomputation uses the index for "nearest strikes" where the engine uses its own reference, and it is one day; the
direction of the artefact follows from the algebra regardless.

#### 5.6 Is any "trapped sellers" claim supportable?

No. From aggregated IV, OI and depth one can say "implied volatility at these strikes rose more than at the money"
and "net open contracts fell". One cannot say who was short, at what price, with what hedge or margin, or whether
they were forced. What would be needed and is not available intraday:

- positions by participant: NSE publishes participant-wise OI (client, proprietary, FII, DII) once a day after the
  close, not intraday;
- margin use or mark-to-market by member or client: not public at all;
- order-by-order data with identifiers (the exchange's tick-by-tick feed for co-located members), which would at
  least separate cancels, modifications and trades, though still not identities.

The owner's own study already tested the forecast: "Trapped writers causing a continuing squeeze (reversed on
held-back days: 2 of 10 days positive)" and "Writers being hurt means the move continues: +9.1 points on discovery,
-6.2 on held-back. Fails." (docs/131 lines 136, 175, 256).

Document 162 section 17 says most of this itself ("Aggregated IV, OI and depth cannot identify seller inventory,
strategy ownership, fear or forced covering"). The label on the card ("Seller pressure", "This is a seller-risk
proxy", `insight-flows.js:294-295`) still says more than the number can carry. "Wing volatility change" would be
accurate.

#### 5.7 Invented-number examples

1. **A fall read as pressure on call sellers.** Index -20 in a minute, smile unchanged in moneyness terms. ATM-strike
   IV +0.10, the strike 50 above +0.30. Extra 0.20 points x vega 2.5 = 0.50 rupees, allowance 0.40, h = 0.10; the
   strike below shows nothing. Reading positive for a call after a fall.
2. **A forward flicker.** The common forward moves +2.5 rupees because the nearest pair of strikes changed. At the
   strike 100 above, the call (delta 0.25, weight 0.9) reads -0.625 / vega and the put (delta -0.75, weight 0.1)
   +1.875 / vega; weighted -0.375 rupees at that strike and the mirror image, +0.375, 100 below. If the allowance
   there is 0.35, l = 0.025: a small "lower strikes stronger" reading from arithmetic alone.
3. **A buyer, not a seller.** A fund buys 26,000 calls for an event; their IV rises 0.5 points with OI UP. The card
   says seller pressure at higher strikes. No seller is closing anything.
4. **Expiry afternoon.** Wing vega rounds to 0.00; the 100-point band disappears; quality halves; the remaining
   50-point band has spread / vega of several volatility points, so nothing clears the allowance.

#### 5.8 Verdict

Arithmetic VERIFIED (with the two conservative noise simplifications). Interpretation MISLEADING as labelled, though
the documents disclose the limits. Practically almost inert on the measured day. Severity MEDIUM. Outcome test: none.

---

### 6. D. The six microstructure models

#### 6.1 What exists in the repository

Searched `apex/`, `research/`, `tests/`, `output/` and `docs/` for each name.

| Model | In the 19-21 December work (docs 148-162, `summit*.py`, `insight*.js`, `research/audits/doc148-162`, `research/design157`) | Anywhere else |
|---|---|---|
| Almgren-Chriss | No | No |
| Avellaneda-Stoikov | No | No |
| Kyle's lambda | Named once, as NOT claimed (docs/162 line 373) | Yes, from 8 November: `apex/quant/micro.py:105-123` (rolling least squares through the origin of price change on signed volume, 120 updates), fed in `apex/engine/quantview.py:67, 158-168` for the future, shown as pre-trade item 27 (`apex/engine/weather.py:59, 896`; `apex/conductor/search.py:67`). |
| Square-root impact | No | No |
| Glosten-Milgrom | No | No |
| Roll's spread | No | No |

Related things that do exist, all older: snapshot Cont OFI and a weighted mid on the future
(`apex/engine/edge.py:127-150`); OFI in the Forecast Lab (`apex/forecast_lab/core.py:667-673`); book imbalance,
approximate OFI (`apex/engine/indicators.py:1193-1204`); Lee-Ready on snapshots (`apex/engine/flow.py:92-103`,
`apex/engine/ideas/i06_aggressors.py`). `apex/engine/trade_conviction.py:110, 125` labels a hand-written score
"Kyle's Lambda & OFI proxy" and "Hawkes"; no lambda or Hawkes process is estimated there, the names are decoration.

Notes on the existing Kyle estimate: the trade sign is "last price at or above the PREVIOUS midpoint"
(`quantview.py:165`), a crude rule; the future on this feed trades about four lots per ten seconds with a 5.5-point
spread, so the regression is fed very little; no standard error is kept; nothing uses the value in a decision.

So the six models the owner supplied were, in the work under audit, neither implemented nor used. The Advanced
Entry cost step walks the five visible levels (Document 162 section 07), which is a direct book read, not one of
these models.

#### 6.2 Each model, and whether it belongs here

The owner buys options, all-in, once, taking liquidity, and later sells once. Measured on 21 December the order is
about 700 to 1,000 units while the money contract trades about 24,000 to 36,000 units a second. That fact decides
most of what follows.

**Roll (1984).** *A simple implicit measure of the effective bid-ask spread in an efficient market.* Journal of
Finance 39(4), 1127-1139.
- Idea: with a constant spread s and trades bouncing between bid and ask, successive price changes are negatively
  correlated, and s = 2 x sqrt(-cov(dp_t, dp_t-1)).
- Assumptions: efficient value, constant spread, buys and sells equally likely and independent, trades carry no
  information.
- Needs: a sequence of trade prices. Here: last price at about 1.6 packets a second, many trades per packet. The
  quoted spread and five levels are observed directly, which Roll's world did not have.
- Estimation: rolling covariance of last-price changes over a few minutes; a few microseconds.
- Fails when: the covariance is positive (trending minutes: the estimate is undefined); prices are sampled, not
  every trade.
- Where it could help: only as a cross-check. If the Roll figure from last prices is far ABOVE the quoted spread,
  trades are happening away from the displayed quotes (stale or flickering quotes), and the paper fill "at the ask"
  is optimistic. It is not needed to price the exit: the five-level sweep already does that better.
- Validate: on tapes, compare Roll's figure, the quoted spread and the sweep cost for the all-in quantity, by
  minute; it earns a place only if it flags minutes where the sweep cost was later worse than quoted.

**Square-root impact law.** Torre (1997), *BARRA Market Impact Model Handbook*; Almgren, Thum, Hauptmann, Li (2005),
*Direct estimation of equity market impact*, Risk 18(7), 58-62; Toth, Lemperiere, Deremble, de Lataillade,
Kockelkoren, Bouchaud (2011), *Anomalous price impact and the critical nature of liquidity in financial markets*,
Physical Review X 1, 021006; for options, Toth, Eisler, Bouchaud (2016), *The square-root impact law also holds for
option markets*, arXiv:1602.03043 (size measured in vega; exponents 0.40 to 0.43).
- Idea: the average price move caused by a parent order of size Q is about Y x sigma_day x sqrt(Q / V_day), Y of
  order one.
- Assumptions: an order worked over time, small against daily volume; an empirical regularity, not a theorem.
- Needs: daily volume and daily volatility of the contract. Both are on the tape.
- Here, 21 December, 25600 CE: V_day = 6.7 x 10^8 units, Q = 1,000. sqrt(Q / V) = 0.0012. Even with a daily
  premium range of Rs 30 that is about Rs 0.04, under one tick and under the half-spread of about Rs 0.10. For this
  size the cost is the spread plus the visible levels walked, and the law adds nothing.
- Where it matters, and it matters a great deal: the compounding reports. Document 126 carries a paper account to
  crores, all-in. At Rs 1 crore the order is about 100,000 units against a best bid of about 1,000 and five levels
  of about 12,000; at Rs 10 crore, a million units. There the visible book is exhausted many times over and the
  square-root law (or simply the absence of that much liquidity at the quote) governs the fill. Any compounded
  all-in figure needs a size-dependent cost of this kind before it means anything. That is the one place in this
  system where this model would change a conclusion.
- Fails when: the order is a single sweep rather than a worked order (then the book walk is the right model); near
  expiry, where "daily volatility" of a premium is not stable.
- Validate: cannot be validated on paper fills. It needs real executions of increasing size, or at minimum a
  replay of the five-level book at each historical fill for the size the compounded account would have had.

**Kyle (1985).** *Continuous auctions and insider trading.* Econometrica 53(6), 1315-1335.
- Idea: price change = lambda x net signed order flow; lambda is the inverse of depth.
- Assumptions: one informed trader, noise traders, competitive risk-neutral market makers, linear pricing.
- Needs: signed volume and price changes. Here: volume steps signed by the snapshot rule; adequate for the options
  (heavy volume), poor for the future on this feed.
- Estimation: regression of midpoint change on signed volume per interval (say 5 s over 5 minutes), with an
  intercept and a standard error; microseconds per update. For an option, regress the part of the premium change
  NOT explained by the index move (premium change minus delta times forward change), otherwise lambda only measures
  how fast the index moved.
- Fails when: signs are misclassified (bulk snapshots), flow and price are both driven by a third thing (the
  index), or the window holds few trades.
- Where it could help: as a liquidity gauge, not a direction signal. A high lambda (price moves a lot per unit of
  signed flow) marks a thin book: the exit will cost more than the quote suggests and moves are easier to reverse.
  It could scale the friction term F in Advanced Entry and the "enough size" test before a Pressure exit.
- Validate: on tapes, does lambda in one five-minute window predict the sweep cost of the all-in quantity, or the
  reversal rate of 30-second moves, in the next window, day after day? If the rank correlation is not stably
  positive, drop it.

**Glosten and Milgrom (1985).** *Bid, ask and transaction prices in a specialist market with heterogeneously
informed traders.* Journal of Financial Economics 14(1), 71-100.
- Idea: the spread exists because some traders know more; the ask is the expected value given that someone buys.
  More suspected informed trading means a wider spread.
- Assumptions: unit trades arriving one at a time, competitive risk-neutral market maker, a fixed share of informed
  traders.
- Needs, to estimate the informed share: a signed trade sequence (the PIN approach of Easley, Kiefer, O'Hara,
  Paperman 1996, Journal of Finance 51(4), 1405-1436). Here: not available at trade level, so the parameter cannot
  be estimated credibly.
- What transfers: the intuition only. Market makers widen spreads and thin the top level when they fear a move. So
  the spread in ticks against its own norm for that contract and time, and the best-level size against its norm,
  are a cheap "the dealers are nervous" gauge. It says a move may be coming, not which way, and it says the buyer is
  about to pay more to get in and out.
- Fails when: the spread is pinned at one tick (cheap far strikes) and carries no information; near expiry.
- Validate: on tapes, does a widened spread or thinned top level predict a larger ABSOLUTE index move over the next
  one to five minutes, after allowing for recent volatility? Direction is not claimed and should not be tested.

**Avellaneda and Stoikov (2008).** *High-frequency trading in a limit order book.* Quantitative Finance 8(3),
217-224.
- Idea: a market maker with inventory q quotes around a reservation price r = mid - q x gamma x sigma^2 x (T - t),
  with a total spread gamma x sigma^2 x (T - t) + (2 / gamma) x ln(1 + gamma / k); fills arrive at a rate that decays
  with distance from the mid.
- Assumptions: the user posts two-sided limit orders continuously, holds and manages inventory, exponential
  utility, Poisson fills.
- Here: the owner posts nothing, holds one long position and takes liquidity. The model does not apply, and no
  parameter of it (risk aversion, fill decay) can be estimated from this system because it has no passive orders.
- What little transfers: (1) an explanation, not a tool: dealers lean their quotes to shed inventory, so a lopsided
  option book often reflects the dealer's position, not information. That is one reason book imbalance in options
  has no edge here. (2) If the owner ever chose to EXIT with a resting offer instead of hitting the bid, the
  fill-rate-against-distance idea would be the right frame, but the paper engine has no queue model to test it.

**Almgren and Chriss (2000/2001).** *Optimal execution of portfolio transactions.* Journal of Risk 3(2), 5-39.
- Idea: split a large order over time to balance impact cost against the risk of waiting; the remaining position
  follows x(t) = X x sinh(kappa (T - t)) / sinh(kappa T), with kappa rising with risk aversion and volatility and
  falling with temporary impact.
- Assumptions: an order large against the market, linear temporary and permanent impact, a random-walk price.
- Here: the order is under 3 % of ONE SECOND of volume in the money contract. There is nothing to schedule.
- What transfers: one conclusion. When the risk of waiting is far larger than the cost of crossing, the optimal
  schedule is "all at once". With Document 162's own numbers: 975 units, best bid 113.95 showing 390, say the rest
  one tick lower. Sweeping costs 585 x 0.05 = about Rs 29. Waiting two seconds for the top level to refill risks a
  one-standard-deviation move of roughly Rs 0.5 a unit (the one-minute standard deviation of the premium was Rs 3.6
  to 5.0 on the tape), about Rs 500 on 975 units. So an immediate sweep priced across the visible levels is the
  correct treatment, and valuing the whole exit at the best bid overstates it by a few paise a unit (Document 162
  section 06: 159.2833 swept against 159.30 quoted). The model becomes relevant only if the capital grows a
  hundredfold.

#### 6.3 Summary

| Model | Applies to this buyer? | Useful role | Priority |
|---|---|---|---|
| Roll | Marginally | Cross-check for quotes that are not where trades happen | Low |
| Square-root impact | Not at Rs 1 lakh; decisively at crores | Honest cost in every compounded figure | High, for the reports only |
| Kyle | Yes, as a liquidity gauge | Scale friction and the size test; never a direction | Medium, research |
| Glosten-Milgrom | Intuition only | Spread and top-size widening as a "move risk and cost" gauge | Medium, research |
| Avellaneda-Stoikov | No | None, except explaining why option book imbalance is uninformative | None |
| Almgren-Chriss | No | Confirms: sweep at once, price the sweep | None |

---

### 7. E. Two proposals (not implemented, not tested, no profit claimed)

Both are research items. Each must pass the owner's own tape-first rule before anything is built, and the earlier
negative results make success unlikely for the first one; I say so plainly.

#### 7.1 (i) Are option sellers closing under pressure, right now?

**Prior evidence against it.** docs/131 tested "trapped writers" as a forecast and it reversed on held-back days.
So this is proposed only as an in-trade description ("is covering happening while I hold?"), with a pre-written
rejection test, not as an entry rule.

**Idea.** A seller closing a short option must BUY it. Three things then happen together in that contract, and all
three are observable at one-minute resolution: open interest falls, the premium rises by more than the index move
explains, and the volume is mostly at the offer. A long holder selling out also lowers OI, but the premium falls
relative to the index move and the volume is at the bid. Using only the wing-volatility change (the current factor)
or only OI (the current OI factor) cannot separate these; the conjunction can, roughly.

**Inputs (all already in the engine).**
- OI per contract from the quote stream, once a minute (`snap["oi"]`, kept in `oi_hist`).
- Premium midpoint, delta, gamma, theta per contract (`self.greek`), and the option-implied forward (`self.fwd`).
- Signed volume per contract: `flow.agg_b`, `flow.agg_s` (snapshot Lee-Ready), or the raw `ttq` steps.
- Spread per contract.

**Formula, per contract c and exchange minute m (the minute between two OI updates).**

```
dOI_c   = OI_c(m) - OI_c(m-1)
expl_c  = delta_c * dF + 0.5 * gamma_c * dF^2 + theta_c * 1 minute            dF = forward change in the minute
resid_c = (mid_c(m) - mid_c(m-1)) - expl_c                                    rupees not explained by the index
A_c     = (buy volume - sell volume) / (buy volume + sell volume)             in [-1, 1], from the minute's volume
close_c = max(0, -dOI_c) / OI_c(m-1)                                          share of open contracts closed
cover_c = close_c * clip(resid_c / spread_c, 0, 3) * max(0, A_c)              shorts buying back
exitl_c = close_c * clip(-resid_c / spread_c, 0, 3) * max(0, -A_c)            longs selling out
```

Side total for calls: COVER_CE = sum over out-of-the-money and at-the-money calls of w_c * cover_c with
w_c = OI_c(m-1) * mid_c (rupees at stake), divided by the sum of w_c. The same for puts. Report the two numbers and
their three-minute sum. Use `resid` at a fixed contract, so the smile-travel artefact of the current factor does not
arise (the index move is removed through delta and gamma, not by comparing strikes).

**Pseudocode.**

```
on each change of the OI field for the watched strikes (once a minute):
    for c in calls and puts within 6 strikes of the money:
        if quote stale or OI missing at either end: skip c
        compute dOI, expl, resid, A, close, cover, exitl
    COVER_CE, COVER_PE, EXIT_CE, EXIT_PE = weighted sums
    publish the four numbers with the count of contracts used and the minute they describe
```

Cost: about 26 contracts once a minute; negligible.

**Failure modes.** OI is net within the minute (docs/131 line 77), so covering offset by new writing is invisible.
The volume sign is a snapshot approximation. Spreads and rolls move OI at two strikes at once. A volatility event
lifts `resid` everywhere without any covering (check that `A` and `close` are also present). The information is up to
a minute old plus dissemination delay.

**Validation, written before looking.** On the tapes (the `research/oiregime13dec` panel already holds minute OI by
strike), for every minute compute COVER on the side of the last five-minute index move. Compare the option's
bid-to-bid change over the next 3 and 10 minutes between high-COVER minutes and control minutes MATCHED on the same
past five-minute index move and the same time to expiry. Discovery on the first half of the days, frozen, then the
held-back half.

**What rejects it.** No difference from matched controls on held-back days; or a sign that flips between halves; or
a difference that disappears once the past index move is matched (which would mean it is only momentum again, as
docs/131 found for every OI reading). Given docs/131, rejection is the likelier outcome, and then the right action
is to remove the seller-pressure card rather than replace it.

#### 7.2 (ii) Bounce or continuation?

**Idea.** After a push (an "impulse"), price pulls back. Two measurable things differ between a pause and a real
turn: how much signed order flow the pullback needed per point, compared with the impulse; and whether the option
premium gave back as much as the index move implies.

**Inputs.** Depth snapshots (five levels, about every 1.7 s) for the selected option and the money pair; best quotes
at about 1.6 per second; volume steps; delta and gamma; the option-implied forward. Use the forward, not the future:
on this feed the future is thin and its quote is wide.

**Snapshot multi-level order-flow imbalance, option c, between consecutive depth snapshots n-1 and n.** Match levels
by PRICE, not by position:

```
for the bid side:  e_bid = sum over prices p of [ q_n(p) - q_(n-1)(p) ] for p at or above the lower of the two fifth-best bids
                   (a price present in only one snapshot counts with its full size, signed + if new, - if gone)
for the ask side:  e_ask likewise, for p at or below the higher of the two fifth-best asks
OFI_n = (e_bid - e_ask) / average visible size over the last minute
```

This is the Cont-Kukanov-Stoikov construction applied per snapshot to a five-level window; restricting to the price
range seen in both snapshots stops a level sliding in or out of the window from being counted as flow.

**Leg measures.** Define legs on the forward with a threshold tied to recent range (for example a reversal of 0.35 of
the last five-minute range ends a leg). For the impulse leg I and the pullback leg P:

```
flow_per_point(L) = | sum of OFI_n over L, summed over the money call (+) and money put (-) | / | forward change over L |
flow_ratio        = flow_per_point(P) / flow_per_point(I)
resp(L)           = (premium change of the held option over L) / (delta * dF + 0.5 * gamma * dF^2 over L)
resp_gap          = resp(P) - 1          negative = the premium fell LESS than the index move implies
depth_ratio       = signed aggressive volume over P / signed aggressive volume over I     (from the volume steps)
```

Reading: a pullback on little flow per point (flow_ratio well under 1), with the premium holding up (resp_gap
negative) and small opposing aggressive volume, looks like a pause. A pullback that needs as much flow per point as
the impulse did, with the premium falling by more than delta implies (volatility offered as well), looks like a
turn. Combine as a simple score only after each part has been checked alone:

```
bounce_score = z(-log flow_ratio) + z(-resp_gap) + z(-depth_ratio)      z = standardised on discovery days
```

**Pseudocode.**

```
maintain leg state on the forward (impulse, pullback) with the range-scaled threshold
on each depth snapshot: update OFI_n for the money call, money put and the held option
on each quote: update premium, forward, signed volume
when a pullback leg is in progress and at least 15 s old:
    compute flow_ratio, resp_gap, depth_ratio; publish them with the number of snapshots in each leg
    if fewer than 8 snapshots in either leg: publish "too few observations"
```

Cost: three contracts, one small sum per snapshot; negligible.

**Failure modes.** Snapshot aliasing is severe: about ten books' worth of volume trades per ten seconds in the money
contracts, so OFI from snapshots 1.7 s apart misses most events; it may carry no information at all (the result in
section 3.3 is a warning). Dealers re-quote options off the index, so option-book changes may only echo the index.
The response ratio is unstable for small dF (require |dF| above a floor). On expiry afternoons gamma makes the
quadratic approximation poor. Leg definitions add a free parameter.

**Validation, written before looking.** On the tapes, label each pullback by outcome: "continuation" if the impulse
extreme is exceeded before the pullback extends by a further 0.5 of the impulse; "turn" otherwise. Baseline model:
impulse size, pullback size, durations, time to expiry (no book data). Test whether adding flow_ratio, resp_gap and
depth_ratio one at a time improves out-of-sample discrimination (area under the curve) on held-back days.

**What rejects it.** An improvement under about 0.02 in area under the curve, a sign that flips between days (the
docs/18 pattern for every book measure so far), or an effect that vanishes when legs are redefined with a
neighbouring threshold. If only resp_gap survives, keep only that: it needs no order-book data.

---

### 8. Findings, with severity

| # | Severity | Finding | Where | Minimal example |
|---|---|---|---|---|
| F1 | HIGH (reliance; display only) | The 30-point "order flow" factor is a ten-second two-point difference of five-level imbalance gated by the price move. It is not order-flow imbalance, cannot see anything between its endpoints, and on the 21 December tape describes the last ten seconds (corr +0.40) and not the next 10-180 s (corr within +/-0.012; hit rates 0.49-0.51). Queue change agreed with the price move in only 42-50 % of cases. Earlier owner studies found no edge in the same family and are not cited. No outcome test exists. | `insight-flows.js:100-108, 110-167`; `insight-model.js:5, 41`; docs/18:44-45; `i06_aggressors.py:20` | Section 3.6 example 1 |
| F2 | MEDIUM | Depth is subscribed around the start-of-day band centre, not the money, so ITM hero contracts can have no depth for long stretches; three of seven peers and sometimes the selected contract drop out. | `feed_breeze.py:487, 746-757`; `engine_main.py:2005-2015` | 21 Dec before 10:14:44: ATM-2 depth present 0.9 % of seconds, ATM-1 20.5 % |
| F3 | MEDIUM | The grade requires the best bid ALONE to show the whole all-in quantity. On 21 Dec that held in 42-52 % of seconds for the money contracts (32-45 % first ITM) while five levels held 6-10 times the order. The grade would flicker to "Insufficient evidence" about half the time. | `insight-flows.js:116-121`; `insight-model.js:41, 100` | ATM call: best bid / quantity median 0.79 |
| F4 | MEDIUM | The OI factor's direction is an untested convention that the owner's own tape work contradicts; it uses no price or volatility to tell buyers from writers; its information is 1.5 to 4 minutes old; it ignores the one-minute OI already in the quote stream. | `insight-flows.js:192-231`; docs/131:12-25, 74, 189, 253-262; `tapes3dec/bench.py:33` | Section 4.4 example 1 |
| F5 | MEDIUM | "Seller pressure" compares fixed strikes, so a plain index move along a curved smile creates a reading. On the tape 77 % of non-zero readings opposed the same minute's futures move; the reading was non-zero 7.7 % of the time and worth at most 3.35 of 8 points. The label claims more than the data can show. | `insight-flows.js:245-297` | Section 5.7 example 1 |
| F6 | LOW | Combined noise is the weighted mean of leg noises, not sqrt(1 / sum of weights), and wing and centre noise add linearly. Conservative. | `insight-flows.js:258-263, 267` | Two equal legs, noise 0.2 each: code 0.2, correct 0.141 |
| F7 | LOW | Chain history is cleared after a 200 s gap; polls are ~99 s apart, so one missed poll (198-208 s) is on the boundary. Call and put chains are two separate requests. | `insight-flows.js:47`; `feed_breeze.py:648-654` | Gap 199 s keeps history, 201 s clears it |
| F8 | RESEARCH | Data already available and unused by the new factors: last traded quantity (not even stored), one-minute OI per contract, signed aggressive volume, the "pulled" classes and the per-contract "book leads price" score. | `feed_core.py:7, 212-219`; `flow.py:25-30, 92-103, 193-199`; `engine_main.py:2794-2803` | - |
| F9 | LOW | None of the six named models was implemented in the audited work. The older Kyle lambda runs on a future that trades about four lots per ten seconds on this feed, with a crude sign rule, and feeds no decision. Labels such as "Kyle's Lambda proxy" and "Hawkes" in `trade_conviction.py` are names on hand-written scores. | `quant/micro.py:105-123`; `quantview.py:158-168`; `trade_conviction.py:110, 125` | - |
| F10 | RESEARCH (reports) | No size-dependent cost exists anywhere. At Rs 1 lakh it does not matter (order under 3 % of one second's volume). In compounded all-in figures that reach crores it decides the result. | Section 6.2, square-root law | Rs 1 crore = about 100,000 units against about 12,000 visible on five levels |

#### Trying to break my three strongest findings

- **F1.** Could the factor still be predictive and one day simply be unlucky? Yes for a small effect: with about 500
  independent samples I cannot exclude an edge under about four percentage points. But three independent earlier
  studies on 6, 31 and 37 days reached the same answer for the same family, and the telescoping property (section
  3.2) is algebra, not data. The finding stands as "unvalidated, with evidence against", not as "proven useless".
- **F2.** Could the heroes always have depth through another path? The registry adds a depth token only when
  `add_options` is called with that strike inside centre +/- 3 (`feed_core.py:60-70`, `feed_breeze.py:487`), and the
  tape shows no depth packets for 25,500 and almost none for 25,550 until the re-centre. Stands.
- **F5.** Could the opposite-sign result come from my approximations (index instead of the engine's reference for
  "nearest strikes", 5-second grid, one day)? The size could differ; the direction follows from convexity of the
  smile under a fixed-strike comparison and does not depend on those choices. I state it as measured on one day
  with my own re-implementation, not the engine's published values. Stands with that limit.

---

### 9. Claim ledger, Document 162 sections 16 (flow, OI) and 17 (seller pressure)

| # | Claim in Document 162 | Verdict | Basis |
|---|---|---|---|
| 16-1 | "The selected option gets 12 points, other contracts in the canonical eight share 10.5 and futures get 7.5." | VERIFIED | `insight-flows.js:141, 153, 157`; budget 30 in `insight-model.js:5` |
| 16-2 | "Remove the target from the peer pool." | VERIFIED | `insight-flows.js:143-146` |
| 16-3 | "Over about ten seconds, combine changes in quantity and order-count imbalance in a 60/40 proportion." | VERIFIED WITH LIMITATIONS | Line 103; window is 10.0-11.0 s; it is a difference of two instants, not an accumulation over the window |
| 16-4 | "Require the bid and midpoint to follow." | VERIFIED | Lines 104-105. On the tape this condition agrees with the queue change in under half of price moves, so it selects, it does not confirm |
| 16-5 | "A bounded response scales with pressure and the smaller price move relative to spread." | VERIFIED | Lines 106-107 |
| 16-6 | "An opposite premium reverses direction." | VERIFIED | Line 152; but this counts the same index move again (own/peer correlation +0.46 to +0.48) |
| 16-7 | "A displayed order can be cancelled. Order counts are neither verified people nor identified fills." | VERIFIED (accurate caveat) | Section 2 |
| 16-8 | "Missing target depth leaves peers visible but withholds the overall score." | VERIFIED | `insight-flows.js:120-121, 158-166`; `insight-model.js:41` |
| 16-9 | "The full-quantity best-bid test is stricter than a multi-level sweep." | VERIFIED WITH LIMITATIONS | True; unstated that it fails about half the time on a liquid day (F3) |
| 16-10 | Heading "Order flow" for this factor | MISLEADING | Not order-flow imbalance in any published sense (section 3.2); Document 161 calls it "Queues", which is fairer |
| 16-11 | Implied: the eight-option peer set is available | PARTIALLY VERIFIED | Depends on the band centre (F2) |
| 16-12 | "Compare up to 21 fixed strikes across two distinct same-expiry receipts around the market centre." | VERIFIED | `insight-flows.js:31-56, 172-190, 195-199` |
| 16-13 | "Require the centre plus two other matched strikes." | VERIFIED | Lines 177-179, 189 |
| 16-14 | "Net within each side before normalizing by its starting OI." | VERIFIED | Lines 181-183, 211 |
| 16-15 | "Relative call reductions and put additions support calls." | VERIFIED as coded; the rule itself is IMPLEMENTED BUT UNVALIDATED and contradicted by docs/131 and the 3 December bench | Line 211 |
| 16-16 | "Calls and puts share one saturation scale." | VERIFIED | Lines 212-214 |
| 16-17 | "Coverage uses matched count divided by 21 and decays after 90 seconds. Reject stale data beyond 135 seconds." | VERIFIED | Lines 33, 41, 215 |
| 16-18 | "A 21-strike panel cannot observe every roll. Changes outside the band, hedges and who initiated a trade remain unknown." | VERIFIED (accurate caveat) | Section 4.3 |
| 16-19 | "Test the impact of a moving centre on an otherwise unchanged chain." | VERIFIED WITH LIMITATIONS | Unchanged chain reads zero; matched count can change between polls |
| 17-1 | "The current calculation uses up to ten CE and PE observations at five strikes." | VERIFIED | Lines 253-257, 291 |
| 17-2 | "Match the same contracts about one minute apart." | VERIFIED WITH LIMITATIONS | Lines 239, 246; after the ATM strike moves, the 100-point band is unmatched for a minute (the test `changedATM` shows quality 0.5) |
| 17-3 | "Each strike combines the two IV changes by inverse squared quote uncertainty, using spread and positive vega." | VERIFIED WITH LIMITATIONS | Lines 241, 258-263; combined uncertainty is not the statistically correct one (F6) |
| 17-4 | "Remove the common ATM change, translate wing changes into approximate premium exposure, and apply a spread allowance." | VERIFIED | Lines 265-268 |
| 17-5 | "The symmetric distances of 50 and 100 points own four points each." | VERIFIED | Lines 272-275 |
| 17-6 | "An absent leg reduces quality. An unmatched distance earns no weight." | VERIFIED | Lines 263, 274-275 |
| 17-7 | "The short-strangle interpretation and iron-condor comparison describe the same legs. Only the relative wing calculation contributes points." | VERIFIED | Lines 285-289 |
| 17-8 | "The previous narrow comparison could disappear when the ATM strike moved." (implying the new one does not) | PARTIALLY VERIFIED | Half the factor still disappears for a minute after each ATM change |
| 17-9 | "A change in skew can reflect hedging, demand, expiry effects, quote noise or changes in the fitted forward." | VERIFIED (accurate), INCOMPLETE | Omits the largest one: the index moving along a curved smile at fixed strikes (section 5.4) |
| 17-10 | "Aggregated IV, OI and depth cannot identify seller inventory, strategy ownership, fear or forced covering." | VERIFIED | Section 5.6 |
| 17-11 | "No calibrated dealer inventory, Kyle impact coefficient or classification of actual multi-leg positions is claimed." | VERIFIED | Section 6.1 |
| 17-12 | The name "Relative seller pressure" / "seller-risk proxy" | MISLEADING | The quantity is a fixed-strike wing-volatility change; on the tape it mostly opposed the same minute's move |
| 17-13 | "Check correlation with the queue factor." | UNVERIFIABLE WITHOUT A FUTURE TEST (not done by ChatGPT) | No such check exists in the repository |
| - | Any outcome test for the three factors | INSUFFICIENT EVIDENCE: none exists | docs/157 line 65, docs/161 lines 115, 195 |

---

### 10. What I could not verify

- NSE's official statement of how often open interest is disseminated: the NSE archive did not answer. The
  one-minute cadence is measured from the tape and matches docs/131.
- Any official ICICI Breeze statement of depth update frequency: none found. The 0.6 per second figure is measured.
- The engine's published IV and vega on 21 December: I recomputed them with my own Black-76 on the same conventions
  (calendar time to 15:30, `apex/greeks.py:43-47, 159`), using the index for "nearest strikes". Levels may differ
  slightly; the conclusions drawn do not depend on that.
- More than one day. Every tape figure is 21 December only, the day before expiry, a falling session.
- Live behaviour of the new panel: it has not yet run in a session.
- Authorship of the older files (`flow.py`, `quant/micro.py`, `trade_conviction.py`): from before 19 December; I did
  not attribute them.

---

### 11. References

- Almgren, R., Chriss, N. (2000/2001). Optimal execution of portfolio transactions. Journal of Risk 3(2), 5-39.
- Almgren, R., Thum, C., Hauptmann, E., Li, H. (2005). Direct estimation of equity market impact. Risk 18(7), 58-62.
- Avellaneda, M., Stoikov, S. (2008). High-frequency trading in a limit order book. Quantitative Finance 8(3),
  217-224.
- Bollen, N., Whaley, R. (2004). Does net buying pressure affect the shape of implied volatility functions? Journal
  of Finance 59(2), 711-753.
- Cont, R., Kukanov, A., Stoikov, S. (2014). The price impact of order book events. Journal of Financial
  Econometrics 12(1), 47-88. arXiv:1011.6402.
- Derman, E. (1999). Regimes of volatility. Risk 12(4), 55-59.
- Easley, D., Kiefer, N., O'Hara, M., Paperman, J. (1996). Liquidity, information, and infrequently traded stocks.
  Journal of Finance 51(4), 1405-1436.
- Garleanu, N., Pedersen, L., Poteshman, A. (2009). Demand-based option pricing. Review of Financial Studies 22(10),
  4259-4299.
- Glosten, L., Milgrom, P. (1985). Bid, ask and transaction prices in a specialist market with heterogeneously
  informed traders. Journal of Financial Economics 14(1), 71-100.
- Gould, M., Bonart, J. (2016). Queue imbalance as a one-tick-ahead price predictor in a limit order book. Market
  Microstructure and Liquidity 2(2), 1650006. arXiv:1512.03492. (Journal details from memory; the arXiv record was
  checked.)
- Kyle, A. (1985). Continuous auctions and insider trading. Econometrica 53(6), 1315-1335.
- Lee, C., Ready, M. (1991). Inferring trade direction from intraday data. Journal of Finance 46(2), 733-746.
- Roll, R. (1984). A simple implicit measure of the effective bid-ask spread in an efficient market. Journal of
  Finance 39(4), 1127-1139.
- Stoikov, S. (2018). The micro-price: a high-frequency estimator of future prices. Quantitative Finance 18(12),
  1959-1966.
- Torre, N. (1997). BARRA Market Impact Model Handbook. BARRA Inc., Berkeley.
- Toth, B., Lemperiere, Y., Deremble, C., de Lataillade, J., Kockelkoren, J., Bouchaud, J.-P. (2011). Anomalous
  price impact and the critical nature of liquidity in financial markets. Physical Review X 1, 021006.
- Toth, B., Eisler, Z., Bouchaud, J.-P. (2016). The square-root impact law also holds for option markets.
  arXiv:1602.03043.
- Xu, K., Gould, M., Howison, S. (2019). Multi-level order-flow imbalance in a limit order book. Market
  Microstructure and Liquidity 4(3-4), 1950011. arXiv:1907.06230.

Web pages consulted for the references and for the cadence question: arxiv.org/abs/1011.6402;
arxiv.org/abs/1907.06230; arxiv.org/abs/1512.03492; arxiv.org/abs/1602.03043;
ideas.repec.org/a/taf/quantf/v18y2018i12p1959-1966.html; pypi.org/project/breeze-connect (depth payload: five levels
with order counts; no update frequency stated). Journal volume and page details for the older papers (Roll, Kyle,
Glosten-Milgrom, Lee-Ready, Almgren-Chriss, Avellaneda-Stoikov, Bollen-Whaley, Garleanu et al., Derman, Easley et
al., Toth et al. 2011, Almgren et al. 2005, Torre) are given from memory and were not re-checked online.


---

# Appendix A09: Consolidated score, UI and entry journal

## A09 | The consolidated LIVE score, feature dependence, UI, commentary and the entry journal

Auditor 9 of 10. Read-only. Nothing under `D:\ApexOptions` was changed, no project code (Python or Node) was run, the application was not started.
My own scratch scripts (no project imports) are beside this file: `a09_cases.py` (hand re-implementation of the score arithmetic on invented inputs), `a09_depth.py` (top-of-book size versus all-in quantity from the saved Doc 162 evidence CSV), `a09_journal.py` (fields in the 21 Dec paper journal).

Files read in full: `apex/static/insight-model.js` (211 lines), `insight-flows.js` (328), `insight-levels.js` (517), `insight-stocks.js` (216), `insights.js` (366), `insights.css` (147), `apex/engine/alignment.py`, `apex/engine/dashboard_evidence.py`, diff of `index.html` and `gateway.py` against HEAD, docs 157, 160, 161, 162. Read in part: `engine_main.py` (heroes, trades publication, attach_quotes call), `paper.py` 1455-1470, `research/design157/*.cjs` (grep for cases and thresholds only), `research/audits/doc162/evidence/*`. Screenshots viewed: `output/design/Apex_Live_Score_Ledger.png`, `Apex_Live_Evidence_desktop.png`, `Apex_Live_Evidence_mobile.png`, `Apex_Option_Swings_desktop.png`, `Apex_AVWAP_Score_Example.png`, `research/audits/doc153/screens/ticks1366.png`, `research/audits/doc152/screens/sample-mobile.png`.

---

### 0. Summary of findings

| # | Severity | Finding | Where |
|---|---|---|---|
| F1 | HIGH (validation gap) | The score has never been compared with a trade outcome. Every scoring file was last written between 22:00 and 22:25 on 21 Dec, after the close. No engine code reads or stores it. Weights, saturation scales and all five thresholds are design choices with zero fit to history. | `insight-*.js` mtimes; grep shows `ApexEvidence` only in `apex/static`, docs and `research/design157` |
| F2 | HIGH (design) | A strong grade ("Well supported" or "Poorly supported") needs five things at once: 75 covered points, best bid large enough for the whole all-in order, the selected pair's ordered 15m/5m/1m AVWAP sequence complete and agreeing right now, dominant side > 3 x (weaker + missing), and the whole interval beyond +/-35. In practice the grade will read "Insufficient evidence" or "Mixed" nearly all the time. It is a near-constant, so it carries almost no information for the trader. | `insight-model.js` 38-44, 100-103; `insight-levels.js` 377-408; `insight-flows.js` 116-122 |
| F3 | HIGH (design) | Double counting is bounded but not removed. One futures move of +20 points lifts AVWAP (9 instruments), stocks, order flow (9 instruments), structure and usually OI and skew. In my hand-worked case it produces P 45.5, N 0, conflict 0 % from a single driver. The screen presents that as six agreeing factors. | case (a) below |
| F4 | HIGH (fitness for purpose) | The entry journal lives only in one browser tab's `sessionStorage` (lost when the tab closes), covers only trades the lead account took, stores computed points and not raw inputs, and is never written to the engine journal. It cannot support later attribution. Refused, blocked and vetoed signals are never recorded. | `insight-model.js` 121-151, 203-207 |
| F5 | MEDIUM | "Option not responding to the underlying", the exact failure Doc 162 names as the reason for the whole programme, produces no opposition in the score. A call whose bid does not move while futures rise 20 points still shows net +33 with zero against. | case (f); `insight-flows.js` 100-108 |
| F6 | MEDIUM | The evidence disappears for runners and for deep losers. A held strike more than two steps from the moving ATM leaves the published ten contracts, so the grade becomes "Insufficient evidence" for the rest of the trade. A held strike outside the canonical eight is capped at "Mixed". | `engine_main.py` 2005-2015 (`HERO_BAND = 2`); `insight-model.js` 93-100; `insight-levels.js` 380 |
| F7 | MEDIUM | Nominal weights are not the effective weights. AVWAP is a binary above/below state and spends most of its 15 points at any moment; order flow (30) and OI (12) use `tanh` of small changes and will normally sit near zero while counting as "covered". Support and resistance (15) can only reach full coverage if all 18 zone-sides are each tested five times inside 15 minutes; a realistic ceiling is about 4.5 to 7.5 points. | sections 1.3, 1.4 |
| F8 | MEDIUM | Whole score depends on a separate low-priority observer process. If it stalls for 3.5 s, AVWAP (15) and most of stocks drop out and the score is withheld, however healthy the main feed is. This is conservative and honestly labelled, but it makes availability fragile. | case (k); `insight-levels.js` 302-304; `insight-stocks.js` 40 |
| F9 | LOW | `insight-stocks.js` line 35 hard-codes `'2026-11-25'` and `'2026-12-21'`. They must match two constants in `apex/breadth_live.py` (lines 18-19). Updating the weights in Python without editing the JavaScript silently switches breadth to the 14-name fallback with a message blaming the candle feed. | `insight-stocks.js` 35 |
| F10 | LOW | The showcase screenshots in docs 157 (taken 20:34) predate the final scoring code (22:25) and show an older formula (14/50 stocks, AVWAP +13.5/15, flow 55/20/25). Only the ledger image (22:26) matches the final code. Every example shown is the all-factors-near-+100 case. | `output/design/*.png` mtimes |
| F11 | LOW (presentation) | Each factor card shows the unitless reading (for example "+100") at 21 px bold and the points in small grey text. An 8-point proxy at +100 looks as weighty as the 30-point factor at +96. Two-decimal scores ("+74.45") sit beside a real "73 %" probability and invite a percentage reading. | `insights.js` 190-196; desktop screenshot |

What was done well is in section 6.

---

### 1. Part 1: the consolidation

#### 1.1 The exact arithmetic, from code

`insight-model.js` lines 4-47.

Budgets (line 5-6): AVWAP 15, Nifty stocks 20, order flow 30, open interest 12, support and resistance 15, seller pressure 8. Sum 100.

For factor k with budget B, each factor module returns a signed reading `value` in [-100, +100], a `quality` in (0, 1], and optionally `overlap` (the smaller internal direction, in points).

```
points_k  = B_k * quality_k * value_k / 100                          (line 18)
overlap_k = clamp(overlap, 0, (B_k*quality_k - |points_k|) / 2)       (lines 21-22)
P += max(0,  points_k) + overlap_k                                    (line 34)
N += max(0, -points_k) + overlap_k
coverage += quality_k * B_k                                           (line 35)
M = 100 - min(100, coverage)
net = P - N ;  lo = net - M ;  hi = net + M
conflict  = 2*min(P,N)/(P+N)            (null when P+N = 0)
contested = (P+N) >= 30 and conflict >= 0.5
robust    = min(P,N) + M < max(P,N)/3
available = coverage >= 75 and essential and flow.quality > 0
counter   = AVWAP present and (selected pair's sequence sign) * net < 0
grade     = not available                               -> "Insufficient evidence"
            pending or contested or counter or not robust -> "Mixed"
            lo >= 35                                     -> "Well supported"
            hi <= -35                                    -> "Poorly supported"
            otherwise                                    -> "Mixed"
score shown = net if available else null ("—")
```

`essential` (lines 93-100 with `insight-flows.js` 116-122): exactly one published quote for the contract, a fresh depth record whose best-bid price matches the quote within Rs 0.011, a 10-second queue comparison for that same contract, and `min(quote bid size, depth bid size) >= quantity`. Quantity is the held units, or when flat `floor(capital / (lot * ask)) * lot`.

`pending` (line 103 and `insight-levels.js` 377-408): true unless the selected strike's call/put pair has a completed ordered sequence (opposite leg below its prior-session AVWAP for a whole earlier 15-minute sample and still on the latest one, own leg touched and reclaimed its line over a 5-minute sample, next 1-minute sample held and extended, pair still straddling now), and futures AVWAP points and the eight-option net both agree with it.

All of this matches Doc 162 section 18. Verdict on the description of the mechanics: VERIFIED.

#### 1.2 The document's example and where the "other 13.15 points" are

Rows read from `output/design/Apex_Live_Score_Ledger.png` and re-computed in `a09_cases.py`:

| Factor | For | Against | Missing | Covered but unspent |
|---|---:|---:|---:|---:|
| AVWAP (15) | 9.50 | 3.50 | 0 | 2.00 |
| Nifty 50 (20) | 12.00 | 0 | 8 | 0 |
| Order flow (30) | 28.92 | 0 | 0 | 1.08 |
| Open interest (12) | 12.00 | 0 | 0 | 0 |
| Support and resistance (15) | 1.44 | 1.49 | 6 | 6.07 |
| Seller pressure (8) | 4.00 | 0 | 0 | 4.00 |
| Total | 67.86 | 4.99 | 14 | 13.15 |

P - N = +62.87. Interval = +48.87 to +76.87. Conflict = 2 x 4.99 / 72.85 = 13.7 %. Robust: 4.99 + 14 = 18.99 < 67.86 / 3 = 22.62. Grade "Well supported". The arithmetic in Doc 162 is correct.

Algebra: for each factor, For + Against = |points| + 2 x overlap <= B x quality, so P + N <= coverage = 100 - M always. P + N + M = 86.85 here. The remaining 13.15 points are budget that was observed (covered) but not spent on either side, because a reading was below +/-100 or internally neutral. They are not missing and they are not conflict. The interval ignores them: it only lets the 14 missing points land on either side. So "possible range" assumes every observed reading is exactly right and only unseen ones can move. That is a much narrower statement than the word "range" suggests. Doc 162 says the interval "has no statistical coverage interpretation", which is accurate.

Note what this example needs: all 50 stocks moving at least 0.10 % the same way inside one minute, every one of nine order books at a reading of about +96, and a net open-interest change large enough to saturate across 21 strikes between two consecutive chain receipts. It is an arithmetic illustration, not a market state anyone should expect to see.

#### 1.3 Where the weights and scales come from

Nowhere in history. Doc 160: "These allocations are design choices, with no historical optimization or claim of improved returns." Doc 161: "The weights and scales are design choices and have no measured win-rate interpretation." The documents say so plainly, and Doc 162 section 18 repeats that +62.87 is not a win probability. That honesty is to ChatGPT's credit. The consequence still stands: 6 budgets, about 15 saturation constants and 5 grade thresholds, none of them tested against a single trade.

The six readings do not share a scale, so the budgets are not the real weights:

| Factor | How the reading saturates (code) | What +100 needs | Typical size (my judgement, unmeasured) |
|---|---|---|---|
| AVWAP 15 | Sign of price against each line, one-tick neutral band, no magnitude (`insight-levels.js` 277-297) | Price one tick beyond its lines on all nine instruments plus four completed sequences | Large most of the time; it is a state, not a change |
| Stocks 20 | Per-stock return clipped at 0.10 % (1 min), 0.20 % (prior 4), 0.316 % (prior 10) (`insight-stocks.js` 185-199) | All 50 names moving 0.10 % in one minute, about 25 index points | Small; first minute can spend at most 12 of 20 |
| Order flow 30 | `100 * tanh(2*force) * tanh(price move / spread)`, zero unless queue imbalance and bid moved the same way (`insight-flows.js` 100-108) | Imbalance change of about 1.0 or more on all nine books | Small; an imbalance shift of 0.25 gives 46 |
| Open interest 12 | `tanh(10 * relative net change)` between two consecutive chain receipts (212-214) | About 15-20 % net change in a minute or so | Near zero; a 2 % relative shift gives about 20 |
| Structure 15 | Strength 0-100 from reaction count, travel, delay, age, distance (`insight-levels.js` 184-193) with budget share `0.5 * weight * min(1, 0.5 + 0.125*(count-1))` (214) | See below | Low coverage |
| Sellers 8 | `tanh(excess / risk)` after an uncertainty threshold (`insight-flows.js` 268-282) | Wing IV move beyond combined spread noise | Zero or large |

Support and resistance coverage (my calculation of line 214): with every one of the 18 zone-sides (futures and eight premiums, support and resistance) tested once in the last 15 minutes, coverage is 7.50 of 15. Twice each: 9.38. Three times: 11.25. Full 15 needs five confirmed touch-and-depart reactions on every side of every instrument inside 15 minutes. Futures tested once on each side with no option reactions covers 4.50. So 7.5 to 10.5 of the 100 points are structurally "missing" in ordinary conditions, before anything else goes wrong.

#### 1.4 Can a strong grade be reached?

From the grade rule: a strong grade needs M + N < 25 (otherwise `robust` fails because P <= 100 - M - N), P > 3 x (M + N), |net| - M >= 35, a completed and agreeing sequence, and the full-size best bid.

| Missing M | P needed with N = 0 | P needed with N = 5 | Largest P possible |
|---:|---:|---:|---:|
| 5 | > 40 | > 45 | 95 |
| 10 | > 45 | > 50 | 90 |
| 14 | > 49 | > 57 | 86 |
| 20 | > 60 | > 75 | 80 |
| 24 | > 72 | > 87 | 76 |

With structure alone leaving about 8-10 missing, P must exceed roughly 45-50 with almost no opposition. From the scales above, a clean 20-point one-minute futures move gives about 45 (case a). So even a textbook unanimous move sits at the edge, and then needs the sequence and the bid size as well.

The bid-size gate, measured. Doc 162 gives three exits on 21 Dec: best bid 390 of 975, 910 of 1,040, 585 of 715. None covers. I checked the larger saved sample in `research/audits/doc162/evidence/selected_trades_150.csv` (the 237 Summit-control trades over 41 dates; column `sell_top` is best-bid size at the exit instant, `qty` the all-in units):

- best bid size >= all-in quantity: 70 of 237 = 29.5 %
- median quantity 650 units, median best-bid size 390 units, median ratio 0.50
- by quantity: under 400 units 7 of 20; 400-699 47 of 113; 700-999 13 of 42; 1,000 or more 3 of 62 (5 %)
- five visible levels together covered the quantity in 230 of 237

Limits: these are exit instants from a replay study, not entry instants, and one instant per trade. They still say the gate would be open at roughly three moments in ten, and almost never once the day's capital has grown past about 1,000 units. The gate punishes exactly the days the all-in account is doing well. The project's own integrated synthetic test prints "Insufficient bid size withheld the score" (`research/design157/live_model.cjs` line 256).

Conclusion: as a grade, the output is needlessly conservative to the point of being close to permanently "Insufficient evidence" or "Mixed". That protects the owner from false confidence, which is the right direction to err. But a label that almost never changes cannot help a decision, and the trader will learn to read the raw signed number instead, which has none of these protections (the UI prints "Observed balance +x points" when the score is withheld, `insight-model.js` line 53). Verdict: IMPLEMENTED BUT UNVALIDATED; the frequency of each grade is UNVERIFIABLE WITHOUT A FUTURE TEST, and nobody measured it.

#### 1.5 Hand-worked test cases

All inputs invented. Arithmetic re-implemented from the code in `a09_cases.py`; output copied below. "Neutral" means the factor is observed and reads zero. Structure is given futures-only coverage unless stated.

| Case | Inputs (invented) | P | N | M | Net, interval | Grade | Judgement |
|---|---|---:|---:|---:|---|---|---|
| (a) one driver, everything follows | Futures +20 pts in the last minute. All calls above and puts below their AVWAP lines, futures above (+11), one sequence (+1). 50 stocks +0.078 %. Queue imbalance +0.25 on all nine books (reading 46.2 each). Put OI +1.5 %, call OI -0.5 %. Futures support tested twice at strength 40, two call premiums once at 35. Call-wing IV excess 0.30 against risk 0.25. | 45.52 | 0 | 11.81 | +45.52, [+33.71, +57.33] | Mixed (lo < 35). "Insufficient evidence" if best bid is 390 of 975. | Number is misleadingly unanimous: six rows all green, conflict 0 %, from one move. Grade is conservative. |
| (b) conflict inside one factor | Flow: own +80, seven peers -60, futures -70. Others neutral. | 9.60 | 11.55 | 10.5 | -1.95, [-12.45, +8.55] | Mixed | Correct. The internal split is preserved (conflict 90.8 %). Well designed. |
| (c1) target queue missing | As (a) but own depth stale; peers and futures still seen. | 39.97 | 0 | 23.81 | +39.97, [+16.16, +63.78] | Insufficient evidence | Correct and honest. Peers stay visible. |
| (c2) all order flow missing | As (a) with no flow. | 31.65 | 0 | 41.81 | +31.65, [-10.16, +73.47] | Insufficient evidence | Correct. |
| (d1) one extreme factor | Flow +100, others neutral. | 30.00 | 0 | 10.5 | +30, [+19.5, +40.5] | Mixed | Correct. One factor cannot carry the grade. |
| (d2) | AVWAP +15, others neutral. | 15.00 | 0 | 10.5 | +15, [+4.5, +25.5] | Mixed | Correct. |
| (e) low-quality unanimous | Every reading +100 at quality 0.50 / 0.74 / 0.76. | 50 / 74 / 76 | 0 | 50 / 26 / 24 | +50 / +74 / +76 | Insufficient / Insufficient / Well supported | A cliff: 74 % quality gives no grade, 76 % gives the top grade. No account is taken of why quality is low. |
| (f) futures move, premium does not respond | As (a) but the selected call's bid is unchanged (own response 0) and no skew signal. | 33.30 | 0 | 11.81 | +33.30, [+21.49, +45.12] | Mixed | Misleading. The one fact that matters to an option buyer shows up as "less support", never as opposition. N stays 0. |
| (g) premium move alone | Selected call bid +5 with its own queue (+0.4), nothing else moves. | 7.97 | 0 | 10.5 | +7.97, [-2.53, +18.47] | Mixed | Reasonable. |
| (h) volatility shock | All calls and all puts bid up with bid-side queues, futures flat. | 11.62 | 6.77 | 10.5 | +4.85, [-5.65, +15.35] | Mixed | Mostly right: AVWAP cancels (+4 / -4), common IV is removed. Side effect: evaluated as a put the flow row is identical, so call and put both show positive flow at once. |
| (i) ATM rolls 25,600 to 25,650 | Canonical eight shift by one strike each side. | — | — | +4 to +6 for about a minute | — | Can flip to Insufficient | See notes below. |
| (j) held contract outside the eight | Held call now 3 strikes ITM after a 150-point rally. | — | — | — | — | Insufficient evidence for the rest of the trade | Permanently unavailable for runners. See notes. |
| (k) observer stale, main feed healthy | No AVWAP, 14-stock fallback (61.36 % weight), futures-only structure, rest as (a). | 29.77 | 0 | 34.92 | +29.77, [-5.15, +64.69] | Insufficient evidence | Conservative and labelled, but one side process switches the whole score off. |

Notes on (i). Read from code, not run.
- Seller pressure uses `now.atm` and a frame 60 s old (`insight-flows.js` 246-266). After a roll, the new ATM+100 strike was ATM+150 a minute ago and was not among the ten published contracts, so the +/-100 distance is unmatched for 60 s: 4 points move to "missing".
- Structure deletes the history of any premium that leaves the eight (`insight-levels.js` 262). If spot oscillates around a half-strike the entering and leaving contracts lose their zones on every flip (0.75 points each).
- AVWAP re-labels pairs; the entering contracts need 21 minutes of observer history before their sequence can count (`insight-levels.js` 322).
- When flat with "Follow ATM", the contract being graded changes, so the headline number jumps for a reason unrelated to the market.
- A held trade keeps its own strike (good, `insight-model.js` 170).
- A coverage dip of 4-6 points can cross the 75 line and flicker the grade between "Mixed" and "Insufficient evidence".

Notes on (j). `engine_main.py` 2005-2015 publishes ATM +/- 2 strikes (ten contracts, `HERO_BAND = 2`). `insight-model.js` 93-100 needs exactly one published quote for the held strike; otherwise `essential` is false and the grade is "Insufficient evidence". So: buy the 25,600 call, the index runs 150 points, ATM is 25,750, the held strike is three steps away, the evidence panel goes blank at the moment the owner most wants to know whether to hold the runner. The same happens to a put that is 150 points wrong. One step earlier (two strikes ITM is inside the eight for a winner; for a loser the strike is outside the eight but still published) the sequence is "unavailable" and the grade is capped at "Mixed" (`insight-levels.js` 380). Doc 157 mentions "the grade can disappear"; Doc 162 does not.

#### 1.6 Double counting: what is controlled and what is not

Controlled (to ChatGPT's credit):
- each factor has a hard budget; For + Against inside a factor cannot exceed its covered budget;
- within breadth, one move cannot be counted in three overlapping returns (disjoint segments, `insight-stocks.js` 182-199);
- the selected contract is removed from the flow peer set (`insight-flows.js` 143-146);
- AVWAP, queue and OI levels are not imported into the support/resistance histories;
- coincident AVWAP lines count once per instrument (`insight-levels.js` 284-286);
- conductor books, sister indices and P&L carry no points.

Not controlled:
- Within AVWAP, eight premiums and the future are nine views of one fact: where the underlying sits against its own volume-weighted average (plus decay). They are added as nine votes.
- Within order flow, nine books respond to the same futures tick. A put bid falling with its queue counts as support for the call, the same information as the call bid rising.
- Across factors, the same move enters AVWAP, stocks (the index is the stocks), flow, the removal of a futures resistance, and usually OI and wing IV.

The budgets cap the total; they do not make a reading of +45 from one driver different from +45 from several independent facts. The conflict measure reads 0 % in both cases. Doc 161 and Doc 162 section 17 admit the factors are not independent and section 21 asks reviewers to test a common futures shock; nobody ran that test on real data. Doc 162's statement that the consolidated score prevents double counting should be read as: it prevents numerical over-allocation, not economic double counting.

#### 1.7 Has the score ever been compared with outcomes?

No. Evidence:
- `insight-model.js`, `insight-stocks.js` 22:15, `insights.js` 22:25, `insight-levels.js` 22:11, `insight-flows.js` 22:04 on 21 Dec. `dashboard_evidence.py` 20:21, `alignment.py` 19:53. All after the 15:30 close.
- The only references to `ApexEvidence` or the `apex.evidence` storage key are in `apex/static`, docs 160-162, `research/design157/*.cjs` and `research/audits/doc162/package.py`. No Python module reads it.
- The test suites use generated inputs; `pnl` appears only to assert that a later result cannot alter a frozen grade.
- Doc 162 section 19 says "The dashboard cannot retroactively grade the morning from the evening code", and section 18 says the +62.87 example is not a historical result for any 21 Dec trade.

Verdict: the score is IMPLEMENTED BUT UNVALIDATED. Whether any of the six readings is informative is UNVERIFIABLE WITHOUT A FUTURE TEST.

#### 1.8 A more defensible consolidation (design only, nothing built)

The history is about 240 trades with about 85 losers. A common rule of thumb is 10-20 outcome events per fitted parameter, so the data supports roughly three to five free parameters in total. Six budgets, fifteen scales and five thresholds cannot be fitted. That sets the shape of any honest alternative.

Step 0, before any modelling: collect the data. Nothing below is possible until this exists.
- Write a record in the engine's own journal at every source proposal: taken, refused upstream, vetoed by Advanced Entry, or lapsed. Include the raw inputs for the six readings (prices, lines, queue numbers, OI totals, IVs), not just the points, so a revised formula can be re-scored later.
- For every record, taken or not, add forward marks of the same contract's bid at +1, +3, +5 and +15 minutes and the futures move over the same spans. That gives an outcome for refused signals, which is the only way to tell whether a refusal or a low score was right.
- Compute it outside the engine step (the observer process already exists) and have the engine write only the trigger id and time, so step time is unaffected. Measure step time before it goes live.
- At about seven proposals a day this yields roughly 150 labelled rows a month.

Then, in order of how little they assume:

1. One reading per driver. Group the inputs by what actually moves them and keep one number for each:
   - Underlying direction: futures return and position against its own average, 50-stock breadth, futures queue. One composite.
   - Option response: change in the selected premium minus (delta x futures change) minus expected decay, own queue, own IV change. This is the "is my option responding" number and it is missing today.
   - Positioning and volatility shape: OI change and wing-IV change. Slow, noisy, low weight.
   - Location: distance to the nearest tested level in units of recent range.
   Avoids false precision by refusing to count nine instruments as nine facts.

2. Residualise before scoring. For each reading, regress it on the futures return over the matching window (pooled over the collected rows) and score only the residual. Show the common part once as "the index moved". A factor then earns points only for what it says beyond the index move. Avoids false precision because agreement that is merely the index moving stops looking like confirmation.

3. A shrunk meta-model on two or three composites. Ridge-penalised logistic regression of "net positive at close" (or the +3 % barrier used elsewhere) on at most three composites from step 1, with the penalty chosen by leave-one-day-out validation and the prediction shrunk toward the base rate (152 of 237). Report the out-of-sample Brier score against the base rate, as Doc 162 section 12 already does for the held-trade estimate. If it does not beat the base rate, show nothing. Avoids false precision by having three numbers to fit instead of twenty-six, and by publishing the test.

4. Naive Bayes with an explicit dependence discount. Turn each composite into a counted likelihood ratio by tercile (wins and losses in the top, middle, bottom third), add the logs, and multiply the sum by k_eff / k where k_eff = k / (1 + (k - 1) x average pairwise correlation of the composites). With three composites correlated at 0.6 the evidence is worth 1.36 independent readings, not three. Avoids false precision because the correlation is measured and applied, not assumed away.

5. Presentation that matches the owner's existing convention. Show a counted record, not a decimal: "readings like this: 14 of 31 finished up (base 152 of 237)". No two-decimal scores. A band with fewer than about 20 cases shows "too few to say".

6. Replace the full-quantity best-bid gate with a number. The five-level sweep already exists in the project. Show "selling the whole position now costs about x % below the best bid" as its own reading. It would be available 230 times in 237 instead of 70, and it is the thing the gate is trying to protect against.

I am not assigning an expected profit effect to any of these.

---

### 2. Part 2: UI and commentary

#### 2.1 Preservation of the existing UI

| Check | Result |
|---|---|
| CRLF line endings | Kept. `index.html` 342 of 342 lines end CRLF, `app.js` 2,806 of 2,806, `panels.js` 663 of 663. The six new static files are also CRLF. (Byte check with `grep -c $'\r$'`, read-only.) |
| Owner-ordered rows moved? | No. I compared section order in the current `index.html` with a pre-change copy the test harness left in the Windows temp folder (`apex-liveinsights-157\before\index.html`, 21 Dec 04:08). Same sections in the same order. Side Watch sat after the held card in both. An orphaned Side Watch comment sits above the "Premium held up" comment (lines 101-104), a cosmetic leftover. |
| Where the new panel sits | Inside the position band (`section#posband`), directly under the position and the accounts strip, above the Decision card. It is a `<details>` that is closed by default and not remembered, so it adds one line ("Market evidence" plus a headline) and, when holding, the conductor-books strip. It is not below the owner-ordered rows; it is inside the top one. Small footprint when closed. |
| Sounds and trade cues | The new scripts add no audio and no timers on the audio path. Painting is delayed up to 240 ms only when flat and nothing changed; held trades paint immediately (`insights.js` 276-281). I could not test sound priority without running the app. |
| Original view | "Use original view" hides the extension; the preference is in `localStorage`. Scoring and the journal continue while hidden (`insights.js` 268-269). |
| Header | A "Panels" dropdown was added to the jump bar that Doc 153 had introduced that morning. Doc 161 reports a one-pixel header height difference at three widths. |
| 17 widths, 1,476 comparisons, 320 px fix | REPORTED by the documents. The test file exists (`live_ui.cjs`, widths 320 to 1,920 at line 11). I was not permitted to run it. UNVERIFIED by me. |

#### 2.2 Against the owner's rule: dials and badges, not paragraphs

Glanceable and good:
- The conductor-books strip: four short groups (in favour, against, neutral, unavailable) with book names and strikes. This is a badge row and answers "who else holds this side" in a second.
- The one-line headline: contract, signed number, grade, per cent covered.
- The balance bar with a centre mark.
- The ledger table (For / Against / Missing / Net), with a dash for unavailable and 0 for observed-neutral. This is the clearest thing on the panel.

Not glanceable:
- The readout is prose. `describe()` (`insight-model.js` 49-80) builds three paragraphs: an AVWAP paragraph, one sentence for each of five factors strung together, and the reasons for the grade. On the phone screenshot the earlier, shorter version already runs to about 15 lines; the final version is longer and has no screenshot.
- The reason a score is withheld ("needs fresh order flow and enough verified bid size", "only 62 % covered") is in the third paragraph, not a badge beside the grade.
- "How the score works" is six paragraphs.
- Factor detail is bullet lists of sentences.

#### 2.3 Visual hierarchy and colour

- Each factor card's dominant element is the reading on a -100 to +100 scale, 21 px bold, coloured. The points that actually enter the total are small grey text. In the desktop screenshot "Seller pressure +100" (8 points) is as prominent as "Order flow +96" (30 points). Cards are equal in size whatever their budget. A trader scanning the row sees five green "+100"s; the weights are invisible at a glance.
- The headline number is in points and printed to two decimals ("+74.45"). The same band already shows "73 % probability of net profit at exit". Two large green numbers of similar size, one a probability with a counted record behind it, one an uncalibrated sum. The disclaimer that the score is not win odds is inside a collapsed section.
- Green for support, coral for opposition, grey for zero: consistent with the rest of the dashboard.
- Missing evidence: well handled in the ledger and in the "x % covered" text. Not shown on the balance bar; the bar draws P and N only, so a +30 with 40 missing looks like a +30 with nothing missing.
- Contradictory evidence: the conflict percentage and the For/Against columns are there, one click in. Economic double counting is not visible anywhere (case a shows 0 % conflict).

#### 2.4 The ten-second questions

| Question | Can it be answered in seconds? | What fails |
|---|---|---|
| Why did it enter? | Yes, from the pre-existing position card ("Trade given by Breakout") and the entry-check line. | The frozen entry evidence is two clicks deep (Market evidence, then Entry review) and is prose. |
| Is it supported? | A label is visible in one line. | The label will nearly always be "Insufficient evidence" or "Mixed" (section 1.4). |
| What is for and against? | Conductor books: yes. Market factors: one click, then a row of cards. | Card numbers are readings, not points (2.3). |
| Is it deteriorating? | No. | There is a single "Change x pts" against the entry snapshot, and it reads "Change unavailable" whenever either score is withheld, which is the usual case. No history of the score during the trade is kept (`frames` is emptied while holding, `insight-model.js` 199). No arrow, no trend. |
| Is the option not responding? | No. | No reading compares the premium's move with what the futures move implies. The fact appears only as "bid +0.00 over 10s" inside the order-flow bullet list. Case (f) shows it never becomes opposition. |
| Nearby levels? | Partly. | One sentence in the commentary ("nearest tested futures resistance is 20.0 points above") and a table under a separate Side Watch disclosure. No ladder or distance badge. |
| Is seller pressure credible? | No. | The card shows a large "+100". The cautions (proxy, cannot see holdings) are in the bullet list. |
| Is the probability meaningful? | For the held-trade estimate, yes: it shows the counted record and a range. For the LIVE score, there is none, and the layout invites reading it as one. | |
| Is data missing? | Yes. This is the strongest part. | Why it is missing takes reading. |
| Entry versus held commentary | Distinguished: "Estimate" versus "Held" with units; "Pre-trigger" line. | Same paragraph style for both; when holding outside the published band the panel is blank (F6). |

#### 2.5 Desktop and phone

Cards go from six columns to three (under 1,450 px) to two (under 750 px); the metrics block stacks under 540 px; the ledger table has fixed layout under 480 px. From the two phone screenshots the layout holds, but an open panel on a phone is several screens of text inside the position band, pushing the Decision card down. Closed by default limits the harm.

#### 2.6 Screenshots as evidence

`Apex_Live_Evidence_desktop.png` and `_mobile.png` were written at 20:34; the scoring code changed until 22:25. They show the Doc 157 formula. Only `Apex_Live_Score_Ledger.png` (22:26) and the AVWAP example (21:40) match the final code. There is no image of the final commentary, of a withheld score, or of a "Mixed" state, which are the states the owner will see.

---

### 3. Part 3: the browser-local entry journal

#### 3.1 How it works (code)

- While flat and on each new publication, the browser scores every published contract (up to 16, in practice the ten ATM +/- 2) and pushes a frame `{at: published_s, data}`; it keeps frames from the last 5 s, at most 12 (`insight-model.js` 187-199).
- When a position or a recent closed trade appears, `pin()` (135-151) looks for the latest frame with `frame.at <= trigger_t` and `trigger_t - frame.at <= 1.25` that contains the contract key, checks side and strike, and stores grade, score, text, coverage, estimated quantity, the six factor points and the For/Against/covered split.
- At most 32 records, in `sessionStorage` under `apex.evidence.v3.<mode>.<champion>.<day>`, live mode only.

#### 3.2 Can it use observations from after the trigger?

No, as far as the code shows. Verdict: VERIFIED WITH LIMITATIONS.
- `frame.at` is the engine's `published_s` (`dashboard_evidence.py` line 59, set from `self.now_s`) and `trigger_t` is the engine's trigger time (`paper.py` 1467). Both are the engine clock. The browser clock is used only to detect a stalled stream (`insights.js` 253-254).
- Frames are only stored while flat. Frames published between trigger and fill have `at > trigger_t` and are excluded.
- `pin()` requires `trigger_t <= t_in <= published_s`.
- The factor histories are trailing windows; swing lines are used only after their confirmation time.
- The 21 Dec journal confirms the fields exist: triggers at 09:20:59.09, 09:59:35.06, 10:09:47.96 with fills 1.01, 0.94 and 0.26 s later.
- Limitation: a frame published in the same engine step as the trigger (`at == trigger_t`) is accepted. That is the same market data the decision saw, so I do not count it as hindsight, but it is "at", not "before".
- Limitation: the frozen quantity is an estimate at the ask from the lead account's capital; the actual fill quantity can differ (stated in the docs).

#### 3.3 Where it is unreliable

| Situation | What happens | Code |
|---|---|---|
| Tab closed, browser restarted, crash | All records gone. `sessionStorage` dies with the tab. | 128, 149 |
| Second tab, second device | Each has its own journal; none is authoritative. | same |
| Dashboard opened after the trigger | "Entry evidence unavailable." Cannot be rebuilt. | 140 |
| Publication gap over 1.25 s before the trigger (busy engine, network hiccup) | No match, unavailable. | 140 |
| Gap over 4.5 s, reconnect, blackout, expiry change | All frames and all factor histories are reset; triggers shortly after have no snapshot, and the factors need 10 s to 15 min to rebuild. | 155-163 |
| Contract outside ATM +/- 2 at the trigger | Not scored, unavailable. | 189 |
| Signal refused, blocked or vetoed | Never recorded. Only the lead account's fills and its last trades are pinned. On 21 Dec that would have been 3 of 7 entry-model rows. | 166-168, 203-207 |
| Formula changes | Key is versioned (`v3`); older records are orphaned. Only points are stored, not inputs, so nothing can be re-scored. | 122, 146 |
| More than 32 trades | Oldest dropped. Not a practical limit for one account. | 147 |
| Storage quota or private window | Falls back to memory only, silently. | 149 |
| Score withheld at the trigger | Stored with `score: null` and grade "Insufficient evidence"; the factor split is still kept, which is useful. | 143-146 |

#### 3.4 Is it reliable enough for later attribution?

No. It is a fair in-session display aid: it does stop the afternoon's result from colouring the morning's grade, and it fails closed (shows "unavailable") in every doubtful case I could find. But it is not a research record. It is not in the engine journal, it does not survive the tab, it has no refused signals and no raw inputs. After 20 sessions the owner would have nothing to analyse. Doc 157 says as much ("The feature does not persist a complete research tape"); Doc 162 section 19 lists "an earlier grade for a tab that was closed" under what the entry review cannot establish. The limitation is disclosed; its consequence (the score cannot be validated from what is being kept) is not drawn.

#### 3.5 Where it should live (design only)

- In the engine's paper journal, keyed by the same identity the browser already uses (contract key, trigger time, source, fill time).
- Written for every source proposal, with the decision taken on it.
- Raw inputs plus the computed readings plus a formula version.
- Forward marks added by an after-close job from the recorded tape.
- Computed off the trading step (the observer process), with the engine only stamping the trigger. Step time measured before it goes live.
- The browser then reads the stored record instead of keeping its own.

---

### 4. Claim ledger: Doc 162 sections 18, 19 and the UI claims in 20 (plus related lines)

| # | Claim (Doc 162) | Verdict | Basis |
|---|---|---|---|
| 1 | s1: the LIVE score changed "the display, commentary and browser-local entry evidence. It has no authority to open, veto, size or close a trade." | VERIFIED | No Python reference to the score; browser-only code; `alignment.py` and `dashboard_evidence.py` only add fields to the published copy. |
| 2 | s18: points = budget x covered fraction x signed reading / 100; missing weight stays unused | VERIFIED | `insight-model.js` 18, 35-38 |
| 3 | s18: smaller offsetting direction preserved; positive plus negative magnitudes cannot exceed the covered budget | VERIFIED | Lines 21-22, 34; algebra in 1.2 |
| 4 | s18: example P 67.86, N 4.99, M 14, balance +62.87, interval +48.87 to +76.87, AVWAP +9.50 / -3.50 | VERIFIED (arithmetic of a synthetic example) | Recomputed in `a09_cases.py` from the ledger image |
| 5 | s18: 75 points of coverage and verified selected-contract flow required; best bid must cover all units using the smaller of quote and depth size; peers cannot release it | VERIFIED | `insight-model.js` 41, 100; `insight-flows.js` 116-122 |
| 6 | s18: conflict = 2 x min(P,N)/(P+N); 30 gross points and 50 % conflict keep the grade mixed | VERIFIED | Line 39 |
| 7 | s18: "A pending or opposing chart sequence can also prevent a strong grade." | VERIFIED WITH LIMITATIONS, understated | A completed, agreeing sequence on the selected pair is a hard precondition for both strong grades, not an occasional block (`insight-model.js` 43, 103; `insight-levels.js` 379-408). |
| 8 | s18: dominant side must exceed three times (weaker + missing); whole interval beyond +/-35 | VERIFIED | Lines 40, 44 |
| 9 | s18: interval has no statistical coverage; +62.87 is not a win probability or a 21 Dec result | VERIFIED, and fair | Matches code and file times |
| 10 | s17 / s21 item 4: separate formulas "still share underlying price and liquidity risk"; dependency left for reviewers to test | VERIFIED as a disclosure; the test was not done | Case (a) |
| 11 | s19: original position, account, probability, forecast and sound controls remain | VERIFIED WITH LIMITATIONS | Section order unchanged against the 04:08 copy; controls present in HTML. Behaviour not exercised (app not run). |
| 12 | s19: top navigation retains direct jumps and adds a Panels menu; original-view preference is browser-local | VERIFIED | `index.html` diff; `insights.js` 21-22, 303-332 |
| 13 | s19: Conductor comparison excludes the source, deduplicates aliases, any-strike same side supports, unfilled request is flat and pending, missing books unavailable; earns no LIVE points | VERIFIED | `alignment.py` 13-75; `insights.js` 36-58; `insight-model.js` line 1 |
| 14 | s19: while flat the browser scores candidates from each published frame, bounded history, last matching observation at or before the trigger and no more than 1.25 s earlier; checks side, strike, contract, chronology | VERIFIED | `insight-model.js` 135-146, 187-199 |
| 15 | s19: v3 journal stores at most 32 snapshots within the current tab, day, mode and champion; grade, text and six splits frozen; outcomes separate | VERIFIED | Lines 122-151 |
| 16 | s19: "Capturing evidence without hindsight" | VERIFIED WITH LIMITATIONS | Section 3.2. Same-step frame accepted; quantity is an estimate. |
| 17 | s19 table: Market evidence shows "six factor cards, grade, signed points, coverage and conflict" | VERIFIED WITH LIMITATIONS | The cards lead with readings, not points (2.3). |
| 18 | s19: Entry review cannot establish "an earlier grade for a tab that was closed or missing data" | VERIFIED, but the consequence is missing | The journal cannot support validation at all (3.4). |
| 19 | s20: shares one constituent snapshot, queue changes and per-direction results across candidate strikes; formats unused candidates' commentary only if a trade matches | VERIFIED | `insight-stocks.js` 156-157; `insight-flows.js` 310-321; `insight-model.js` 104-106, 144 |
| 20 | s20: reuses stable chart tables; defers redraws while hidden; every delivered state still enters scoring | VERIFIED WITH LIMITATIONS | `insights.js` 16, 111-117, 230, 268. "Every delivered state" excludes paused, stale and lagging states, where histories are reset. |
| 21 | s20: flat burst with equivalent status combines paints within 240 ms; held trades and manual selections bypass | VERIFIED | `insights.js` 274-281, 287 |
| 22 | s20: 54 timed dashboard updates, median 2.4 ms, p95 3.4 ms (synchronous JavaScript only) | UNVERIFIABLE by me (reported; I may not run the harness). Scope caveat in the doc is fair. | |
| 23 | s20: 108 Python tests, seven JavaScript suites, 17 widths, 1,476 design comparisons, 10,000 budget-invariant cases; 320 px overflow fixed; top bar one pixel different at three widths | INSUFFICIENT EVIDENCE (reported). Test files exist; the 17 widths and the 10,000-case loop are in `live_ui.cjs` line 11 and `live_scores.cjs` line 187. All inputs are synthetic. | |
| 24 | s20: "cannot establish zero latency cost, parity with the previous UI, or guaranteed live tick delivery" | VERIFIED as an honest limit | |
| 25 | Implied by s18-19 as a whole: the LIVE grade is a useful reading of a live position | IMPLEMENTED BUT UNVALIDATED; likely near-constant in practice | Sections 1.4, 1.7 |
| 26 | s22 final assessment: "The live grade is more transparent." | PARTIALLY VERIFIED | More transparent about missing data and internal conflict, yes. Not about common-driver dependence, and never seen on a live session. |
| 27 | Doc 161 "No new subscriptions... work in the engine" for the last pass | Outside my scope beyond noting that `dashboard_evidence.attach_quotes` does run in the engine publication path (`engine_main.py` 2960); Doc 162 s14 says this correctly. | |

Claims I found INCORRECT: none in sections 18-20. Claims I found MISLEADING by omission: #7 (sequence is mandatory), #25 (usefulness implied, unmeasured), and the use of all-green, all-saturated examples as the only illustrations (F10).

---

### 5. Trying to disprove my three strongest findings

1. "A strong grade is practically unreachable" (F2).
   Attempt: case (e) shows the top grade is reached at uniform quality 0.76 with every reading at +100, and the project's synthetic tests reach it repeatedly. So it is reachable in arithmetic. What I can prove from code: the sequence precondition, the bid gate, the structure coverage ceiling, the inequality table. What I measured: best bid covered the all-in quantity at 70 of 237 exit instants. What I could not measure: the live distribution of the six readings, because no session has ever been run with this code and nothing was recorded. Survives as "very likely, the frequency is unmeasured". One live session with the grade logged would settle it.

2. "One driver is counted many times" (F3).
   Attempt: the design caps each factor, shows internal conflict, and in case (a) the grade is still "Mixed", so the grade is not fooled. Also, a vol shock (h) and an idiosyncratic premium move (g) are handled sensibly. But the number and the six green rows in (a) still present one fact as six, and conflict reads 0 %. My inputs are invented; the sizes could be smaller or larger live. Survives for the number and the factor rows; does not apply to the grade.

3. "The journal cannot support attribution" (F4).
   Attempt: I looked for any engine-side copy (grep for the storage key and the model name across Python, the gateway routes, `data/`): none. `gateway.py`'s only change is to serve two more read-only JSON names. The documents themselves concede it is tab-local. Survives fully.

---

### 6. What ChatGPT did well here

- The mechanics are implemented as documented. I found no arithmetic error and no place where the described formula and the code disagree.
- It fails closed. Stale feed, reconnect, blackout, wrong expiry, duplicate instrument ids, crossed quotes, a depth price that does not match the quote, a chain older than 135 s: each withholds the reading instead of guessing.
- Missing is kept separate from neutral, and internal disagreement is kept visible (the For/Against split inside each budget). This is better practice than most scorecards.
- The entry snapshot is taken on the engine clock, from frames at or before the trigger, and frozen; later P&L cannot change it.
- The documents are candid: weights are "design choices", the interval has "no statistical coverage interpretation", the factors are not independent, the score is not a win rate, the morning cannot be graded from the evening's code.
- CRLF endings and section order were preserved, and the panel is collapsed by default with an "original view" switch.
- Performance care is real: shared per-frame work, commentary formatted only when needed, no paint while hidden.

What it did inadequately: it built and polished an elaborate instrument (about 1,800 lines of scoring and display code, six documents) without first recording a single live reading or asking whether any of the six inputs separates winners from losers. The owner's own earlier studies (order book, OI, AVWAP alignment, indicator counts, Greeks) repeatedly found that entry-time readings of these kinds do not pick winners. Nothing in docs 157-162 engages with that record.

What it overlooked: the option-response reading; the runner blind spot (F6); that the strict gates turn the grade into a constant; that the journal design makes the score impossible to validate.

### 7. What I could not verify

- Any behaviour that needs the app or the Node suites to run: layout at 17 widths, timing figures, sound priority, the 10,000-case invariant run.
- The live distribution of readings, coverage and grades (no data exists).
- Whether the observer process delivers all 50 names and all eight option histories in a real session (outside my scope; another auditor has it).
- Who moved or wrote which line: everything after 14 Dec is uncommitted.


---

# Appendix A10: Engine latency and tick integrity

## A10 | Engine performance, concurrency, data integrity and operational reliability

Auditor 10 of 10. Read-only. Nothing in D:\ApexOptions was changed, no project module was imported or run, no benchmark
or replay was started. Everything below was recomputed from saved files with my own scratch scripts
(`audit162/a10/perf.py`, `audit162/a10/power.py`) plus one read-only query of the Windows System event log
(Kernel-Power event 105, the same source Doc 154 used) saved to `audit162/a10/power.txt`.

Scope: Doc 162 sections 13, 14, 20 and the underlying Docs 153, 154, 157-161.

---

### 0. Summary in plain words

1. **Doc 162's seven log numbers for 18 Dec and 21 Dec are exactly right.** I recomputed every one.
2. **The improvement in the slow tail is real-looking but not proven to come from the patches, and "zero steps over one
   second" is weaker than it reads.** All six 18 Dec stalls happened on bursts of 48-63 simultaneous fills (one on 13).
   21 Dec's biggest burst was 35. The situation that caused the stalls did not occur on 21 Dec.
3. **At matched burst size the evidence does favour the patches** (about 2-3x less book time for 21-35-fill bursts
   than on 14-18 Dec), and the cache was seen working live (29 trigger photographs, 27 reused, in one step). This is
   better evidence than Doc 162 itself presents. It is one day and five bursts.
4. **The synthetic "60 requests in 48 ms" figure does not describe the live machine.** Live on 21 Dec, bursts of 19-29
   requests took 315-470 ms. The bench understates live cost by roughly a factor of ten (its "before" figure was
   121 ms; the live "before" was 1,034-1,529 ms).
5. **Mains/battery does not explain the improvement** - 21 Dec had *less* fast battery time than 18 Dec. Mains-only:
   1.29 % of steps over 300 ms on 18 Dec, 0.22 % on 21 Dec. (Doc 162 does not make this check; it strengthens its case.)
6. **Most of what is still slow was not touched by Doc 154.** On 21 Dec 263 of the 456 steps over 300 ms (58 %) were
   dominated by the once-a-second work (quant view + AVWAP), and the day's worst step (882 ms) was that phase. 9.7 % of
   all steps on 21 Dec missed the engine's own 100 ms target.
7. **"Asynchronous saves" still hold the engine thread** while the snapshot is prepared: 425 ms at 10:03:03 and 363 ms
   at 10:28:25 on 21 Dec - the largest single items inside the two largest book-phase steps of the day.
8. **The post-close stall came back, longer:** 82.75 s on 18 Dec, **101.2 s on 21 Dec** (97 s of it CPU). Doc 162 calls
   the 82.75 s event "earlier" and "distinct" and does not report the 21 Dec recurrence.
9. **Everything built after the 21 Dec close (Docs 157-161) has never run in a live session**, including an edit to the
   live feed process itself (`apex/feed_breeze.py`, modified 21:02) and to the engine (`apex/engine_main.py`, 20:20).
   The first live run would be 22 Dec, which is weekly expiry day.
10. The code changes in `doc154/changes.diff` are careful. I read every hunk looking for a cache-correctness bug and
    did not find one. Live photographs on 21 Dec show no error flags and the same field counts as 18 Dec.

---

### 1. Recomputation of the minute logs

Source: `data/logs/perf_YYYY-MM-DD.jsonl`, one row a minute; window `09:16 <= mkt < 15:30`; mean = sum(sum_ms)/sum(n).

#### 1.1 Doc 162 section 14 table - all seven rows VERIFIED

| Measure | Doc 162 18 Dec | Mine | Doc 162 21 Dec | Mine |
|---|---:|---:|---:|---:|
| Minute rows | 374 | 374 | 374 | 374 |
| Steps | 204,425 | 204,425 | 211,520 | 211,520 |
| Weighted mean step, ms | 52.003 | 52.003 | 44.760 | 44.760 |
| Steps > 300 ms | 1,898 | 1,898 | 456 | 456 |
| Steps > 1 s | 6 | 6 | 0 | 0 |
| Largest step, ms | 1,622.98 | 1,622.98 | 881.65 | 881.65 |
| Largest books phase, ms | 1,529.11 | 1,529.11 | 544.19 | 544.19 |
| Largest once-a-second phase, ms | 526.71 | 526.71 | 595.11 | 595.11 |

Rates 0.928 % and 0.216 % - also correct. `research/audits/doc162/evidence/checks.json` matches.

LOW (labelling): the minute label `mkt` is the minute the window *started* in; each row is written ~58 s into the next
minute. The row labelled "09:49" (wall 09:50:58) holds the 09:50:11 stall; the row Doc 162 calls "15:23" holds a step at
15:24:00.578. So the window is really about 09:16:58-15:30:58 on both days. Same treatment both days; no effect on the
comparison.

#### 1.2 Every recorded day, same window

| Day | Steps | Mean ms | >300 ms | % | >1 s | Max ms | Max books | Max 1-Hz | median p50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 11-11 | 212,181 | 45.5 | 458 | 0.216 | 0 | 949 | 829 | 79 | 31.1 |
| 11-12 | 201,004 | 60.0 | 1,728 | 0.860 | 8 | 1,197 | 991 | 136 | 42.0 |
| 11-13 | 179,399 | 74.1 | 5,038 | 2.808 | 21 | 3,617 | 3,303 | 150 | 72.8 |
| 11-16 | 178,575 | 86.5 | 4,396 | 2.462 | 18 | 1,832 | 1,470 | 138 | 59.8 |
| 11-17 | 112,192 | 169.9 | 21,110 | 18.816 | 441 | 5,546 | 5,008 | 163 | 187.6 |
| 11-18 | 100,895 | 199.4 | 23,328 | 23.121 | 425 | 5,076 | 3,562 | 195 | 226.9 |
| 11-19 | 213,349 | 43.2 | 237 | 0.111 | 1 | 1,443 | 1,344 | 99 | 31.4 |
| 11-20 | 161,932 | 90.7 | 10,130 | 6.256 | 79 | 3,094 | 2,714 | 170 | 68.0 |
| 11-23 | 127,616 | 131.6 | 16,194 | 12.690 | 645 | 63,625 | 50,146 | 184 | 134.3 |
| 11-25 | 211,529 | 37.9 | 1,122 | 0.530 | 24 | 2,864 | 2,691 | 121 | 22.1 |
| 11-26 | 124,194 | 145.7 | 18,865 | 15.190 | 651 | 4,713 | 4,233 | 170 | 176.4 |
| 11-27 | 168,870 | 91.9 | 7,181 | 4.252 | 41 | 3,576 | 2,979 | 153 | 69.2 |
| 11-30 | 174,065 | 89.6 | 5,786 | 3.324 | 5 | 1,465 | 1,095 | 143 | 70.2 |
| 12-01 | 132,344 | 138.6 | 16,822 | 12.711 | 241 | 4,829 | 4,284 | 196 | 121.2 |
| 12-02 | 196,160 | 65.6 | 2,047 | 1.044 | 4 | 2,305 | 2,076 | 126 | 52.0 |
| 12-03 | 202,270 | 46.4 | 211 | 0.104 | 1 | 1,238 | 1,156 | 148 | 43.8 |
| 12-04 | 186,818 | 71.9 | 3,550 | 1.900 | 13 | 2,341 | 2,229 | 153 | 60.0 |
| 12-07 | 197,009 | 63.7 | 2,566 | 1.302 | 3 | 1,419 | 1,324 | 352 | 45.8 |
| 12-08 | 161,705 | 98.3 | 8,787 | 5.434 | 347 | 8,114 | 6,227 | 624 | 61.0 |
| 12-09 | 155,668 | 98.6 | 9,697 | 6.229 | 164 | 2,895 | 2,727 | 709 | 71.6 |
| 12-10 | 196,824 | 58.4 | 2,896 | 1.471 | 7 | 1,477 | 1,366 | 535 | 49.6 |
| 12-11 | 174,594 | 85.7 | 6,594 | 3.777 | 80 | 3,988 | 3,752 | 680 | 56.3 |
| 12-14 | 194,643 | 63.6 | 3,203 | 1.646 | 12 | 2,016 | 1,691 | 571 | 52.1 |
| 12-15 | 200,567 | 52.5 | 2,760 | 1.376 | 32 | 2,509 | 2,357 | 444 | 39.6 |
| 12-16 | 200,158 | 51.7 | 2,465 | 1.232 | 19 | 9,744 | 1,632 | 802 | 43.3 |
| 12-17 | 190,007 | 72.0 | 3,715 | 1.955 | 12 | 2,047 | 1,956 | 569 | 57.5 |
| **12-18** | 204,425 | 52.0 | 1,898 | 0.928 | 6 | 1,623 | 1,529 | 527 | 44.0 |
| **12-21** | 211,520 | 44.8 | 456 | 0.216 | 0 | 882 | 544 | 595 | 33.7 |

Reading it:

- **Mean step 52.0 -> 44.8 ms (-14 %) is inside ordinary day-to-day variation** (December range 46-99 ms; 3 Dec was
  46.4 ms before any of this work). It is not evidence of anything on its own.
- **The tail is the signal.** 0.216 % over 300 ms is the lowest since 3 Dec (0.104 %) and the first zero-over-1-s day
  since 11 Nov. Across 2-18 Dec the rate ranged 0.10-6.2 %; 18 Dec (0.93 %) was itself the best day of the prior two
  weeks, so 18 -> 21 Dec is a comparison between two already-good days.
- **Largest once-a-second phase got worse** (527 -> 595 ms) and has been 350-800 ms every day since 7 Dec, against
  80-200 ms before. Something added around 5-7 Dec (the timing matches the AVWAP / indicator-panel work) made the
  once-a-second work 4x heavier and it has never been addressed. Doc 162 says only that it "still deserves scrutiny".
- The identical 0.216 % on 11 Nov and 21 Dec is coincidence (458/212,181 vs 456/211,520).

#### 1.3 Mains versus battery (confounder the owner measured on 10 Dec)

Kernel-Power 105 events joined to each minute row's wall time; minutes within 3 min after a switch or 30 s before the
next one dropped (same idea as Doc 154).

| Day | State | Minutes | Steps | Mean ms | >300 ms | % | >1 s | median p50 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 12-14 | mains | 323 | 165,191 | 71.4 | 3,071 | 1.859 | 12 | 53.4 |
| 12-14 | battery | 31 | 18,527 | 7.5 | 0 | 0 | 0 | 5.9 |
| 12-15 | mains | 348 | 185,402 | 54.9 | 2,726 | 1.470 | 32 | 41.5 |
| 12-16 | mains | 302 | 158,294 | 59.9 | 2,445 | 1.545 | 19 | 45.5 |
| 12-16 | battery | 63 | 37,363 | 17.6 | 9 | 0.024 | 0 | 9.2 |
| 12-17 | mains | 322 | 159,680 | 80.5 | 3,652 | 2.287 | 12 | 58.9 |
| 12-17 | battery | 41 | 24,366 | 19.2 | 6 | 0.025 | 0 | 10.0 |
| **12-18** | mains | 264 | 140,115 | **64.5** | 1,803 | **1.287** | 6 | 47.8 |
| **12-18** | battery | 86 | 50,843 | 19.0 | 20 | 0.039 | 0 | 8.4 |
| **12-21** | mains | 330 | 185,868 | **47.4** | 411 | **0.221** | 0 | 34.9 |
| **12-21** | battery | 20 | 11,942 | 12.3 | 0 | 0 | 0 | 8.3 |

(Doc 154's own 18 Dec split - 1,816/142,935 mains, 21/52,017 battery - is reproduced within my slightly different
exclusion window. VERIFIED.)

- 18 Dec ran 86 stable minutes on battery (the fast state); 21 Dec only 20. So the power state **worked against**
  21 Dec, and the like-for-like (mains) improvement is larger than Doc 162's headline: >300 ms rate 1.29 % -> 0.22 %,
  mean 64.5 -> 47.4 ms.
- Mains-only >300 ms rate, every December day before the patches: 1.10, 2.20, 1.30, 5.43, 2.17, 3.98, 1.86, 1.47,
  1.55, 2.29, 1.29 %. 21 Dec at 0.22 % is five times below the lowest of those eleven. That is outside recent
  variation. (In November three mains days - 11, 19, 25 Nov - were at 0.12-0.54 %, with a lighter book roster.)
- The 5-7x mains penalty itself is untouched and remains the largest single performance factor on this machine: the
  same engine on the same day runs at p50 8 ms on battery and 35-48 ms plugged in. Cause still unknown.

#### 1.4 Workload differences between the two days

| | 18 Dec | 21 Dec |
|---|---:|---:|
| Books in the day file | 162 | 166 (4 Summit trial accounts added) |
| Closed trades, all books | 1,237 | 1,004 |
| Same-second trigger groups of >= 30 fills | 7 | 3 |
| Largest trigger group | 63 | 35 |
| Save requests in window | 937 | 927 |
| Recorder lines (feed.log) | 4,060,157 | 4,470,726 (+10 %) |
| Instruments subscribed | 143 streams | 143, then 167 after the 10:14 re-centre |
| Engine code hash at start | 87c554b80cd9 | 4c99e0e71700 |

More feed traffic and four more accounts on 21 Dec (against the patches), fewer and much smaller bursts (for them).

#### 1.5 The decisive check: step time at matched burst size

For every same-second trigger group I took the minute row that contains it (wall time within 60 s after the trigger)
and read that minute's largest books phase. Only minutes in the slow state (minute p50 >= 30 ms) are comparable.

Before the patch, bursts of 21-35 fills, slow state (14-18 Dec), largest books phase in that minute, ms:
`1266, 313, 843, 1374, 803` (14 Dec) · `1659, 1375, 1231, 1375, 1626, 2357, 1012` (15 Dec; 15 Dec had 32 groups of 30+)
· `345, 774` (16 Dec) · `1693, 475, 478, 1259, 1384` (17 Dec) · `360` (18 Dec). Median about 1,130 ms, range 313-2,357.

After the patch, 21 Dec, bursts of 21-31 fills, slow state: `397, 315, 246, 397, 313`. Median 315 ms.

And the six 18 Dec stalls, by fills: 63 -> 1,426 ms books; 56 -> 1,034; 54 -> 1,529; 48 -> 872; 48 -> 936; 13 -> 734.

What this shows:

- At the same burst size the book phase on 21 Dec was about a third of what it was the week before. **This supports
  the Doc 154 patches at a matched workload - VERIFIED WITH LIMITATIONS** (5 bursts, one day, minute maxima rather
  than the exact step for the pre-patch days because the per-step `tail` record did not exist then).
- The live `tail.worst` records on 21 Dec tie the bursts to the exact step and show the cache in use:
  10:31:47.175, 371 ms, 29 photographs of which 27 reused; 09:59:35.061, 431 ms, 19/18; 11:11:39.023, 469 ms, 18/17.
- **But 21 Dec never produced the condition that caused the >1 s stalls** (48-63 simultaneous fills). On 21 Dec the
  book phase cost roughly 11-18 ms per request in a burst. A 55-63-request burst at that rate is 600-1,100 ms of book
  time before anything else in the step. "Zero steps over one second" is therefore **not yet demonstrated for the
  burst size that caused the problem**. A day like 15 Dec (32 bursts of 30+, eleven over 45) is the real test.
- Synthetic vs live: the bench "before" was 121 ms for 60 requests where live "before" was 1,034-1,529 ms for 54-63.
  The bench reproduces about a tenth of the live cost (isolated, probably fast-state, thinner histories). The "after"
  48 ms must not be read as a live expectation; the live "after" was 315-470 ms for half as many requests.

#### 1.6 Where the remaining slow steps come from (21 Dec, new per-step records)

Dominant phase of each step over 300 ms (`tail.over300_by_phase`, whole window, 456 steps):
`step:one-hz 263 · step:books 94 · step:pre-books 47 · publish 32 · step:pressure-gex 12 · other 8`.

- 58 % are the once-a-second work; inside it "quant view" (up to 433 ms) and "avwap" (up to 199 ms) lead. The worst
  step of the day, 881.65 ms at 15:24:00.578, was 541 ms of one-hz work. Slow steps cluster in 15:10-15:29.
- Median CPU/wall ratio of the 383 recorded worst steps is 0.78; only 5 % had CPU under half of wall. These are
  mostly real computation on the engine thread, not waiting on disk or other processes.
- `tail.over100` sums to **20,426 of 211,520 steps (9.66 %) over the 100 ms sampling target**.
- "save books (trade)" was the top detail in the two largest book-phase steps (425 ms at 10:03:03.019; 363 ms at
  10:28:25.019). Building the snapshot for the "asynchronous" saver is synchronous.
- Mean step by phase, 18 -> 21 Dec (ms): books 12.4 -> 10.0, market 9.8 -> 7.4, pre-books 5.1 -> 4.8, guard 4.9 -> 4.0,
  publish 4.7 -> 4.4, ctx 4.5 -> 4.8, one-hz 3.9 -> 3.2, greeks 2.7 -> 2.9. Ordinary cycles improved 5-25 % across
  touched *and* untouched phases, which looks like a general speed difference between the days, not the patches.

#### 1.7 Can the improvement be attributed to the patches?

| Part of the improvement | Attribution |
|---|---|
| Mean step -14 % | No. Within day-to-day variation; phases the patches did not touch moved as much. |
| >300 ms rate 0.93 % -> 0.22 % | Partly. Outside recent mains-only variation, and matched-size bursts are ~3x cheaper; but there were also fewer and smaller bursts, and 58 % of what remains is unrelated work. |
| >1 s steps 6 -> 0 | Not established. The triggering condition (48+ simultaneous fills) did not occur. |
| Largest books phase 1,529 -> 544 ms | Confounded the same way; and the 544 ms was snapshot preparation for a save, not a trigger burst. |

Doc 162's own sentence - "This comparison cannot isolate the effect of a particular patch" - is correct and should be
taken literally. Its closing line, "the change with the strongest operating evidence is lower observed burst latency",
is fair as a ranking (everything else in the pack has weaker evidence) but the evidence is one day with small bursts.

---

### 2. Six separate claims, separately

| # | Claim | What exists | What it does NOT show | Verdict |
|---|---|---|---|---|
| a | Zero dropped packets in a synthetic recorder test (idle vs active page; 400,000 + 400,000 + 2 x 50,000) | Doc 161 text and tables; harness `research/design157/observer_check.py` (real callback, real recorder, dummy login, generated packets). **No raw result file is saved** - only `docs/161` and `docs/162` carry the numbers (the Doc 154 packet tests *are* saved in `doc154/measurements.json`: 15,000/15,000 and 3,400/3,400 verified in order, 0 drops, 0 torn). | Anything about the broker, the network, or the strategy loop. It tests that the local parser + recorder queue + writer keep order under load. | Doc 154 part VERIFIED (saved). Doc 161/162 section 20 numbers: arithmetic consistent (26.75 -> 27.85 = +1.10; 109.50 -> 127.30 = +17.80; 8 x 50,000 x 2 + 2 x 50,000 = 900,000) but UNVERIFIABLE from stored evidence. |
| b | Zero broker-side drops live | `data/logs/feed.log`: "stopped (recorder 2026-12-21.jsonl.gz: 0 dropped, 4470726 lines; 0 bad packets)". `dropped` is `Recorder.dropped` = the local 1,000,000-slot queue overflowing (`apex/feed_core.py:353-382`). `bad packets` = packets the parser could not apply. No reconnect, no "no packets for 30 s" line on 21 Dec. Slow-step samples show `torn_rows: 0` in all 383. | Whether the broker sent every exchange update. The Breeze tick stream carries no sequence number and the code has no gap accounting, so a missed packet is invisible. The only liveness check is 30 s of total silence (`feed_breeze.py:714`). | INSUFFICIENT EVIDENCE for "no broker-side loss". Doc 154 and Doc 162 both say this correctly ("only covers data received locally"; "cannot establish ... guaranteed live tick delivery"). Not a false claim - but nobody should repeat it as "no ticks missed". |
| c | Zero missed decisions | Doc 154 is explicit that the engine evaluates the latest quote once per step and that intermediate prints are never evaluated. 21 Dec: 9.66 % of steps over 100 ms, 456 over 300 ms, up to 180 feed updates arriving inside one slow step. | - | The claim is not made, and would be INCORRECT if made. Every step over 100 ms is a late decision; bursts of 20-30 requests were decided 0.3-0.5 s late on 21 Dec. |
| d | Zero missed transient events | The observer publishes once a second, the engine publishes state twice a second, the browser polls the observer file once a second, option-swing and AVWAP anchors sample at 1 Hz with a single-pass consistency check that skips busy rows (`dashboard_anchors.py:251-262`). | Anything shorter than those intervals. A spike and reversal inside one second is invisible to every new display feature. | Not claimed. Doc 161 says "the display cannot observe or score every individual exchange tick". Correct. |
| e | Zero stale observations | Guards exist: candle older than 5 s rejected (`breadth_live.py:95`), observer report older than 3.5 s ignored by the browser (`insight-stocks.js:40`, `insight-levels.js:246/303/452`), quote rows need `recv_ns` within 5 s and last trade within 60 s (`dashboard_anchors.py:139`), reconnect generation resets. | That the guards behave on a real feed. Tested only with generated data. Two untested dependencies: (i) the candle test `0 <= now - t` uses the PC clock against the exchange stamp - a laptop clock running behind rejects every candle silently; (ii) the observer runs at IDLE priority on a machine that is CPU-saturated on mains, so its 1 Hz file can arrive late and the 3.5 s window (observer 1 s + poll 1 s + publish 0.5 s already uses 2.5 s) can expire - the 20-point stock block would flicker to "unavailable". | IMPLEMENTED BUT UNVALIDATED. |
| f | Unchanged engine latency from the expanded dashboard | Section 20: callback median +1.10 us, p99 +17.80 us with the page active; table-read p95 unchanged. | The engine step. The harness has no strategy loop (the doc says so). The idle control is not the previous dashboard. The engine-side additions (`attach_quotes`, `alignment.view`) are not in that test at all. | Doc 162's own wording ("cannot establish zero latency cost") is right. Claim as worded: VERIFIED WITH LIMITATIONS for the feed callback only; UNVERIFIABLE WITHOUT A FUTURE TEST for the engine. |

#### 2.1 Is the section 20 test design fair?

- **Alternation**: idle, active, active, idle, active, idle, idle, active, twice. Balanced ABBA order - good practice,
  it cancels linear drift. Eight batches a side is small; no spread is reported, only medians of batch statistics.
- **Discarded first fixture**: discarding a run because the fixture went stale is legitimate and is disclosed. The
  earlier sequential trial that showed a large penalty (22.10 -> 36.15 us at 20 Hz) is also disclosed.
- **The "ten times the cadence" numbers** are in `docs/161` lines 58-69: callback median 50.40 us at 20 Hz vs 24.55
  idle; p99 211.20 vs 88.40; overlapping reads 13/141 vs 2/64. Doc 161 then notes that the observer-off control in
  that same phase was just as slow (53.70 us vs 25.60 us), so the 20 Hz slowdown cannot be pinned on the page. That is
  honest and it also means the sequential design could not answer the question. Doc 162's one-line summary "Results
  at ten times the publication cadence were slower still" drops that caveat.
- **Is +1.10 us / +17.80 us meaningful?** As a cost, no: a feed callback is ~27 us and the engine step is 10-50 ms.
  As a measurement, the median difference is 4 % and probably inside noise; the p99 difference (+16 %) appeared in
  both warmed runs (+16.85, +17.80 us), so a small real contention effect on the same computer is likely. Neither
  matters for trading. What matters is that a real Chrome tab, GPU paint and layout were outside the measure.
- **"Reads overlapping a write after retries: 3 of 166"** is the most important line in the table and the least
  explained. The reader is `Table.snapshot()` (`apex/table.py:149-169`). When a row is still mid-write after the retry
  budget, the snapshot **returns that row as read** and only counts it in `last_torn`. Nothing in the engine discards
  it (`last_torn` is read only for the diagnostic at `engine_main.py:2653`). So a torn read is not "a sample left
  unusable", as Doc 161 puts it - the engine would use a row that mixes old and new fields (for example a new last
  price with the old bid/ask) for that one step. The idle condition showed the same thing (8/147 in the first warmed
  run), so it is not caused by the dashboard; it is a property of the table under a flat-out synthetic writer. Live
  traffic is ~190 messages a second on average, far below the test, and all 383 slow-step samples on 21 Dec show
  `torn_rows: 0`. But torn rows are only recorded on slow steps; there is no day total. Pre-existing design, not
  ChatGPT's; severity MEDIUM as an unmeasured integrity gap; the fix is to count it every step and to carry the
  previous value for a torn row.

---

### 3. Review of `research/audits/doc154/changes.diff`

I read every hunk against the current source.

#### 3.1 Per-pass quote cache (`apex/engine/weather.py:628-641`, `engine_main.py:2223, 2242, 889`)

- Created fresh in `run_books` for each pass and popped after the pass. Key =
  `(now_s, direction, spot, key, id, strike, rr, expiry, ltp, bid, ask, iv, delta, gamma, theta_min, age)`.
- Forward-as-spot books get their own dict (`engine_main.py:2242`), sharing only the counter. Correct: spot is also
  in the key, so even a shared dict could not mix them.
- Cached parts: v2 market block, v3 items 1-62, v4 structure/cross/option/chain/flow, v5 seven market items. Not
  cached (still per book): own-day history, trigger text, agreement, peers, saver state, request log, lineage.
- I checked the things that would break it:
  - Fields set in `photo()` before the cache is consulted (lines 648-697) depend only on ctx, direction and contract -
    so `shared["v2"] = out.copy()` carries nothing book-specific. OK.
  - `_market_v3`, the five v4 functions and the v5 functions are now handed an empty dict instead of the running
    photograph. I searched each for reads of earlier fields: none in v3; one in v4 (`weather4.py:549` reads
    `fut_oi_chg5`) which is written four lines earlier by the same function into the same dict. OK.
  - No use of `book` or `why` inside the cached blocks. OK.
  - Failures are never cached (v3: assignment after the call; v4: only `if not errs`; v5: assignment after `finally`).
  - The only place a per-book ctx copy is made (`engine_main.py:2488`, the `edge_clock` volatility override) is local
    to the gate check and is not the ctx passed to the photograph. OK.
  - A trade closing inside the pass does not affect cached market fields (they do not depend on books).
- **Live evidence**: 21 Dec day file, 1,004 trigger photographs, zero `v2_error`/`v3_error`/`v4_error`/`v5_error`
  flags; field counts 472/474/473/459 against 472/474/459/470 on 18 Dec. Within a single step all books carry
  identical market fields; fields that differ inside a same-second group are groups that span two or three steps
  (verified on the 10:28:44 and 09:55:55 groups: different `trigger_t`).
- "Matching premium outcome calculations fell from 393 to 12": a profiler count from the harness; plausible given
  the key (12 distinct contract/direction/quote combinations), consistent with live 29 photos / 27 reused.
  VERIFIED WITH LIMITATIONS (reported figure; live reuse observed).
- Residual risk (LOW): the key trusts that two option dicts with identical listed fields are identical in every other
  field the market blocks read (depth, OI, volumes). True today because books share the `by_key` row; a future book
  that passes a modified contract view with the same 13 listed values would silently receive another book's market
  fields. Photograph fields are observer-only, except where frozen rule books read them.

#### 3.2 Peer totals (`apex/engine/weather4.py:582-674`)

- Cached per (side, include-generated) with a stamp of every book's `(name, id(trades), len(trades), pos key/entry)`.
  An open, a close or a replaced trade list inside the pass changes the stamp. Correct for append-only lists.
- The requesting book is removed afterwards (counts, family, last-five list). I walked old against new for: self
  exclusion, generated/twin exclusion, family busy/free, tie order on equal exit times (stable sort, reversed scan),
  the "five or None" rule. Equivalent.
- `parity.py` covers exactly this: 162 books x 2 sides x 2 position states = 648 comparisons against the earlier
  module, with one shared cache dict across all of them and a mid-test change of positions (so the stamp path is
  exercised). Good test.
- LOW: an in-place edit of a closed trade's `pnl_rs` without changing the list length would not invalidate. Nothing
  does that today.

#### 3.3 Conductor position copy (`apex/engine/conductor.py:42-54, 825`)

- Shallow-copies the photograph dict, deep-copies only non-scalar values, and seeds the deepcopy memo so the rest of
  the position is copied normally. Falls back to plain deepcopy for anything unexpected. numpy scalars are not in the
  scalar set, so they are deep-copied. Correct; accounts cannot alias each other's nested evidence.
- `parity.py` checks 1,237 real 18 Dec trades: equal to `copy.deepcopy` and a distinct photograph object.

#### 3.4 Reused log handles (`conductor.py:436-474`, `engine_main.py:329-345, 586, 3062`)

- One append handle per account per day, flushed each step, closed on day change, end of day and clean stop.
- `apex/fsutil.replace` is **not** used here, and should not be: these are append-only logs, not atomic swaps. The
  panel writer (`indpanel.py:179-187`) still uses `fsutil.replace` with the snapshot budget. Correct on both counts.
- LOW defect: on `OSError` the batch is put back for retry and the handle is closed. If the error came from `flush()`
  after `write()` had already buffered the text, `close()` flushes again; if that succeeds the rows are on disk *and*
  queued, so they are written twice. Minimal case: `write` OK -> `flush` raises a transient sharing violation ->
  `_close_handle()` -> `fh.close()` succeeds -> next step appends the same rows again. Effect: duplicate lines in
  `<account>_<day>.jsonl`. Anything that counts or sums that file (the Doc 162 evidence extracts do) would
  double-count. Not seen in the 21 Dec files as far as the phase timings show (no errors recorded).
- Operational: ~39 files stay open all session. On Windows another process can read them but cannot rename or delete
  them until the engine stops (disclosed in Doc 154).
- A flush is not a disk sync (disclosed).

#### 3.5 "Asynchronous saves" and what an abrupt stop loses (`engine_main.py:2288-2339`, `paper.py:2025-2172`)

- The whole books file (about 20 MB by the close) is rebuilt as chunks on the engine thread, then written and
  atomically swapped by a daemon thread. Atomic swap means a kill leaves the last complete file, never half a file.
- New on 21 Dec: any change of `pressure_at` on the four Summit accounts forces an immediate full save
  (`engine_main.py:2303-2306`). Sensible for restart safety; each one costs a snapshot build on the engine thread.
- What is lost if the process dies before the queued save lands (daemon thread, no join on a crash):
  - a fill or exit from the last step(s): the day file still shows the old state while the account's `.jsonl` log
    (flushed on the step) already has the row. After restart the account is flat or still holding, against its own
    log. It can then take the same signal again (a second paper entry) or re-manage a position already closed.
  - a pressure arm/clear: the restarted engine has the previous state, so a pressure exit can be skipped or re-armed.
- This is not hypothetical on this machine: `data/logs/supervisor.log` shows the engine dying and being restarted
  twice in one session on 16 Dec (12:18:10 and 13:40:41, exit code 4294967295, 26 s and 22 s standstill).
- Doc 162 says "A queued save can still be lost in an abrupt shutdown" and "private restart tests exercised
  interrupted feeds ... and a replacement engine". I found no saved artefact of those restart tests in the Doc 153/154
  folders. Paper-only today, so severity MEDIUM (evidence integrity). It would be HIGH with real orders.
- Save health on 21 Dec: 927 requested, 927 committed, lag 0, errors 0, longest write 311 ms. Clean.

#### 3.6 The post-close stall

- 18 Dec 15:47:22: `SLOW TICK 82750 ms`, 82.7 s in `step:day`.
- **21 Dec 15:47:41: `SLOW TICK 101203 ms`, 101.1 s in `step:day`, thread CPU 97.2 s** (so it is computation in the
  end-of-day close-and-learn, not a lock), with 2,052 feed updates arriving meanwhile.
- It happens after flatten, so no position is exposed. But the engine heartbeat stops for 100 s, the supervisor's stop
  budget is 180 s (supervisor.log, 15-16 Dec), and the stall grew 22 % in one session. Doc 162 mentions only the
  earlier figure. MEDIUM, operational; INCOMPLETE reporting.

#### 3.7 Is there a parity test proving decisions are unchanged?

- `doc154/parity.py`: compares (i) peer fields old vs new on the 18 Dec ledger, (ii) the position copy against
  deepcopy, (iii) the panel file byte-for-byte. It does **not** compare the cached market fields or any decision.
- `doc154/burst.py` / `packets.py`: a digest of positions, conviction, trigger records and agreement counts matched
  old vs new on a synthetic 60-signal burst; all 166 book states and 39 account logs matched once publication was
  clocked identically. Saved in `measurements.json` (`traded_row.before/after.digest` identical;
  `wall_clock_diagnostic` digests differ, explained by the wall-clock `best_prem` dependency).
- `doc153/engine_bench.py`: 700 synthetic steps, same digest before and after.
- None of these is a real recorded day. There is no end-to-end "same tape, same trades" proof (the owner's no-replay
  rule excluded it). Verdict for "decisions unchanged": VERIFIED WITH LIMITATIONS on synthetic input; my code reading
  found no path by which the caches could change a decision, because the cached values are photograph fields.
- Worth keeping from Doc 154: it found that stored `best_prem` depends on wall-clock publication timing in *both*
  builds. That is a genuine pre-existing non-determinism (a display publisher writes into position state) and it means
  no two runs of this engine are bit-identical. Good catch, honestly reported, not fixed.

---

### 4. The data path added after the 21 Dec close (Docs 157-161)

#### 4.1 Proof that none of it has run live

- File times: `alignment.py` 19:53, `engine_main.py` 20:20, `dashboard_evidence.py` 20:21, `feed_breeze.py` 21:02,
  `gateway.py` 21:05, `breadth_live.py` 21:22, `dashboard_anchors.py` 21:33, `option_swings.py` 21:33,
  `insights.js` 22:25 - all after the 15:50 stop.
- The 21 Dec perf log has no "dashboard quotes" or "conductor alignment" phase (the names those calls are timed under).
- `apex/static/live/nifty_breadth.json` and `data/learning/observer_close_*.json` do not exist.
- `feed.log` for 21 Dec has no observer line.

So the engine and the feed process that will start next are not the ones that ran on 21 Dec. Doc 162 says "The morning
logs cannot validate those later additions" - correct, and it should be read as: **the section 14 numbers describe a
build that no longer exists**.

#### 4.2 What is untested live, item by item

| Item | Where | Added work | Never exercised live |
|---|---|---|---|
| `attach_quotes` | `engine_main.py:2960`, `dashboard_evidence.py:12-59` | Per publish (2 Hz): one pass over the hero rows and the equity rows, ~8 dict fields each; no universe scan; inside `_safe`. Tens of microseconds to low milliseconds. | Real depth/age columns; behaviour when a column is missing (the whole enrichment is skipped, `published_s` is not set, the LIVE panel rejects the frame - by design). |
| `alignment.view` | `engine_main.py:2398`, `alignment.py:31-75` | Per conductor view: a loop over <= 5 members. Negligible. | Real mixed holdings; the `edge_clock` substitution. |
| Observer launch | `feed_breeze.py:685-702, 787-789` | A thread in the **feed** process starts right after login, reads the security master from the SDK's zip and pipes it to a child. | Startup interleaving with `build()`/`connect()` on a real morning; child start failure. |
| 50-stock candle observer | `breadth_live.py` | Separate process, IDLE priority, own socket, own reads of the shared table at 1 Hz, one small JSON file a second. | The login handoff, the 50 room joins, real candle format and timing, reconnect, a full session. |
| Anchors / option swings | `dashboard_anchors.py`, `option_swings.py` | In the observer process: one copy of the table rows a second; re-reads `avwap_<day>.jsonl` once a minute; writes `observer_close_<day>.json` in the last 35 s. | All of it. |
| Gateway route | `gateway.py:275-316` | One small file read per browser poll (1 Hz). | - |
| Browser scoring | `insights.js`, `insight-*.js` | Per state frame (2 Hz): candidate scoring across strikes, bounded history (12 frames / 5 s), 240 ms paint coalescing, sessionStorage journal of <= 32 snapshots. | A real six-hour session in the owner's real browser (memory growth, tab throttling when hidden, behaviour while the machine is CPU-bound). |

#### 4.3 Contention

- **GIL**: the observer is a separate process (`subprocess.Popen`, `breadth_live.py:187`), so it never holds the
  engine's or the feed's interpreter lock. Good design. The only in-process additions are the two cheap calls above
  and the one-off bootstrap thread in the feed.
- **CPU**: the engine is CPU-bound on mains (9.7 % of steps over 100 ms). The observer is IDLE priority, the feed and
  engine are above normal (`run_apex.py:113-118`), so the trading path is protected and the observer is what starves.
  Consequence is on the display (section 2, row e), not on trading.
- **Shared memory**: the table has one writer (the feed). The observer is a third reader and writes nothing to it
  (`dashboard_anchors.py:251-262` reads once, checks the per-row sequence before and after, drops unstable rows - a
  stricter rule than the engine's own snapshot). Readers do not slow the writer. No new risk.
- **Disk**: one more 1 Hz atomic file swap on a machine where Defender locks have caused swap failures before
  (12-13 Nov). The observer uses `fsutil.write_text(..., budget_s=0.05, must=False)` - it gives up rather than wait.
  Right choice.

#### 4.4 A second market-data connection

- The observer opens a second socket to `breezeapi.icicidirect.com`, path `ohlcvstream`, with the same user id and
  session key as the tick stream, and joins 50 rooms of the form `4.1!<token>` (`breadth_live.py:141-147`).
- This mirrors what the official SDK does itself: `breeze_connect.py` keeps two socket handlers
  (`sio_rate_refresh_handler` for ticks, `sio_ohlcv_stream_handler` for candles) and connects the second to
  `LIVE_OHLC_STREAM_URL` with `socketio_path='ohlcvstream'` when `subscribe_feeds(..., interval=...)` is called. The
  official README lists `1second`, `1minute`, `5minute`, `30minute` as valid stream intervals. So a tick socket plus a
  candle socket on one session is the broker's intended pattern. That lowers the risk considerably.
- Documented limits (official sources only): ICICI Direct's FAQ gives 100 API calls a minute and 5,000 a day; the SDK
  README gives a combined 10 orders a second. **Neither the README nor the FAQ states a limit on streaming
  subscriptions or on concurrent socket connections.** The observer makes no REST calls, so it does not touch the
  call allowance (the feed already spends its 500 chain polls: feed.log 15:43). Whether 50 one-second candle rooms on
  top of 143-167 tick streams is within an undocumented cap is UNVERIFIABLE WITHOUT A FUTURE TEST. Doc 162 says the
  same ("successful symbol matching is distinct from verifying all 50 live subscriptions").
- Unknown and worth watching on the first morning: whether authenticating a second socket affects the first; whether
  the candle stream is entitled on this account; whether 1-second candles for 50 names arrive every second or only on
  trades (a name with no trade in a second sends nothing, and the display's stock block ages it out).
- There is **no preflight** for the candle stream. `run_apex.py preflight` checks the tick stream handshake only.

#### 4.5 Credentials

- Passed from the feed to the child as one JSON line on the child's standard input, never in a file, an argument or
  an environment variable (`breadth_live.py:181-194`); the parent deletes its copies; the child's exception handler
  deliberately prints nothing (`:160-161`, `:281-282`). The harness asserts the dummy login never appears in
  arguments or output. I did not open `secrets/` or print any value. This is handled well.
- Side effect of the silence: a rejected login or refused subscription produces **no log line anywhere**. The only
  trace is the `status` text in the JSON file ("Connecting...", "Candle feed disconnected"). LOW/MEDIUM
  (diagnosability): log the exception type, as `feed_breeze.py:691` already does for the launch.

#### 4.6 Failure isolation

- Observer never starts / import fails: feed logs "Nifty observer unavailable", carries on. Good.
- Observer crashes or hangs mid-session: **nothing restarts it.** `launch()` just waits for the feed's stop event
  (`breadth_live.py:195`). Breadth is gone for the day; the browser ages the last file out after 3.5 s. Trading is
  unaffected. MEDIUM for the feature (20 of the 100 LIVE points), none for trading.
- Feed dies or is killed: the child sees end-of-file on its input and exits (`:246`, `parent_open`). No orphan. Good.
- Candle socket goes quiet: reconnect after 35 s of silence inside 09:15-15:30, back-off 2 s doubling to 60 s.
- Tick-stream reconnect: bumps the table's `reconnects` counter; the anchors reset on a changed generation. Good.
- Stale report: browser 3.5 s, candle 5 s - see section 2 row e for the two ways these can misfire.
- `APEX_NIFTY50=0` switches the observer off (`:176`). A clean kill switch.

#### 4.7 Launcher

`run_apex.py` now defaults `APEX_SUMMIT_LIVE=entry_plan_pressure` in live and preflight when no override is set, and
adds `summit_preflight`. That is a policy change (other auditors cover it); for my scope: preflight constructs the four
policies without opening the engine, and does not test the candle stream.

---

### 5. "Browser-only calculation implies zero engine impact"

Doc 161 says the last revision "adds no code to the trading loop" and that "zero overhead on shared hardware remains
unproved". Both halves are right; the second is the one that matters here.

- Same computer, and it is CPU-limited when plugged in. A Chrome tab doing scoring and layout twice a second competes
  for the same cores. The engine's raised priority protects it from the *observer*; Chrome's renderer runs at normal
  priority, below the engine, so in principle the engine wins - but the mains slowdown is unexplained and may be
  thermal or power-limit throttling, in which case any extra heat from the browser slows everything.
- The state frame is bigger (`attach_quotes` adds ~8 fields per hero row plus futures fields). The engine encodes it
  (`table.py:203-219`), the gateway re-stamps and sends it (`gateway.py:252-265`), the browser parses it. `publish`
  was already 4.4 ms mean and up to 130 ms on 21 Dec, and was the dominant phase in 32 steps over 300 ms.
- Back-pressure: the gateway is a separate process and sends with `await ws.send_text`, so a slow browser stalls only
  that socket's pump; the engine writes to shared memory and never waits for a reader. Structurally the engine cannot
  be blocked by the browser. Good.
- Silent failure mode worth knowing: `write_state` drops the whole publication if the encoded state exceeds 2 MB
  (`table.py:214-215`). Far away today (~80-100 KB), but there is no log line if it ever happens.
- What the section 20 test measured is the feed callback while a headless page was fed fixtures. It did not measure
  the engine step with a real page open. The honest status is "no measurable effect on the feed callback in a
  synthetic rig; engine effect unmeasured".

---

### 6. Tests I would require before trusting any of this (proposed, not run)

1. **Shadow-timing A/B on one recorded tape** (needs the owner's permission for a replay): same tape, three builds
   (18 Dec code, 21 Dec morning code, current), battery and mains each, three repeats. Record per-step histograms by
   phase with book count and request count on every row. Accept if: decision digest identical; p99 step no worse;
   step time for a 60-request burst under 500 ms on mains.
2. **Burst injection on the live build outside market hours**: inject 30, 45, 60, 75 simultaneous requests against the
   real afternoon history. Accept: 60 requests under 600 ms on mains; no step over 1 s.
3. **Live burst ledger**: every step with >= 10 photographs writes (requests, reused, books ms, step ms, power state).
   Two weeks of that answers the attribution question without a replay.
4. **Live gap accounting**: per instrument, count exchange-timestamp regressions, last-trade-time gaps while the
   cumulative quantity jumped, and seconds with no packet for a contract that had a trade (cross-check against the
   candle stream once it exists). Reconcile cumulative traded quantity at 15:30 with the broker's day figure.
5. **Torn-row counter on every step**, with a day total in the perf log. Accept: zero rows used torn; carry the
   previous value instead.
6. **Kill test**: kill the engine (no clean stop) at five points - just after a trigger, between trigger and fill,
   just after a fill, just after a pressure arm, just after an exit. After restart compare the books file with the
   account log. Accept: no duplicate entry, no lost exit, pressure state equal to the log.
7. **Observer fault injection**: wrong login; 49 of 50 rooms accepted; candles 6 s late; PC clock 3 s behind; kill the
   child at 10:00; suspend the child for 10 s. Accept: tick stream unaffected in every case; display shows
   "unavailable" within 5 s; a log line names the cause; the child is restarted.
8. **First live morning of the new path**: run with `APEX_NIFTY50=0` for the first hour, then on, and compare engine
   step tails and feed callback times across the two hours on the same day.
9. **Real-browser soak**: the owner's own Chrome, six hours, with the page visible, hidden and minimised; record
   memory, long tasks and the engine's step tail alongside.
10. **Once-a-second phase budget**: split "quant view" and "avwap" into measured sub-parts; move anything display-only
    off the engine thread. Accept: one-hz phase under 100 ms p99.
11. **End-of-day close**: time each part of `step:day`; accept under 30 s, or move learning to after the engine stops.
12. **Duplicate-row test for the account log**: make `flush` fail once after a successful `write`; assert each row
    appears exactly once.

---

### 7. Claim ledger - Doc 162 sections 13, 14, 20

#### Section 13

| # | Claim | Verdict | Basis |
|---|---|---|---|
| 13.1 | Chrome open-trade update 14.2 -> 8.3 ms median, 18.5 -> 13.0 p95 | VERIFIED WITH LIMITATIONS | Matches `docs/153` and `doc153/measurements.json`; mock socket, 3 pairs, headless, local fonts. |
| 13.2 | Synthetic engine mean 5.229 -> 4.919 ms, p99 12.586 -> 12.582 | VERIFIED WITH LIMITATIONS | As reported; three "before" runs then three "after" (not alternated); ranges overlap (Doc 153 says so). No practical change. |
| 13.3 | 60 simultaneous requests: trigger 120.7 -> 47.9 ms; max 183.8 -> 81.1 | VERIFIED WITH LIMITATIONS | `doc154/measurements.json` `bench_median_of_3`. Synthetic; understates live by ~10x (section 1.5). |
| 13.4 | Five of six stalls coincided with large trigger groups; sixth at the next fill | VERIFIED | engine.log SLOW TICK lines 18 Dec + day file groups (63, 56, 54, 48, 48, 13). |
| 13.5 | Caches scoped to one book pass, separate forward-as-spot context | VERIFIED | `engine_main.py:2223, 2242, 889`. |
| 13.6 | Premium outcome calculations 393 -> 12 | VERIFIED WITH LIMITATIONS | Profiler figure, not saved separately; live reuse 27 of 29 observed. |
| 13.7 | Peer totals account for the requesting book and trade-list changes | VERIFIED | Code + `parity.py` (648 checks). |
| 13.8 | Conductor copies nested evidence independently | VERIFIED | `conductor.py:42-54`; 1,237 copies equal to deepcopy. |
| 13.9 | Log handles reused and flushed, with retry | VERIFIED WITH LIMITATIONS | Works; duplicate-row edge case (3.4). |
| 13.10 | Indicator panel encoded in one pass | VERIFIED | `indpanel.py:179-187`, byte-identical. |
| 13.11 | Trade changes and pressure arming queue asynchronous saves | PARTIALLY VERIFIED | The write is asynchronous; the snapshot build is not and cost up to 425 ms on 21 Dec. |
| 13.12 | Private restart tests exercised interrupted feeds, missing spot/futures, replacement engine | INSUFFICIENT EVIDENCE | No saved artefact found in the Doc 153/154 evidence. |
| 13.13 | A queued save can be lost on abrupt shutdown | VERIFIED (a correct admission) | `paper.py:2025-2172`; consequences in 3.5. |
| 13.14 | The earlier 82.75 s post-close stall was a distinct problem | MISLEADING by omission | Distinct, yes; "earlier", no - it recurred at 101.2 s on 21 Dec. |
| 13.15 | "Synthetic maxima do not bound production latency" | VERIFIED | Live 315-470 ms vs synthetic 48-81 ms. |

#### Section 14

| # | Claim | Verdict | Basis |
|---|---|---|---|
| 14.1 | All seven table rows, both days | VERIFIED | Section 1.1. |
| 14.2 | Rate above 300 ms 0.93 % -> 0.22 % | VERIFIED | |
| 14.3 | Largest Monday minute labelled 15:23 | VERIFIED | Actual step 15:24:00.578 (label lag). |
| 14.4 | "Peak phase values can come from different steps" | VERIFIED | 544 ms books = 10:28:25; 595 ms one-hz = 14:44:00; 882 ms step = 15:24:00. |
| 14.5 | "The two days differ in volume, activity, processing demand and background work" | VERIFIED, but under-specified | The differences that matter are not named: burst size (63 vs 35), battery minutes (86 vs 20), four extra accounts, +10 % feed traffic. |
| 14.6 | "Cannot isolate the effect of a particular patch" | VERIFIED | Section 1.7. |
| 14.7 | Section 01 summary: "steps exceeding one second fell from six ... to zero" as the operational improvement | MISLEADING without the burst-size caveat | The triggering condition did not recur on 21 Dec. |
| 14.8 | `attach_quotes` enriches published copies only | VERIFIED (by reading) / IMPLEMENTED BUT UNVALIDATED (live) | `engine_main.py:2960`. |
| 14.9 | Primary feed keeps its earlier subscriptions | VERIFIED (by reading) | Diff of `feed_breeze.py` vs HEAD adds only the observer bootstrap. But the feed process file was edited at 21:02 and has not run since. |
| 14.10 | Separate low-priority process requests one-second candles for the 50 constituents | IMPLEMENTED BUT UNVALIDATED | Never connected to the broker. |
| 14.11 | "The morning logs cannot validate those later additions" | VERIFIED | Section 4.1. |
| 14.12 | "The synthetic observer used dummy access" | VERIFIED | `observer_check.py:74, 168`. |

#### Section 20

| # | Claim | Verdict | Basis |
|---|---|---|---|
| 20.1 | 400,000 + 400,000 packets, none dropped, reordered or malformed | UNVERIFIABLE from stored evidence (no result file); plausible | Harness exists; numbers only in Docs 161/162. |
| 20.2 | Callback median 26.75 / 27.85 us; p99 109.50 / 127.30 us | UNVERIFIABLE from stored evidence; arithmetic consistent | |
| 20.3 | 10 Hz table read p95 2,061.7 / 2,060.9 us | UNVERIFIABLE from stored evidence | |
| 20.4 | Reads overlapping a write after retries 0/148 vs 3/166 | UNVERIFIABLE as numbers; the mechanism is real and under-explained | Torn rows are used, not discarded (2.1). |
| 20.5 | 54 timed dashboard updates, median 2.4 ms, p95 3.4 ms | UNVERIFIABLE from stored evidence | Excludes layout, paint, network (disclosed). |
| 20.6 | "Results at ten times the publication cadence were slower still" | MISLEADING by compression | True, but Doc 161 shows the control without the observer was equally slow in that phase. |
| 20.7 | 108 Python tests, seven JS suites, 17 widths, 1,476 comparisons, 10,000 cases | Reported; not re-run (read-only) | Test files exist. |
| 20.8 | First alternating fixture discarded, final fixture refreshed both conditions | VERIFIED as disclosed | Doc 161 lines 73-75. |
| 20.9 | "Cannot establish zero latency cost, parity with the previous UI, or guaranteed live tick delivery" | VERIFIED | The correct conclusion. |
| 20.10 | Section 22: "the change with the strongest operating evidence is lower observed burst latency" | VERIFIED WITH LIMITATIONS | True relative to the rest of the pack; supported at matched burst size (1.5); one day; large bursts untested live. |

---

### 8. Findings by severity

No CRITICAL finding. Nothing here can move money: the account is paper-only.

**HIGH**

- H1. The build that will run next has never run live, and the published performance numbers describe a different
  build. `engine_main.py` (20:20), `feed_breeze.py` (21:02), `gateway.py` (21:05) and six new modules were written
  after the 21 Dec close; the next session is expiry day. No preflight covers the candle stream. (Section 4.1, 4.4.)
- H2. "Zero steps over one second" is not evidence that the stall is fixed: the 48-63-fill bursts that caused all the
  18 Dec stalls did not occur on 21 Dec (max 35). Live cost on 21 Dec was 11-18 ms of book time per request.
  (Section 1.5.) Minimal example: 18 Dec 11:35:27, 63 fills, 1,426 ms; 21 Dec 10:31:47, 30 fills (29 photographs),
  315 ms.

**MEDIUM**

- M1. The once-a-second phase is now the main source of slow steps (263 of 456 on 21 Dec; day's worst step 882 ms) and
  has been 4x heavier since about 7 Dec. Untouched. `perf_2026-12-21.jsonl`, `tail.over300_by_phase`.
- M2. Snapshot preparation for "asynchronous" saves blocks the engine up to 425 ms (10:03:03.019, 10:28:25.019).
  `engine_main.py:2316-2319`.
- M3. Abrupt stop can leave the books file behind the account log: duplicate or lost paper trade, wrong pressure state
  after restart. Engine did die twice on 16 Dec. `paper.py:2025-2172`; supervisor.log 16 Dec 12:18, 13:40.
- M4. Post-close day processing grew from 82.75 s to 101.2 s (97 s CPU) and is not reported for 21 Dec.
  engine.log 2026-12-21 15:47:41.
- M5. Torn table rows are returned to the engine as read; counted only on slow steps. Pre-existing. `table.py:149-169`.
- M6. Observer has no restart, no logging of connection failures, and two untested stale-data dependencies (PC clock
  vs candle stamp; IDLE priority vs a 3.5 s freshness window). `breadth_live.py:95, 160-161, 186, 195`.
- M7. No live gap accounting on the tick stream; "0 dropped" is a local queue counter. `feed_core.py:353-382`.
- M8. Synthetic burst bench understates live cost about tenfold; its figures appear in Doc 162's summary table
  without that scale. `doc154/measurements.json` vs engine.log 18 Dec.

**LOW**

- L1. Possible duplicate account-log rows after a failed flush. `conductor.py:456-474`.
- L2. Minute labels lag the wall clock by almost a minute. `perf_*.jsonl`.
- L3. Section 20 numbers have no saved raw result file.
- L4. `write_state` silently drops a publication over 2 MB. `table.py:214-215`.
- L5. Quote-cache key assumes identical unlisted contract fields. `weather.py:628-641`.

**RESEARCH**

- R1. Why is the engine 5-7x slower on mains? It dwarfs every optimisation in Docs 153-154 (p50 8 ms vs 35-48 ms on
  the same day). `battery-report.html` in the repo root suggests someone has started looking.
- R2. 9.7 % of steps miss the 100 ms target; does a late decision cost fill quality? Join `fill_delay_s`/`fill_slip`
  on the trades to the step time of the trigger step.

---

### 9. Trying to break my own three strongest findings

1. *"The matched-burst comparison is an artefact of the fast battery state."* Checked: the five 21 Dec bursts I used
   were at 09:58-11:11, all on mains (battery was 12:05-12:29 only), minute p50 34-50 ms - the slow state. The one
   fast-state burst (09:20:59, p50 13.5 ms, books 100 ms) I excluded. Finding survives. Weakness that remains: for
   the earlier days I have minute maxima, not the exact step, so some "before" values may belong to another step in
   the same minute; that could overstate the improvement, not create it (the six logged 18 Dec stalls are exact).
2. *"Zero over 1 s is confounded by burst size" - perhaps large bursts are simply impossible now.* The roster grew
   (166 books), the family books that fire together are unchanged, and 14-18 Dec had 4-32 bursts of 30+ every day.
   21 Dec had 3, max 35. Nothing in the patches limits burst size. Survives.
3. *"The new path never ran live" - perhaps the files were only touched, not changed, after the close.* The 21 Dec
   perf log lacks the two phase names the new calls are timed under, the observer's output files do not exist, and
   feed.log has no observer line. The code that ran cannot have contained them. Survives. (I cannot say what else in
   `engine_main.py` changed after 15:50 - there is no commit to diff against.)

---

### 10. What ChatGPT did well here

- Every number I could recompute was right, to the last digit.
- Doc 154 is a good piece of engineering diagnosis: it joined the log to the trade file, found that the cost was
  per-book repetition on a shared contract, and fixed that rather than hiding it. The cache design is conservative
  (per pass, never cache a failure, separate forward context, fall back to the old path on anything odd).
- It added the per-step `tail` record to the live perf log. That one change is why I could do section 1.5 and 1.6 at
  all. It is the most valuable thing in Docs 153-154.
- It found and disclosed a real pre-existing non-determinism (`best_prem` depends on wall-clock publishing).
- It ran the mains/battery analysis itself and refused to recommend "trade on battery".
- The observer is a separate, idle-priority process with credentials passed over a pipe, a kill switch, and
  end-of-file shutdown. Those are the right structural choices.
- The caveats are mostly written down: "isolated workload", "does not establish a live upper bound", "cannot isolate
  the effect of a particular patch", "cannot establish zero latency cost".

### 11. What it did inadequately or missed

- It compared two whole days without checking burst sizes or power state, although it had both data sets in hand
  (Doc 154 itself lists the group sizes and the power windows for 18 Dec). Doing so would have shown both that the
  headline is weaker ("zero over one second") and that the underlying case is stronger (matched bursts, mains-only).
- It did not report the 21 Dec post-close stall.
- It did not look at what the new `tail` records say about the remaining slow steps (once-a-second work, save
  snapshots).
- It put synthetic figures in the summary table without their scale against live.
- It saved no raw results for section 20.
- It shipped a second broker connection with no preflight, no restart and no failure logging, the evening before an
  expiry-day session, on a machine it had itself shown to be CPU-saturated.

### 12. What I could not verify

- Any timing or test result that requires running code (all benchmarks, the 108 + 512 tests, the JS suites).
- Whether Breeze caps streaming subscriptions or concurrent sockets (not stated in the official README or FAQ).
- What changed in `engine_main.py` between the 21 Dec running build and now.
- The restart tests Doc 162 mentions (no artefact).
- Broker-side packet loss on any day (no sequence data exists).

Sources for the broker limits: [Breeze Python SDK README](https://github.com/Idirect-Tech/Breeze-Python-SDK),
[ICICI Direct Breeze API FAQ](https://icicidirect.com/faqs/f-and-o/breeze-api), and the installed SDK source
(`site-packages/breeze_connect/breeze_connect.py`, lines 75, 205-211, 381-424).
