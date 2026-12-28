# 220 · 28 December close, S/R extremes and the new paper book

**ApexOptions · 28 December 2026 · IST · Implementation and evidence handover to Claude and Gemini**

The live lead remains the existing pair. The 24 variants remain separate from the originals. The new **S/R extremes** book is a separate, prospective, all-in paper experiment owned by the existing session observer. It is visible under the two ranked tables. It has no broker route, champion vote or influence on the other books. No historical replay, market connection, portfolio change or production restart was used to validate the after-close changes.

**Readiness judgment.** The local installation and targeted offline checks passed. The afternoon watch found a real stale-screen defect. Changes have been made to the local working tree. Ordinary startup must load the new Python, gateway and observer code. An old browser tab may still hold the earlier JavaScript. No full session has run on this build. Profit, reliable fills on every signal, uninterrupted upstream ticks and unchanged live latency remain unproved. This document supersedes the *interim* rankings and counts in Docs 217–219. It does not certify every pre-existing panel or the contents of a remote clone.

## 1. What the owner asked for and where it stands

Read [the complete UI register](218_LIVE_UI_ISSUE_REGISTER_28DEC.md), [the morning review](217_LIVE_BOOKS_AND_DASHBOARD_28DEC.md) and [the card and ledger evidence](219_LIVE_CARD_AND_PAPER_LEDGER_28DEC.md) alongside this handover. The following map preserves the morning requests, the late clarifications and the limits of each result.

| Request | Implementation and evidence | Remaining uncertainty |
|---|---|---|
| Run normal paper books, 24 modified books alongside originals, thread boost, repaired environment | [Launcher](../run_apex.py) sets defaults for the normal launch and respects overrides. Windows local .venv passed offline installation, paper-only mode, lead, dashboard, 50-name roster and Shadow 24 checks. Logs confirm engine thread +2 at 08:13:43 and WebSocket reader +2 at 08:13:51, both base 12. Compare 24 remains accessible from Other books. README launch advice corrected. | The installation check neither signs in nor predicts host speed. This is the local working tree. Several assets are untracked and a GitHub clone is a separate release. |
| Monitor through the session, incl. right-side process visibility, latency and dropped ticks | The Codex activity panel tracked the managed monitoring jobs. After close, separate rows tracked agents and test workers. Local process RAM is measurable. Hosted agent RAM is unavailable. See §6 for the different counters. | The task panel is temporary. No permanent watcher was installed. No inference about complete exchange delivery is possible. |
| UI-01, 03, 04, 22, 24, 26–28. First five seconds of a trade | [Trade view and header](../apex/static/app.js), [card](../apex/static/live-card.js), [page](../apex/static/index.html). Current futures LTP, spot, basis, ATM strike, expiry and CE/PE prices, bid/ask, held marker tied to the instrument, named stock leaders and adverse turns, strongest drivers, what changed and what to watch. Premium highs/lows, trade score highs/lows with times since observation began, and daily S/R records have separate meanings. A current full-size after-fees estimate, stop distance, estimated break-even and giveback are labeled. | A missing or stale quote can make an estimate unavailable. Visible bids cannot guarantee a fill. The private browser saw no new holding. |
| UI-01 and 23. Restore probability and explain zeros | Historical book reference, comparable held outcomes, denominator, time, interval if reported, and the entry target-before-stop scenario are separated. Reference before 60 seconds, eligible held estimate to 1,800 seconds, minimum 25 matches across 15 days for the pair. Unavailable, excluded, neutral, and small rounded contributions differ. The nine points have explanations. An excluded old tile loses its active arrow. | No new probability fit or recalibration. The last call lasted nearly 50 minutes. Its late period is outside the model horizon. No arbitrary probability is substituted. |
| UI-02, 07, 20, 30, 32. Frozen sold card, tick updates and disappearing states | Receipt is independent of the current candidate. An old browser hold and 60-second sold state were removed in the earlier UI work. Freshness, reconnection and stale tile changes are detailed in §5. Tests cover entering, selling, re-entry, missing input, recovery and stable DOM. | The owner’s actual entry-to-sale screen and the next live stock reversal remain unverified. |
| UI-05, 12, 33–36. Dynamic S/R near top, raised full panel and ten extremes | [Model](../apex/static/sr-history.js), [view](../apex/static/sr-view.js), [CSS](../apex/static/sr-view.css), [daily extrema](../apex/static/insight-extremes.js). The clarified request is five **most positive** and five **most negative** scores, separately numbered. See §2. | Intraday snapshots before this change preserved only the two absolute extremes continuously. |
| UI-06. A lock looked active too early | [Pair text](../apex/engine/cmt_pair.py), [commentary](../apex/engine/commentary.py), [legacy commentary](../apex/engine/cmt_hold.py) and [voice](../apex/engine/voice.py) distinguish exact rule returns, activation and confirmed state. The displayed activation rounds up to the next paisa where needed. A ₹136.80 rule buy needs ₹161.43 to show +18% reached. A 17.89% peak stays below that trigger. A floor indicates a possible exit request. | No change to activation decisions. A rule trigger can close for a net loss. |
| UI-08–16, 19. Earlier ideas and navigation | Existing futures and eight-option AVWAP, 50-stock weighting, bid/ask, OI, S/R and seller-pressure evidence, consolidated six-factor assessment, nine tiles, named conductor peers, forecast commentary and panel jumps remain. The S/R header links directly to the raised panel. Panel jumping accounts for the visible mobile header and wrapped alerts. | These are retained capabilities with different data requirements. No claim that every input was available all day. OI and seller positioning cannot identify the intent of individual traders. No new vote was added to the live score. |
| UI-17, 18, 25, 29. Paper trades and costs | Expanded rows show precise times, duration, contract and expiry, lots and units, rule and paper prices, range, fees, gross/net, differences, result and sale explanation. Exact reconciliation in paise is confined to money breakdowns and tooltips. Whole rupees remain in headline results. Complete-day summary requires reconciliation. BOOKED TODAY, buying time and peer labels remain. | Earlier trade score history may be missing in a browser that did not observe that purchase. All four champion rows use a best-quote estimate on at least one side. |
| UI-21, 31, 35–37. All-book review, losses after profit and five independent shadow reviews | Sections 3, 4, 6 and 7. End-of-day files reconcile 171 native books, 24 variants, 660 comparison-ledger closes. Missing forecasts, failed archive saves and missing peak evidence received independent fixes. | The variants were implemented and observed prospectively. Their profitability has not been established. Neither the old four-trade lead nor the new experiment was promoted or demoted. |

