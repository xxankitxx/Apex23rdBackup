# 218 · LIVE dashboard issue register

**28 December 2026 · ApexOptions · IST**  
This is the running checklist of the owner's UI requests through the report that live-trade probability had disappeared. Keep it with [Doc 217, the intraday review](217_LIVE_BOOKS_AND_DASHBOARD_28DEC.md). Preserve the useful parts of the existing dashboard when correcting an item. The identifiers below are for tracking issues, not trading rules.

**Open** means a reported issue remains unresolved. **Code updated** means a change exists on disk and passed the checks described in Doc 217. It still needs verification in the actual browser with live data. **Verify** means a standing requirement needs evidence in the current build. It does not imply the feature is absent.

## First priority · Missing live-trade probability

**UI-01 · Code updated · live position still to verify.** The owner can no longer see the probability while holding an option. Give this a permanent place on the main LIVE card. Display the outcome being estimated, which contract and source book it applies to, the basis, observation time, sample size and uncertainty where available. Keep this separate from the signed market score, the entry grade and the chance of reaching a premium target. Preserve the detailed probability view as well.

### What the source confirms

- [Engine publication](../apex/engine_main.py#L4059) attempts to supply `pos.win_chance`. The selected model depends on the live configuration. A missing field, an explicit unavailability reason and a valid numeric reading are three different states.
- Before Doc 219 the main card did not receive the held probability. The [trade view](../apex/static/app.js) now forwards the estimate and its basis, and [the card](../apex/static/live-card.js) distinguishes a book reference, an eligible held estimate and an unavailable reading.
- [The older probability display](../apex/static/app.js#L1213) is still built inside [the position band in “About this trade”](../apex/static/index.html#L90). That section is collapsed by default. Opening it can reveal the detailed reading or the reason it is unavailable. This is not an adequate first-screen presentation.
- [The pair estimator](../apex/engine/summit_odds.py#L62) uses a historical book reference in the first 60 seconds. Its held estimate has a 1,800-second upper limit. The pair also requires at least 25 matched trades across 15 days for a held count. A feed pause, invalid or stale bid, insufficient observations and missing history can suppress the estimate. The exact state of the owner's screen when the issue occurred was not captured.
- Today's 25,250 CE opened at 10:19:47 and closed at 11:09:41. It crossed the 30-minute boundary around 10:49:47. Under that model the final roughly 20 minutes were outside its validated duration. This could explain a missing number late in the trade. It cannot explain the missing first-screen readout throughout a position.

### Acceptance checks for UI-01

| Situation | Required visible behavior |
|---|---|
| Entry to just before 60 seconds | Label the available reference as the book's historical record. Show the count and period. |
| At 60 seconds through 30 minutes | For an eligible holding, show the current comparable-trade result and its denominator, range, source and age. If a quote is only top of book, say so. |
| Beyond 30 minutes | Keep the panel visible. Explain that the held estimate ends at 30 minutes and show elapsed holding time. Any retained earlier number must be dated and clearly historical. Never extrapolate silently. |
| Missing sample, disconnected feed or crossed quote | Show the specific reason. Do not substitute zero, a live-looking cached figure, a target probability or the market score. |
| Exit, reload, same-contract re-entry or a new source book | Match the exact purchase. Remove its live estimate on exit. A previous purchase's estimate must never carry over. |
| Entry and target forecasts | Clearly distinguish ending in profit from touching +10%, +20% or +30%, reaching a target before a stop, and hitting either within a stated horizon. Show what a runner designation means and how often comparable calls succeeded. |

## Other first-screen issues reported on 28 December

| ID | Status | Owner's requirement and acceptance check |
|---|---|---|
| UI-02 | Code updated | **Frozen scores immediately after a sale.** Return the main card, score tiles and commentary to the current candidate without waiting for another trade. Keep the sale receipt separately. Retest the sale notice, reload, quiet periods and the next entry. A genuinely stale feed must remain visibly stale. |
| UI-03 | Code updated | **Missing contract high and low.** While holding, show the option's observed premium high and low since this purchase, alongside paid and current price. Keep brief valid prints between repaints. Reset on re-entry, even at the same strike. Distinguish observed prices from executable fills and from the contract's full-day range. |
| UI-04 | Code updated | **Top prices missing or hard to find.** Show Nifty spot, futures last trade, ATM strike, expiry and both CE and PE premiums at the top. Check rollover, missing quotes, reconnects and a narrow screen. Never carry the former strike's premium into the new one. |
| UI-05 | Code updated | **S/R daily records hidden.** Keep both signed score extremes visible outside collapsed panels, each with its own timestamp, Nifty spot and futures last trade. Only count readings strictly after 09:15 and before 15:00 IST. Keep the first occurrence of a tie, retain records after 15:00 and reset on the next trading day. Missing prices remain unavailable. |
| UI-06 | Code updated, commentary still to verify | **Profit protection can look armed too early.** Show the exact activation price and confirmed lock or floor state near the held price. A rounded percentage cannot establish activation. The 25,250 CE reached ₹161.10 before its lock armed. That was 17.89% above ₹136.65, short of ₹161.247. The later exit log confirms actual arming at 10:43:37 and a later high of ₹192.30. Keep early and final highs distinct. |

**S/R evidence for verification.** In the saved observation checked for Doc 217, the high was **+56.41 at 09:15:32.653**, spot 25,261.05 and futures 25,322.00. The low was **−36.91 at 09:18:32.197**, spot 25,216.20 and futures 25,279.40. These are intraday examples. The ledger can move until the cutoff.

## Standing dashboard requirements from earlier requests

| ID | Area | What must remain visible and intelligible |
|---|---|---|
| UI-07 | Panel stability | Panels must not flash, vanish, remain unexplained grey boxes or jump around as a trade starts or ends. Keep a stable place for waiting, stale, disconnected and unavailable states, with a reason and last valid timestamp. |
| UI-08 | LIVE and SIDE WATCH · AVWAP | Cover Nifty futures and eight option contracts, ATM, two ITMs and one OTM on each side. Show relevant swing-high, swing-low and 09:15 anchors for today and the prior two sessions. Highlight the nearest meaningful levels, conflicts and pending confirmations without counting the same evidence twice. Preserve the full opposing 15-minute candle requirement, the 5-minute bounce and 1-minute supporting context. |
| UI-09 | Weighted breadth | Show all 50 Nifty constituents, actual coverage, weight-adjusted support, opposition and neutral or missing contributions. Identify the most influential names and sister-index conflicts without flooding the LIVE card. |
| UI-10 | Bids and asks | Surface meaningful changes in order size, count, executions, withdrawals and absorption. Distinguish displayed orders from confirmed trades and avoid claims about the number or identity of individual participants. |
| UI-11 | OI and trapped writers | Show multi-strike call and put OI changes, which side appears pressured, freshness and counterevidence. Explain uncertainty about covering, new positioning and participant identity. |
| UI-12 | Dynamic support and resistance | Show the current signed score, important levels, distance, strengthening or weakening, evidence for a hold or break and how that supports or opposes the held option. Make the calculation and its drivers inspectable. Preserve the daily records in UI-05. |
| UI-13 | Seller positioning | Explain which seller strategies fit the observations, what would indicate stress or an unwind, and which side that supports for an option buyer. Label inferred positioning and conflicting evidence. |
| UI-14 | Six scores and consolidated reading | The six individual readings and combined assessment must be identifiable even with the newer nine-tile layout. Show support, opposition, missing inputs, freshness and why the aggregate changed. Explain overlaps and contradictory signals. Keep entry evidence separate from current evidence and the final outcome. |
| UI-15 | Conductor peers | Identify the book responsible for the trade. Name the other members of the same active conductor that are for, against or neutral. Distinguish no signal, stale data and unavailable evidence. Keep separate comparisons with unrelated shadow books. |
| UI-16 | Forecast and commentary | Use a detailed, plain-language paragraph explaining the scenario, what the system would do now, why, what it is waiting for, what invalidates the case and why an entry could run or stall. Explain take, wait, hold and exit behavior. Preserve the owner's TAKE and HOLD wording. |
| UI-17 | Trade review | Explain whether the decision was supported at entry independently of winning or losing. Show fill versus rule price, time held, best and worst movement, giveback, exit reason and estimated charges. Expose weak entries, late fills, non-movers, missed opportunities and excessive holds. |
| UI-18 | Accounting and comparisons | Preserve “BOOKED TODAY”, “Buys from 09:25” and plain peer labels. Distinguish booked P&L, open P&L and total capital. Compare the champion, Summit, Exits + Pressure, Advanced Entry and original versus improved books where enabled. Label estimates, differing coverage and unresolved positions. Do not sum overlapping books. |
| UI-19 | Layout and navigation | Preserve the earlier useful layout and visual emphasis. Keep top jump buttons to the relevant panels. Opening a destination must reveal it below the sticky header. Test laptop widths, smaller screens and changing values without clipping or disruptive scrolling. |
| UI-20 | Speed and truthfulness | Use existing live inputs. Verify that score updates, prices, commentary and trade state advance together. Distinguish browser lag from an engine delay, stale exchange data or missing model coverage. Do not add feed subscriptions, trading decisions or blocking calculations for the UI. |
| UI-21 | Codex activity panel | Separate from the trading dashboard, keep the requested right-hand summary for active jobs and agents, with progress, elapsed time and measurable memory. During this session retain the health and all-book monitoring rows through the requested close. |

## Screenshot follow-up · 28 December

| ID | Status | Issue and acceptance check |
|---|---|---|
| UI-22 | Code updated | Show the signed score high and low and the two IST times from this purchase. Keep them separate from the premium and daily S/R records. After a sale they belong to the last receipt and the trade's Details. Verify the actual tab retained history. |
| UI-23 | Code updated | Each of the nine readings should explain the points. A dash, a genuine zero, an excluded older value and a small input rounded to zero must be distinguishable. Select or keyboard-open a tile for its basis. |
| UI-24 | Code updated | Show the name and direction of a material stock move while holding. Identify a reversal only from continuous matching evidence within this purchase. Check a fresh event, expiry and reconnect. |
| UI-25 | Code updated | Today's paper trades should show each fill, times to seconds, duration, lots, quantity, expiry, premium path, fees, net return and exit reason. Check Details for trigger timing, fill quality, score observations and entry estimates. Saved lows and high timestamps from the engine need the next normal launch. |

## Second design pass · 28 December

The owner asked to see three things together within the first few seconds of looking at a position. These changes are integrated on disk. They have passed isolated checks. A buy and exit in the owner's live tab after reload remain to be observed.

| ID | What appears first | How to interpret it |
|---|---|---|
| UI-26 | **What changed** | The largest contribution moving with the score over the past minute, or a material stock turn. Only compare the same purchase with the same counted inputs. Suppress the minute comparison after a data gap or a change of readings. The stock list gives up to two names on each side, within the original stock score. Borrowed startup data is limited to the top 12. |
| UI-27 | **If sold · after fees** | A paper estimate for the entire holding needs matching depth no more than three seconds old, a current trade price and the same purchase. A short book reports how many units the bids cover. Peak and giveback use last-price P&L before the exit fee. The stop amount assumes a fill at that level. A Nifty stop does not imply an executable premium. |
| UI-28 | **Strongest score drivers** and **Explain all 9** | One leading positive and negative contribution, with all current explanations available together or by tile. Signed points, the observed historical win rate and the +20% before stop scenario have separate meanings. The blue marker is the displayed win rate. Its band uses only reported interval endpoints. |
| UI-29 | **Book & outcome** | A row can distinguish an adverse move, fees turning a gain into a loss, or the difference from rule prices. A summary of gains, losses and fees is available only for a complete reconciled day. |

At 12:08:29 IST the account was flat. I checked the four actual paper trades and saved premium ranges. The complete account totals matched again at 12:12:13. Gains after costs were ₹39,031.17, losses were ₹25,160.99 and net was ₹13,870.18. The ₹1,157.82 fees are already deducted. Each of the four trades relied on at least one best-price estimate. The 10:14:54 put's highest sampled premium was ₹2.25 below the paper buy.

The 65 card cases include changed coverage with the same number of answers, short bids, stale depth, two-sided stock coverage, fresh turns, re-entry and returning to the current market after a sale. The 11 Node suites passed. I inspected the actual browser layout in isolation, corrected overlap at the narrower widths and checked 390, 860, 1,101, 1,366 and 1,920 pixels. The held and after-sale illustrations use sample inputs. Actual closed trades and the saved observer records are separate. No replay, trading rule change or restart was performed in this pass.

## Live checks and afternoon requests · 28 December

The earlier UI-01 through UI-29 requirements remain in force. Keep the header quotes, live trade, peer books, score explanations and today's ledger visible in their existing workflow.

| ID | Request or finding | Evidence required |
|---|---|---|
| UI-30 | Watch the next actual champion paper entry through sale. | Compare the price and range, score, probability source and freshness, and named stock alerts with the rendered card. Verify the return to a moving market score and a separate receipt after sale. Record gaps and any unobserved reversal separately. |
| UI-31 | Monitor all original and improved books for profitable marks that become losses. | Match entries, peaks and exits to the same position. Separate rule prices, modeled costs, account fills and absent peaks. Distinguish overlapping windows and ineligible comparisons. |
| UI-32 | Fix stale and misleading displays found during the watch. | Dated, excluded tiles should lose their active arrows. Paused scores should be labeled as previous. A floor is a trigger and cannot promise a profit. Reject queued state even after a long delay and recover a silent state connection without reloading the page. |
| UI-33 | Keep the last five support and resistance readings. | Each observation needs its own time in IST, the levels and their scores where published, the signed overall score, Nifty spot and Nifty futures from the same observation. Preserve missing data honestly. Avoid duplicate records on repeated paints or reconnects. |
| UI-34 | Move the full Support & Resistance panel higher, below the first trade view. | Keep a compact, updating S/R score near the top regardless of whether a trade is open. Do not replace the first-screen prices or put the entire panel in the header. Keep the daily high and low scores and their own times, spot and futures in the existing 09:15–15:00 IST window. |
| UI-35 | Review the S/R history and possible future shadow-book uses with multiple agents after market hours. | Verify data integrity, layout at different widths and work per update. UI-37 subsequently adds the separate paper experiment. No promotion or replay. |
| UI-36 | Final clarification superseding the chronological reading in UI-33. Keep the five most positive and the five most negative Nifty S/R scores. | Rank distinct scores independently, keep first occurrence and prices, ignore zero, and freeze the ranked tables at 15:00. The header stays dynamic. |
| UI-37 | Build an independent shadow book around those extremes and ask five agents to examine it. | Track arming, confirmation, later quotes, all-in purchase, open risk, actual paper sale, costs and incomplete execution. Keep it isolated from the existing lead and 24 comparisons. |

## Verification record

[Doc 220](220_LIVE_WATCH_AND_SR_28DEC.md) records the final interpretation, implementation, tests, closed books, measured interruptions and unverified live behavior. The two ranked tables supersede the initial design that displayed the last five changes. Neither the new paper book nor a real buy-to-sale transition has been validated in a new live session.

Keep issues open until the evidence supports closing them. For each issue record the build, IST time, trade identity where applicable, data source, rendered result and outstanding limitation. Check a flat market, pending entry, held position, a real exit, re-entry, data interruption, recovery, reload and session rollover. A synthetic example alone does not establish live behavior.

Doc 217 recorded the initial checks. [Doc 219](219_LIVE_CARD_AND_PAPER_LEDGER_28DEC.md) records the three-agent follow-up, the browser checks and the real four-trade snapshot. A position was not open at the snapshot. The running account, its open tab and the next real buy-to-sale transition remain separate from these isolated checks.
