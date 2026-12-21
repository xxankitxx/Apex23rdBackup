# 165 · What the two audits established and what changed

**22 December 2026 · Working tree only · Paper trading · No historical replay or deployment**

## What happened to the account

On 21 December the lead, original Summit, Advanced Entry and Exits + Pressure bought and sold the same three contracts at the same times, prices and quantities. Each lost **₹14,446.25 gross**. The separate estimate using visible depth and modelled costs lost **₹14,269.97**. Neither amount is a broker statement. The second estimate changes the fill basis as well as deducting costs, so it can be less negative than the first.

| Entry IST | Source | Paper units | Units displayed at exit bid | Paper gross |
|---|---|---:|---:|---:|
| 09:59:36 | Leader | 1,040 | 910 | −₹16,536.00 |
| 10:09:48 | Opening range | 715 | 585 | −₹9,366.50 |
| 09:21:00 | Breakout | 975 | 390 | +₹11,456.25 |

The two losses exceeded the first gain. The third position's recorded peak premium diverged between the lead and the other three accounts, ₹145.30 versus ₹123.40. The sale was identical. This establishes inconsistent state. It does **not** establish that the display caused the loss. The opposing signal book was occupied from 10:12:41 until 10:42:41. It could not emit a second turn before the 10:31:46 exit. Whether an independent detector would have found a valid exit is unknown.

The saved lead journal contains seven trigger readings. Four were blocked upstream. Of the three eligible ones, two were kept and one lacked sufficient history. None was vetoed. The last recorded proposal was at 11:11:39. No later proposal appears in that journal. The journal cannot explain every decision inside each source book. It would be wrong to blame the afternoon silence on the new veto.

## Corrections to the earlier performance claims

* The Doc 150 comparison covers 41 scored days. The reported ₹37,348.52 quote-based advantage for Plan + Pressure came from four better days, two worse and 35 ties. Removing the two largest gains leaves **₹309.22**. A two-sided sign test on six changed days gives 0.6875. The records do not establish a durable gain.
* In the 237 control trades, **147 entry prints and 133 exit prints** fell outside the same snapshot's quoted spread. That can happen when an earlier trade and a later quote are compared. A last trade is insufficient evidence that the full order was available. The full-size top-bid assumption on the late-take exits exceeded the saved bid ladder by ₹1,186.25 before fees.
* For the original quantities the revised slice schedule adds ₹1,604.80 on 27 trades. For the saved quote-based quantities it adds **₹1,557.60 on 26 trades**. Each extra slice costs an assumed ₹20 plus ₹3.60 GST per leg. These are fixed-quantity differences. Neither calculation resizes subsequent trades. Old reports and their frozen pricing scripts retain their original assumptions. Do not reuse those totals as current estimates.
* The change in the adaptive voter appears on **23 of 42** comparisons. Only 3 November changed the control trades. Only that day has an independent standalone match in the archived comparison file. The 28-day common-depth selection excludes 6 of 8 sessions with same-day expiry trades. It also excludes 3 December, the only day Plan underperformed Summit. Clock missed five profitable entries. On 2 and 11 November the variance was missing while gamma and theta were present. Those two were data-availability failures.
* The scores were developed after the 21 December close. No live outcome validation follows from their synthetic tests. The studied 43 non-movers and 32 runners have **not** been re-evaluated under these corrections. There is no basis to claim losses avoided or a higher win rate.

## Critical findings

| ID | Decision and implementation |
|---|---|
| C-01 | Confirmed. `summit_policy.ManagedSummit._own_exit` now waits for both the fresh quote and aligned depth at least one second after the signal. It retries within the original five seconds and uses the full bid sweep. Malformed, inverted, duplicate, fractional and insufficient levels cannot fill the order. No new discretionary slippage threshold was added. |
| C-02 | Confirmed. `Market.push` retains raw last trades and prior raw trades for `Flow.update`. The futures price series keeps its existing midpoint convention. A retreating ask can no longer turn an unchanged trade print into a sell merely by moving the midpoint. The sign remains an inference from sampled volume. |
| C-03 | Confirmed confound. The UI now describes wing IV change. It subtracts the prior local quadratic smile's translation with the futures midpoint before comparing the two wings. Rising and falling IV count. A missing usable reference or a shift beyond one strike withholds the affected evidence. The two translated quadratic examples now give zero. This approximation need not remove every real smile change. |
| C-04 | Confirmed false positives. A queue difference needs traded-volume growth for directional credit. The common same-direction component of matched calls and puts is removed. A constant imbalance can still score zero because this factor measures change. The UI discloses this. These data cannot identify spoofing, a particular executed order, distinct traders or forced covering. |