## 2. What the two S/R tables mean

The header displays the current Nifty-direction S/R score. Tapping it jumps below the live trade. The green table is the five highest strictly positive distinct scores in descending order. The red table is the five lowest strictly negative distinct scores in ascending order. A score of zero is absent from both. A repeated displayed score keeps its **first** observed time and prices, even if spot or futures moves later. Five observations of the same plateau cannot fill five slots. Empty slots stay empty. These are score ranks, not five separate futures price levels or five independent tests of the market.

The source is the structure row, index 4 in [insight-model.js](../apex/static/insight-model.js), with budget 15. The held PUT reading is sign-reversed once to express Nifty direction. Tested futures support and resistance are already index-oriented. They retain their own unsigned strengths out of 100. Each record includes IST milliseconds, the score at two-decimal display precision, evidence coverage, signed points, fresh Nifty spot and futures LTP at the observation. An unavailable zone can coexist with option evidence. A missing, stale or clock-ahead futures price stays blank. No midpoint or future observation fills a gap.

Daily ranks and the separate daily extremes use the strict interval **09:15:00 < publication < 15:00:00 IST**. A live header can still move after 15:00. After 15:30, only explicit non-expiring derivatives data in the configured auction extension can update it, with cash spot blank. The scope includes date, mode and expiry. The observer stores rankings in the ordinary snapshot, including qualifying observations between journal seconds. The header uses the newest verified source. Rankings prefer the observer’s whole session. A local fallback is labeled and has its own bounded session storage. The two sources are never silently merged. Confirmations, archived history, gaps and stale values have separate clocks or labels.

**The score is normalized.** In [insight-levels.js](../apex/static/insight-levels.js) a small amount of one-sided evidence can produce a large raw score. Its signed allocation is 15 × coverage fraction × score ÷ 100. The +68 record contributed only +0.190 of 15 points. The −62 record contributed −0.116. Both were below 2% coverage. This is a reason to verify market follow-through before treating a new record as a tradable event. The scores are neither percentages of winning nor execution prices. The UI exposes coverage and weighted contribution.

### What can be recovered from 28 December

The session observer recorded 32,001 eligible daily S/R observations for its extrema. The older daily detail log contains 21,928 rows, with 18,926 usable logged structure rows in the ranking window under the auditor’s filter. **Only the absolute daily high and low are certified as extrema of the observer's eligible stream.** The other eight ranks below use the available detail subset. Stronger intrasecond scores may be absent. No missing price was reconstructed from a nearby second. See the evidence pack for the two separately labeled images.

| Rank | Positive · time IST | Spot / futures | Negative · time IST | Spot / futures |
|---|---|---|---|---|
| 1 | +68.00 · 11:44:32.496 | 25,325.60 / 25,360.00 | −62.00 · 13:36:04.615 | 25,310.25 / 25,338.20 |
| 2 | +56.41 · 09:15:32.653 | 25,261.05 / 25,322.00¹ | −58.00 · 13:36:07.572 | — |
| 3 | +56.22 · 09:15:33.155 | — | −53.50 · 12:22:58.929 | — |
| 4 | +56.00 · 11:44:15.112 | — | −53.00 · 12:28:43.683 | — |
| 5 | +53.14 · 09:15:35.163 | — | −52.50 · 13:36:02.996 | — |

¹ The earlier intraday high in Docs 217 and 218 matches that score and timestamp exactly. The full observer recorded −62 first at 13:36:04.615. The logged subset first shows it at 13:36:05.364. That 749 ms difference demonstrates why treating the journal alone as a complete history would be wrong.

## 3. S/R extremes · new standalone paper book

**Implementation.** [Observer configuration](../apex/evidence_recorder.py) → [Node observer](../apex/session_evidence.cjs) → [rank model](../apex/static/sr-history.js) → [paper state machine](../apex/static/sr-paper.js) → [quote and cost helpers](../apex/static/insight-research.js) → [session bridge](../apex/static/session-panel.js) → [paper UI](../apex/static/sr-paper-view.js). The code executes once in the existing observer. Opening a second tab does not create another account. The launcher separately checks the Node-only modules. The browser loads only the viewer. The book uses published snapshots rather than the engine’s native next-print feed. It is separate from the 24 paired accounts, with no shared cash.

1. **Hypothesis.** A newly exceptional signed reading may identify a defended level. Buying on the same print would exploit hindsight. The first distinct reading on each side establishes a baseline. A later insertion into that side’s running top five can arm a watch. Positive watches an ATM call and negative watches an ATM put. The original expiry, right, strike, score, coverage and futures trade price are frozen. Only an insertion observed now can arm. The final day ranking is never used to select an earlier trade.
2. **Confirmation.** Within 15 seconds, a separately stamped futures print must move in the indicated direction and a more recent option bid must clear the initial application-visible ask. The score must retain its sign and the trigger must remain ranked. An opposite new extreme can replace an invalidated watch. A gap, reconnection or missing signal cancels an unfilled order. The book has one position and one outstanding decision at most. An existing watch continues while its score remains eligible. It does not open a second position for a stronger print.
3. **Purchase.** Require a later observation with quote and book timestamps strictly after the confirmation. A five-second deadline bounds the pending intent. Time checks include the 50 μs quote rounding margin. The chosen contract is stable across ATM changes. Full all-in size uses independent ₹1,00,000 daily opening cash, whole lots, dated slice limit, modeled fees and up to five visible ask levels. Missing full depth cannot produce a smaller discretionary position. No champion quantity or capital is borrowed.
4. **Exits.** The experiment checks the entire holding against current visible bids. On a funded mark the triggers are a −10% net stop, +20% net target, return of half the positive net peak once the peak has reached +10% of deployed debit, or an opposite signed score with the corresponding tested futures barrier and a futures reversal versus signal. A 1,800-second holding limit and ordinary session flatten also apply. A sale needs subsequent fresh proceeds covering all units. A trigger can still lead to a loss. A missing sale remains pending, and an unfinished close is flagged. Never settle at the trigger price merely because it was observed.
5. **Clock.** The book builds ranks from the opening. It inherits the configured 09:25 start, respects the 14:45 expiry entry end, and cannot create new extremes after 15:00. Risk checks continue after rankings freeze. The experiment uses 15:00 flatten on expiry and 15:40 otherwise. These are settings of this separate experiment. No new time restrictions were imposed on existing books.
6. **Records and failure behavior.** The worker writes a dedicated event record under the observer directory, normally `data/evidence/sr-paper-YYYY-MM-DD.jsonl`, only at state changes. It retains the latest ten closes plus an earlier balance prefix in its bounded account snapshot. The event log is the longer record. It verifies journal revision, dates, fees and balance at startup, restores the later checkpoint when available, cancels unfilled buys on restart and carries unresolved positions or pending sales visibly. Invalid cash or damaged journal disables the experiment. A crash before durable write may lose an event. The dashboard remains separate. A larger-than-allowed optional payload can be omitted. Check the record and UI status before counting any returns.
7. **Research choices, open to criticism.** The 15-second confirmation, five-second wait, half-giveback rule, sign reversal and initial baseline are prospective choices. They were not fitted or shown profitable. The premium breakout may enter late. A morning outlier can set a bar that no later reading clears, leading to little activity. A very thin score can pass a genuine price confirmation. Missing out-of-band depth can leave exits unresolved. Evaluate signals, skips, fills, adverse excursions and foregone winners on future untouched sessions including days with no fills. Do not rank the book directly alongside engine accounts without disclosing the different observation clock.