**Arithmetic correction.** The example with 390 at ₹159.30, 100 at ₹159.25 and 95 at ₹100 yields ₹87,552.00 versus ₹93,190.50 at the top bid. The difference is **₹5,638.50**, not ₹5,641.50. The design criticism stands.

| Saved Pressure exit | Depth time after signal | Gross difference at that snapshot |
|---|---:|---:|
| 30 Oct | 0.485 s | ₹9.75 |
| 13 Nov | 1.239 s | ₹16.25 |
| 23 Nov | 0.454 s | ₹0.00 |

The ₹26 total is a price comparison only. The corrected code would wait on the first and third snapshots. The eventual exit and later balances cannot be reconstructed from those snapshots alone.

## High findings and remaining limits

| ID | Result |
|---|---|
| H-01 | Confirmed against [NSE/FAOP/76693](https://archives.nseindia.com/content/circulars/FAOP76693.pdf), [NSE/FAOP/77189](https://archives.nseindia.com/content/circulars/FAOP77189.pdf) and the [NSE freeze file](https://archives.nseindia.com/content/fo/qtyfreeze.csv). From 5 October through 1 November the limit was 3,510. From 2 November the exchange limit of 1,800 permits 27 whole lots of 65, or 1,755 units. Paper slice counts and current entry fees use the dated schedule. |
| H-02 | Confirmed clock mismatch. The entry model now converts the session-normalized theta to calendar minutes and matches decay to the 15 and 60 second tests. Other strategies retain their session convention. The move solver caps delta at one. The all-in feasibility estimate reserves buy fees and uses swept prices. The actual book continues all-in. Recovery frequency remains a scenario statistic. See below. |
| H-03 | Confirmed single-position design. The LIVE status now identifies an occupied Pressure source. Changing the 1,800-second holding rule or introducing concurrent signals would change the strategy. Neither was done. |
| H-04 | The replacement is real and deliberate. [Book guide, line 879](30_BOOK_GUIDE.md) and the premium-bracket configuration both specify premium-only exits. Combining the stops would create a different strategy. The dashboard now hides the inactive spot stop and identifies the premium bracket. |
| H-05 | Confirmed account-wide re-entry comparison. At 11:01:59 the ₹95.05 prospective purchase was below both ₹110.30 and the earlier Breakout sale at ₹113.95. Scoping to Breakout alone would still refuse this example. The rule is unchanged. |
| H-06 | Confirmed. Publication now uses a detached position, preserves engine peaks and labels stale marks. Source-following accounts copy the source's best premium and peak time. A synthetic integration assertion checks that publishing leaves the account unchanged. |
| H-07 | Fixed the receipt-time OI centre and recovery after regressing timestamps. A new spot without a new poll cannot reweight the same chain. Calls and puts remain separate broker requests. Receipt time cannot establish exchange simultaneity. |
| H-08 | A skipped second or missing contract used to erase completed bars. Retain valid earlier bars by instrument, exclude interrupted minutes from pivot confirmation, and restart timing windows. Never synthesize the missing wick. An expiry change, token change or cumulative-volume reset still invalidates continuity. |
| H-09 | Five-session anchors now exclude a different monthly future. The separate dashboard already guarded the roll. Expanded the capacity for completed bars to 15:45. [NSE's contract listing](https://www.nseindia.in/market-data/equity-derivatives-watch?name=NIFTY) shows 25 January 2027 expiry. The Jan 26 closure is included. **The rest of 2027 is unverified.** |
| H-10 | Removed the fourfold hidden-tab delay for the breadth report. Kept the freshness checks. Browser suspension can still interrupt the feed. A fixed 41-point loss on every switch was not established. |
| H-11 | Removed guaranteed-protection language and instructions to sell from both holding-status implementations. A gross trigger may still produce a net loss. |
| H-12 | The engine publishes the actual policy and feature set. The dashboard derives the label and scopes its journal to the account, policy, features, date and mode. Adjustments are excluded consistently. Old tab records cannot be relabelled as current. |
| H-13 | Same-day warm state includes the entry history, peers, chain snapshots, notes and pending reviews. The pending owner carries the original trigger decision between checkpoints. Registry changes invalidate peer rows. The additional frame serialization and file write run off the engine thread. A restart can still lose the time since the last completed checkpoint. Missing seconds stay missing. |
| H-14 | Persistently torn rows are unavailable for that snapshot. A missing cumulative volume cannot become a one-step burst on recovery. Routine book commits now flush and fsync on the saver thread. This cannot protect an uncommitted queued save. No live dual-socket or zero-latency guarantee was tested. |
| H-15 | Replaced the 100-update sum with an elapsed ten-second window. No blanket changes to the weather caches. A cache performance suspicion alone does not establish a trading defect. |
| H-16 | The 60-second method change is real. On the three sources at zero gain it lowered estimates by 11.27, 11.68 and 12.19 percentage points. The dashboard identifies the replay base rate and bid model separately and removes the misleading change-from-entry comparison. No new model was fitted. |
| H-17 | The control contamination and selection limitations are quantified above. The adaptive feed now checks that the parallel reference conductor actually initialized. |
| H-18 | Partial. Late-take and depth-equipped takeover paths use a complete sweep. Emergency flattening remains available without depth. All four paper ledgers now report a separate fixed-quantity depth result after estimated charges, or missing coverage. Gross account capital, ordinary next-print fills and stop conventions remain. These estimates cannot be presented as actual broker fills or a compounded net ledger. |

## Entry and probability interpretation

With cost c and a symmetric premium barrier of distance a, a continuous driftless process starting at −c has infinite-horizon probability (a−c)/a of touching zero before −a, assuming 0 < c < a. It has probability (a−c)/(2a) of reaching +a first. Finite three-minute paths observed every 15 seconds with IV changes are different. A recovery count above one half need not indicate a good trade. Changing the existing veto cutoff on this argument alone would be an untested strategy change. The trigger log now records whether the runner safeguard actually overrode a would-be refusal.

| Same paired history, lower Brier is better | Held model | Previous |
|---|---:|---:|
| Equal weight for each of 158 trades | 0.14260 | 0.14492 |
| Equal weight for each of 3,520 observations | 0.15131 | 0.14624 |
| 157 observations at 60 seconds | 0.22283 | 0.21034 |
| Ten-bin calibration error at 60 seconds | 0.02050 | 0.00919 |

The 2.23 ratio applies to the ten-bin calibration term. With five bins it is about 1.54. A separate 20,000-draw bootstrap over 32 paired days, seed 165, gave a 95% interval of roughly −0.01651 to +0.01063 for the equal-trade Brier difference. The sign is uncertain. The archive was built under earlier costs and policy. The display remains experimental.

## Verification and boundaries

The fourteen questions in Gemini's section 25 correspond in sequence to H-01, H-02, H-02, C-01, H-17, Clock, H-03, H-04, H-16, C-03/H-07, H-10, H-11, H-13 and H-06. The earlier user instruction “Whatever improvements you made, make that live” was given in the paper-account discussion. The user subsequently authorized limited replays while the four systems were running, then withdrew permission for further runs. This pass ran none. No action was taken on either Doc 151 worker. Its existing monitor periodically writes a health record even with the pause marker present. That record alone does not prove replay progress.

Additional corrections include paise-safe whole-lot arithmetic, rounding cash only after multiplying by quantity, rejecting known older trade timestamps on next-print fills, safer score thresholds, independent mark times, new-catalogue date validation, escaped UI text, and invalid launch-mode validation. There is no automatic switch to a different lead if the requested managed account fails to initialize. That would change routing. A startup failure remains a blocker.

* [Read-only saved-record check](../research/audits/doc165/check_saved.py) runs with `py -3.13 -B research/audits/doc165/check_saved.py`. It reads existing CSVs and saved fill photographs. It never opens a tick tape or starts a strategy.
* [Focused regressions](../tests/test_review_165.py) and the affected suites passed 228 Python tests. One earlier teardown flagged the independently updated Doc 151 health file. The clean rerun kept the same data-tree guard. The tests use constructed quotes and isolated paper accounts.
* Seven [dashboard test scripts](../research/design157/) passed, including 10,000 score invariants. [Intercepted Chrome](../research/design157/live_ui.cjs) passed at 17 widths from 320 to 1,920 pixels with synthetic inputs. It exercised stale marks, account coverage, frozen reviews, menus and restoration. There was no earlier-build screenshot baseline in this run. These checks do not measure a live market session.
* Existing documentation and results remain historical records. This correction supersedes their claims about pricing, evidence quality and current implementation. The changes can affect future signals, fill eligibility and paper P&L. No deployment, strategy retuning, change of lead, change of allocation, new time restriction or retrospective profitability claim is included.