Five specialist reviews covered the signal hypothesis, actual pricing fields and fees, UI status, worker recovery and adversarial accounting. The final review caught a lost opposite-side watch, a timeout issue, stale recovery risk and incomplete validation after the tenth close. Changes were retested. This was code review and testing, not evidence of five independent profitable strategies.

## 4. The original pair and the 24 actual comparisons

The lead’s final closed paper result was **+₹13,870.18 after charges**. Two winners contributed ₹39,031.17 and the two losses cost ₹25,160.99. Modeled fees of ₹1,157.82 are already deducted. The book went from +₹16,032.28 to −₹9,128.71 before its fourth trade recovered the day.

| Buy → sale IST | Source and option | Paper paid → sold | Best observed print | Peak vs paid | Net ₹ |
|---|---|---:|---:|---:|---:|
| 09:45:32 → 09:54:17 | apex_edge · 25350 PE | 124.45 → 145.40 | 145.80 | +17.16% | +16,032.28 |
| 10:05:26 → 10:09:23 | spot_orb45 · 25300 PE | 137.60 → 123.25 | 139.50 | +1.38% | −11,473.16 |
| 10:14:54 → 10:15:59 | apex_edge · 25300 PE | 113.05 → 98.30 | 110.80 | −1.99% | −13,687.83 |
| 10:19:47 → 11:09:41 | spot_orb45 · 25250 CE | 137.35 → 173.20 | 192.30 | +40.01% | +22,998.89 |

The first losing put briefly had a positive model mark. The second never reached its paid buy in the recorded high. The 10:05 break had about 0.2 points of initial margin. Its paper buy was actually cheaper than the rule. The 10:14 retracement paid ₹2.80 above the rule on 910 units, and spot barely moved favorably. Cheaper execution alone would still have lost. The final call surrendered ₹12,391.16 versus indicative peak net, retaining a substantial profit. The original strategy finished its opportunity set before the afternoon UI watch. An absence of further lead entries is not by itself evidence of a frozen screen.

### Every paired book after charges

T = fully retraced thrust. R = unconfirmed recovery. D = direct trend conflict. See [Doc 210](210_ISOLATED_SHADOW_BOOK_CHANGES_28DEC.md), [Doc 211](211_LIVE_SHADOW_COMPARISON_28DEC.md) and [exact mapping](../research/audits/doc210/rules.py). N/L means closes and losses. V/U means vetoes and unknown decisions. Unknowns and veto counts are not identical to unique refused orders. A copy of the same trade in another book is not independent evidence.

| Book | Rule | Original N/L | Original ₹ | Variant N/L | Variant ₹ | Δ ₹ | V/U |
|---|---|---:|---:|---:|---:|---:|---:|
| `conductor_alt` | T | 4 / 1 | 17,191.11 | 4 / 1 | 17,191.11 | 0.00 | 1 / 1 |
| `conductor_f2` | T | 4 / 1 | 17,191.11 | 4 / 1 | 17,191.11 | 0.00 | 2 / 1 |
| `conductor_f6` | T | 4 / 1 | 17,191.11 | 4 / 1 | 17,191.11 | 0.00 | 2 / 2 |
| `conductor_f8` | T | 4 / 1 | 17,191.11 | 4 / 1 | 17,191.11 | 0.00 | 1 / 1 |
| `conductor_fd` | T | 5 / 1 | 50,621.22 | 4 / 1 | 17,191.11 | -33,430.11 | 2 / 1 |
| `conductor_fo` | R | 2 / 1 | 2,643.06 | 0 / 0 | 0.00 | -2,643.06 | 2 / 0 |
| `conductor_four` | D | 3 / 1 | 1,448.02 | 3 / 1 | 1,448.02 | 0.00 | 0 / 0 |
| `conductor_g3` | T | 3 / 1 | 1,448.02 | 3 / 1 | 1,448.02 | 0.00 | 1 / 1 |
| `conductor_m` | T | 4 / 1 | 17,191.11 | 4 / 1 | 17,191.11 | 0.00 | 1 / 1 |
| `conductor_p4` | T | 4 / 1 | 17,191.11 | 4 / 1 | 17,191.11 | 0.00 | 1 / 1 |
| `conductor_rg` | D | 3 / 1 | 1,448.02 | 3 / 1 | 1,448.02 | 0.00 | 0 / 0 |
| `conductor_rt` | T | 4 / 1 | 17,191.11 | 4 / 1 | 17,191.11 | 0.00 | 1 / 1 |
| `conductor_sl` | D | 4 / 1 | 17,191.11 | 4 / 1 | 17,191.11 | 0.00 | 0 / 0 |
| `conductor_ts` | T | 4 / 1 | 17,191.11 | 4 / 1 | 17,191.11 | 0.00 | 1 / 1 |
| `conductor_wp60` | T | 4 / 1 | 17,191.11 | 4 / 1 | 17,191.11 | 0.00 | 1 / 1 |
| `conductor_xs` | T | 4 / 1 | 17,191.11 | 4 / 1 | 17,191.11 | 0.00 | 1 / 1 |
| `fade60` | R | 1 / 0 | 3,207.52 | 0 / 0 | 0.00 | -3,207.52 | 1 / 0 |
| `n01_absorb` | T | 2 / 2 | -12,720.75 | 2 / 2 | -12,720.75 | 0.00 | 0 / 0 |
| `n01_ctl_flow` | D | 22 / 13 | -18,622.04 | 22 / 13 | -18,622.04 | 0.00 | 0 / 0 |
| `n06_ctl_breadth` | R | 66 / 34 | -56,999.48 | 66 / 34 | -60,018.71 | -3,019.23 | 2 / 5 |
| `p02_clock` | R | 51 / 22 | 123.88 | 42 / 21 | -17,828.64 | -17,952.52 | 18 / 2 |
| `p05_adaptive` | R | 83 / 50 | -61,333.74 | 69 / 40 | -55,951.37 | Excluded | 23 / 2 |
| `spot_dc12_t12_1130` | R | 21 / 11 | 24,833.07 | 21 / 11 | 24,833.07 | 0.00 | 0 / 1 |
| `spot_dc12_t12_first` | T | 38 / 26 | 19,984.74 | 37 / 25 | 24,005.71 | 4,020.97 | 1 / 4 |

**One better, 17 equal, five worse, one excluded.** The raw p05 amounts above are diagnostic only. No improvement claim survives its missing forecasts. The trade journal has 344 original and 316 variant closes. Exact matches use book, source, contract, unrounded buy and sell times, and both rule prices. The attribution below subtracts the original-only result, adds variant-only results, then adds differences on common windows. Differences can reflect later capital, size and execution. They do not establish causality from an entry veto alone.

- **spot_dc12_t12_first** improved by ₹4,020.97 from one absent losing 25,300 call at 15:17:58. The other 37 windows match. This is one avoided loss.
- **conductor_fd** lost ₹33,430.11 relative to its control. The original-only 09:40 25,200 call earned ₹28,997.18. Four common windows together lost another ₹4,432.93 relative to control. Inspect the takeover and resulting lot counts before defending a blanket retracement filter.
- **p02_clock** lost ₹17,952.52 relative to control despite one fewer losing trade. The 17 original-only windows made ₹4,217.69, the eight new ones lost ₹14,574.29, and the 34 common windows gained ₹839.46. The replacement trades are central to this failure.
- **n06_ctl_breadth** had unchanged close and loss counts. Four original-only windows lost ₹9,999.30. Four replacements lost ₹17,621.94. Common windows offset ₹4,603.41. Net difference was −₹3,019.23.
- **conductor_fo and fade60** removed all trades, surrendering ₹2,643.06 and ₹3,207.52. All 17 tied comparisons had matching windows. No added profit has been demonstrated by those filters today.
- **p05_adaptive** lacked the required exit forecast on 94 updates involving a variant-only 25,400 put. The native predictor prioritizes native holdings, pending contracts and its own candidates. Augmenting that sample could affect training. [The worker](../research/audits/doc210/live_session.py) now exposes first/latest times, contract, native state and reason counts, distinguishes stale, wrong-side and absent calibration and keeps the invalid difference withheld. The missing forecast was not recreated. The architectural coverage limitation remains. A separate matched scoring and calibration path would require evidence of parity before its results could be compared.

The above is evidence against applying these filters broadly. No unrestricted champion change was made and no previous replay was rerun.

## 5. What the live screen actually did

The direct watch began after the 11:09:41 sale. The isolated browser recorded **10,283 flat checks**, zero held checks and zero actual sale transitions. Observation started at 12:29:36. The private browser kept selected readings on changes and around 30-second intervals. There were no recorded JavaScript page errors. This is a different population from the number of UI samples. I did not refresh the owner’s tab. Two private reloads during a flat book interrupted coverage around 13:05:27–13:06:53 and 13:37:32–13:38:04.

| Browser observation interval | Stored rows | Labeled live | Stored paused rows | Worst state age among live labels | Score mismatches on live rows |
|---|---:|---:|---:|---:|---:|
| 12:29:36–13:04:55 | 95 | 70 | 24 | 39,914 ms | 0 |
| 13:06:53–13:37:16 | 62 | 58 | 3 | 1,234 ms | 0 |
| 13:38:04–15:46:32 | 262 | 247 | 11 | 2,398 ms | 0 |

Counts of paused **rows** do not measure independent outages. The browser can agree with its own stale source. That is why the timestamp investigation matters. During the later interruption around 14:08, the 14:07:54 state was flagged paused by 14:08:01. A new state was seen at 14:08:19 and a fresh score by 14:08:30 without a page reload. This demonstrates recovery in one private tab. A long visible pause was still possible.

**Root cause and fixes.** The old timing guard could treat over five seconds of queueing as a clock adjustment. [app.js](../apex/static/app.js) now treats local socket delays over 1.5 seconds as late, includes transport age, avoids regressing to older HTTP data and bounds recovery. A one-second watchdog can replace a silent state connection after 4.5 seconds and try a bounded, single-in-flight state read with backoff. The quote path is independent. [gateway.py](../apex/gateway.py) supports timestamped quote envelopes on request with the legacy frame format retained. The new gateway stamp requires a fresh normal app start. The live browser observation did not verify that new server code. A 20 ms sampling path and a browser animation frame cannot show every exchange tick.

[The session observer](../apex/evidence_recorder.py) was also losing dashboard publications. A blocked pipe previously cost the blocked duration plus an extra 200 ms delay before looking for a new state. Start-to-start pacing now credits the time already spent in the poll. There is no catch-up queue, new engine thread or wider watchdog. Slow publication diagnostics label elapsed and CPU time separately. [Worker archive handling](../research/audits/doc210/live_worker.py) now reports refused replacements and recovery, invalidates an HTML report when its JSON write fails and returns an error on an unsuccessful final save. A refused HTML replacement can still leave an older file visible. Verify both archive timestamps and status.

## 6. Coverage and performance evidence

These records measure different boundaries. They should never be combined into a single claim that no ticks were missed.

| Boundary | Observation | Interpretation |
|---|---|---|
| Feed recorder | Final feed line at 15:50:00 reports 4,226,086 lines, zero local drops and zero bad packets. | Twelve outages were reported by the comparison through shutdown. Completeness upstream is unknown. |
| Shadow 24 | Closed at 15:50. Sent, consumed and stepped 231,858 each. No reported ring sequence gaps, torn rows, recorder drops or packet errors. Four long steps. | Equal counts start after the worker is available. They do not prove perfect coverage at startup or between exchange and feed. |
| Comparison handoff | Earlier pre-open maximum 1.5647 ms, then 4.9457 ms. Final frame 205,428 set 30.842 ms, including 28.575 preparation and 2.267 publication with 12.1132 ms left on arrival. 1,234 budget crossings and 46,545 steps already late. | Crossings count steps for which handoff crossed the work budget. Already-late steps cannot be attributed to this handoff. See [Doc 216](216_SHADOW24_PREOPEN_HANDOFF_28DEC.md) for code changed on disk during the live run. |
| Comparison lag | Maximum 2,620.5 ms at the 15:45:57 check. Final comparison reported 181,953.2 ms. | The later maximum includes post-close stalling. Reporting it as intraday lag would be wrong. |
| Engine | 389 complete logged intervals, 09:15:30.243–15:44:30.088. 193,609 cycles, 44,781 above 100 ms, 3,399 above 300 ms and four above 1,000 ms. | Worst cycle 1,068.26 ms at 13:56:38.064, thread CPU 781.25 ms. Books 344.81 ms, pre-books 164.09, one-second work 160.74 and market 108.75. The 255.65 ms p02_clock detail is inside book work. It should not be added twice. |
| Dashboard publication | Worst logged publication in those intervals 238.166 ms at 14:30:41.033. Slow parts occupied 184.232 ms and state construction 29.927 ms. | A different operation from Shadow 24 handoff. |
| Host | The minute containing the worst engine cycle had ~355 MHz median reported clock, 93% busy, queue 32, ~4,584 MB available and AC samples throughout. The worst publication minute showed ~431 MHz and queue 44. | Broad contention and severely reduced effective throughput are consistent with the slow behavior. These counters cannot determine whether thermals, firmware, power policy or another cause limited the CPU. No power protection was overridden. |
| Observer | 11 successful worker starts, 4,250 missing publication numbers and 137 rejected ages, total 4,387 skipped in the final snapshot. Zero recorded restoration, ordering, detail or snapshot failures there. | Of the sequence gaps, 876 crossed logged worker changes and 3,374 occurred within workers. The gateway reported blocked pipe writes. Rejected ages combine late and clock-ahead cases. Latest-state publication gaps are separate from exchange packet loss. |

Today's evidence does **not** establish elimination of latency spikes. The S/R experiment uses the separate observer, its existing latest-state stream, bounded rank lists and event-only journal writes. Its new work can still contribute to machine load. The worker peak diagnostics add work when comparison books hold positions. No concurrent stress, broker session, synthetic throughput extrapolation or historical replay was used to assert a speed improvement.

### Profit that became a loss

A reversal here requires a positive **modeled** net at a reported positive excursion timestamp strictly between the exact purchase and sale, followed by a negative booked or modeled net. Percentage thresholds below are nested gross premium excursions versus the applicable buy. Rule-price highs with no timestamp cannot prove a reversal. The audit does not assume an entire holding could sell at a single last print.

| Population | Closed | Net losses | Positive mark then loss | ≥5% | ≥10% | ≥15% | Missing high | Peak timing unproved |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 171 originals | 1,294 | 662 | 541 | 106 | 5 | 3 | 0 | 2 |
| 24 variants | 316 | 161 | 116 | 30 | 0 | 0 | 26 | 1 |

Native estimates include 216 paper-account closes, 284 matched comparison controls and 794 rule-price closes charged with a fee model. Of the 106 original ≥5% reversals, 40 use paper pricing, 16 use comparison controls and 50 use rule prices. They span 64 books but only 57 distinct exact contract and time windows. The 30 variant cases span 19 books and 16 windows. Variant highs are borrowed only for an identical source, book, contract, exact times and rule prices. Twenty-six changed windows lack that evidence. The two populations overlap and should not be added. An unmatched variant with unknown peak cannot be counted as a successful defense.

- **conductor_pf** bought the 09:45:32 put at ₹124.45 versus ₹120.85 at the rule. The ₹143.90 high at 09:47:56 was +15.63% versus paid. A nominal 3% floor on the rule was just ₹124.4755. The paper sale at about ₹124.4292 on 780 units, plus ₹277.31 charges, produced **−₹293.56**. Trigger, funded break-even and actual exit are different. The lead retained ₹16,032.28 on the same entry.
- **conductor_d1** reached +15.01% after its 09:36:46 purchase and finished −₹2,153.52 under a break-even label. A later 13:31:24 purchase saw +7.78%, then closed −₹11,767.87. A break-even rule cannot guarantee a cash break-even.
- **premium_momentum** bought the 25,350 call at ₹87.45 at 14:54:14, printed ₹97.35 at 14:56:36, then sold at ₹86.35 at 14:59:08. The ₹556.24 loss includes the rule-fee model. A futures trail can miss premium deterioration. These are reasons to measure full-size option proceeds independently.

[NetLedger](../research/audits/doc210/net.py) now records new pre-exit print and whole-quantity bid peaks separately as `observed_peaks` for original and variant controls. It stores the source and observation time and an indicative net, never changes the cash path, rejects pre-entry timestamps, skips blackout evidence and avoids depth work when the best bid cannot improve a known full bid. This will improve the evidence on future days. The 28 December records remain untouched.

## 7. Verification and adversarial review instructions

Use the local working tree, including untracked files. Inspect the source directly. Compare [Doc 210](210_ISOLATED_SHADOW_BOOK_CHANGES_28DEC.md) through this document in chronological order. A static claim, a synthetic unit check, a real ledger observation, live visual verification and profitability evidence are five different claims.

**Checks actually run** included the following. Some suites overlap. Do not add the counts together.

- Windows .venv offline installation check passed. The runtime environment has no pytest. The installed Python 3.13 test runner passed 62 targeted gateway, layout, dashboard, session and UI tests. Separate selections passed 44 commentary cases and 21 observer, scheduling and IPC cases. Isolated comparison tests passed 38 cases covering net, display, archive, forecast coverage and session. The offline check caught the initial mistake of listing the worker-only paper script as a browser dependency. That mistake and a stopped-account zero display were corrected and retested.
- Seventeen Node suites passed, including 15 rank groups, 25 independent quote cases, 68 live-card cases and 12 observer tests. Additional adversarial cases cover CE and PE, original strike retained across ATM changes, a target trigger that ultimately lost, unavailable bids, giveback, time and expiry exits, changed-side watches, cash corruption, a 12-close restart and damaged journal fail-closed behavior.
- An offline Chrome profile rendered the sample LIVE card, expanded explanation, both numbered lists, the new shadow disclosure and the return to a current market following a sale. Widths 360, 390, 600, 820, 821, 860, 999, 1,000, 1,101, 1,220, 1,366, 1,536 and 1,920 pixels passed the checked overflow rules. These are examples. The 28 December subset image is separately marked.

**Reproduction commands** below are offline. The first step scans local project text. Browser layout requires Playwright and a locally installed Chromium-compatible browser, as in the test header. The final command only aggregates the named saved account files and already-computed observations. It reads no raw tapes and invokes no engine.

```powershell
.\.venv\Scripts\python.exe -B run_apex.py check
py -3.13 -B -m pytest -q -p no:cacheprovider tests/test174_prices.py tests/test_page_25dec.py tests/test_ui_layout.py tests/test_live_card_25dec.py tests/test_session_evidence_168.py tests/test_dashboard_contracts_169.py tests/test_mends_28dec.py
.\.venv\Scripts\python.exe -B -m unittest research.audits.doc210.test_net research.audits.doc210.test_display research.audits.doc210.test_archive research.audits.doc210.test_forecast_coverage research.audits.doc210.test_live_session
foreach ($suite in 'sr_prices_222 sr_paper_view_222 sr_adverse_222 sr_history_222 observer187 observer_24dec live_card_25dec live_transport_221 mend_page2_25dec trade_view_25dec doc194_call_order_25dec live_events_219 trade_history219 screen171 dashboard_169 live187_panel panels_25dec'.Split(' ')) {
    node "tests/$suite.cjs"
    if ($LASTEXITCODE) { throw "Failed $suite" }
}
node tests/live_ui219.cjs
.\.venv\Scripts\python.exe -B research/audits/doc220/verify_close.py
```

**Evidence locations.** Native orders are in `data/paper/2026-12-28.json`. Paired ledgers and decisions are in `data/shadow24/2026-12-28/6d8fe70f0c994d7d818148cfc4e441ff/`. Observer details are in `data/evidence/2026-12-28.jsonl`, with the daily snapshot in `current.json` until overwritten. The attachment includes the saved extrema and diagnostics in `summary.json`. Logs include `data/logs/feed.log`, `engine.log`, `gateway.log`, `perf_2026-12-28.jsonl`, `host_perf_2026-12-28.jsonl` and `data/evidence/worker.log`. The local Python verifier is [here](../research/audits/doc220/verify_close.py). It uses a fixed day and slice size for this audit only.

The evidence package separates closed-day comparisons, the peak classification collected at 15:46:03, and the final comparison status at 15:50. Its full-day totals were checked against the closed archives. `all-books.csv` has 195 book rows. `paired-after-fees.csv`, `attribution.csv` and `changed-trades.csv` explain differences. `peak-to-loss.csv`, `at-least-5-percent.csv` and `missing-peaks.csv` preserve the distinctions above. `champion.csv` covers all four trades. `dashboard-observations.csv` contains saved observations, not all 10,283 health checks. The handwritten UI fixture is deliberately separate from `recorded-rank-subset.json`.

### Brief for Claude and Gemini

Audit without edits, replays, live connections or deployment. For each claim give a verdict, exact file and function, evidence, consequence and minimum correction. Focus on these five questions.

1. Check the production launch, worker environment, real hero and anchor payloads and both the primary and backup routes. Find any reason real data could leave the tables or paper book silent while fixtures pass.
2. Recompute signed ranks independently. Test repeated values, sub-cent rounding, early returns, unavailable futures tests, CE/PE orientation, strictly bounded windows, post-15:00 behavior, malformed snapshots and observer resets. Inspect for adverse selection from very low coverage.
3. Challenge whether the confirmation condition pays too much premium. Check distinct receipt times, stale ladder conflicts, transaction charges, slice limits, same-frame attempts, off-band holdings, gaps, warnings and restoring the last checkpoint after a failed rename. Verify that the account cannot send or affect a live order.
4. Reconcile all 24 variants to the original fills. Challenge the price/peak joins, veto attribution, unresolved forecast handling and overlap. Identify missed winners as well as avoided losses. Treat any newly profitable suggestion as an untested hypothesis.
5. Separate browser freshness, observer gaps, host saturation, engine latency, comparison handoff and recorder completeness. Test whether failure to save or reach a browser affects the lead. Do not assume a visible sample or successful startup proves real-market behavior.

**Open live acceptance.** At the next actual start the remaining observations are a genuine buy-to-sale UI transition, simultaneous probability and named stock changes with sufficient evidence, post-sale score recovery, live population of the two ranked lists, first real S/R watch and subsequent bid/ask fills or explicit skip, current 24-book forecast coverage, and host/engine timing under market load. None of these future outcomes is marked complete.
