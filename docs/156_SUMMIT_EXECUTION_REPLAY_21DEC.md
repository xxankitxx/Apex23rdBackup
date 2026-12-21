# 156 | Three changes to Summit on recorded sessions

**21 December 2026.** This is an isolated replay study. [Progress and day-by-day results](../research/audits/doc156/results/PROGRESS.md) update after completed packet checks. [Coverage](../research/audits/doc156/results/coverage.csv) lists the dates. Only the [verification record](../research/audits/doc156/results/verification.json) with `complete=true` confirms that all inventoried recordings finished. Read the sample counts and missing data even then.

The question is whether the changes from [Doc 155](155_LIVE_LOSSES_AND_REPLAY_21DEC.md) improve an all-in Summit account after costs while preserving the runners. No live book, setting, order route or selection has been changed. None of these changes can alter today's live trades.

## What changed

| Account | What it does | What can go wrong |
|---|---|---|
| reference | Runs an independent copy of original Summit. It must reproduce the actual same-pass Summit's source, contract, fill times, prices, quantities, gross results, balance and exit reason. | Any divergence invalidates the comparison. |
| lock | On spot_orb45 only, value the original units at the entry ask or the volume-weighted cost across visible asks. Arm at a full-quantity sale value 18% above that basis and signal at a 10% drop from the best full-quantity bid value. | The reference can arm earlier, gaps may prevent arming, and the later executable sale can be much worse than the trigger. |
| reentry | Reconsider a noise_brk trigger only when Summit rejected it specifically for a cheaper re-entry. Require a fresh noise-band crossing and confirmation on both 15 and 60 seconds. Rerun Summit's remaining checks. | A confirmed breakout can still fail, or occupy the account when a better signal arrives. |
| bounce | Test a conditional early exit for ts_c20_9y Council pullbacks. Keep the original entry. Require short recovery against broad weakness at the trigger and persistent weakness after the fill. | A recovery after our exit can turn an original winner into a realized loss. |
| combined | Apply all three to the same cash balance and one open position. | Individual benefits cannot be added. Re-entry can displace both later trades. |

The three two-rule combinations are included so an interaction can be distinguished from an individual effect. `pressure` and `pressure_bounce` run the existing opposing-pressure logic without changing the source exit plan, with and without the rebound check. The separate Doc 151 comparison continues to measure Exits + Pressure and Advanced Entry. The Doc 156 reference is **original Summit**, even if the application selected a different champion.

### Execution and confirmation

* **Profit lock.** Use a fresh, uncrossed quote. If the best price cannot cover all units, require fresh ordered depth aligned to that price, through at most five levels. Keep the original lock if the entry basis is missing. When an exit estimate is missing, leave the peak unchanged and count the gap. The account checks the source parameters on its own position so the source can close on its original lock without forcing this account out. Keep the source's spot and hard stops, time exits, risk handling and Summit's account-level exit. Record entry cost, quantity, peak, arm, trigger and fill, including residual units through the last level used. Visible depth is an estimate of executable size.
* **Re-entry.** The signal must be issued on that exact step by the original noise-band source. On each horizon require current own bid above the old ask, opposite ask below the old bid on the same strike and expiry, and a directional improvement in the futures midpoint. Require support from two of bank futures, the financial index and the weighted stock basket over the last minute. The basket requires at least 70% paired coverage. Missing history fails the exception. Original pool priority, delta, guards, affordability and remaining Summit rules stay in force. An allowed exception can still fail to fill.
* **Failed rebound.** A 15-second own bid above the previous ask must coincide with a 60-second own ask below the old bid, an opposite bid above the old ask, adverse futures and at least two adverse peers. At **15 and 30 seconds after entry**, the full-size bid must still be below the initial full-size buy and at least two peers must still oppose the trade at each check. A recovered checkpoint or a missing checkpoint beyond one second ends the test. These are two observations, so a recovery between observations can be missed. Doc 155 did not set these times. They were fixed before running the variants. There is no universal timeout or entry veto.
* **New exit signals.** Use the next eligible full-size bid with a post-signal quote and print aged consistently with a one-second minimum delay. Depth used in a sweep must also be newly received. Expire the request after five seconds. A lock can signal again if its condition persists. A missed bounce request is abandoned. Source risk exits and pending exits have priority. No sale is credited at the earlier peak.

The [policy](../research/audits/doc156/policy.py) has no calendar-specific winning examples or future-price inputs. The saved 21 December examples enter the tests only. The first three trades inspired these rules. This date is a development case even when the recording closes.

## Accounting and interpretation

Each account starts each session with ₹100,000, buys the maximum affordable whole number of 65-unit lots under the original engine fill conventions, and carries its own paper balance to the next trade. No sizing fraction, liquidity-based size cut, new time restriction or daily shutdown is applied.

The report reprices the actual sequence of each account's fills with independent balances, reserving charges before deciding the maximum affordable lots. This follows the [prior scorer](../research/audits/doc150/score.py). Paper quantities drive the engine's decisions. Repricing does not feed different fee-adjusted quantities back into those decisions. An unpriceable order invalidates the remaining balance for that scenario. The other scenarios continue.

| Scenario | Interpretation |
|---|---|
| touch | Recorded ask on entry and bid on exit with modeled charges. Assumes fill at top for the entire repriced quantity. |
| depth | Rebuild depth from raw packets independently, verify the time, contract, levels and alignment, then sweep for the full affordable quantity. Omit incomplete account-days from that comparison. |
| stress | Charge an extra 25 basis points against each side of touch, with fees recalculated. |
| fees | Charge fees against the paper engine's fill prices. |

The inherited model charges ₹20 per 3,510-unit slice plus 0.03563% of premium turnover, multiplies those charges by 1.18, and adds 0.003% on purchases or 0.15% on sales. These are modeled amounts. There are no broker contract notes or guarantees of queue position. Compare depth before crediting a gain from a thin bid. Counts labeled touch use the touch results even on sensitivity rows. Daily resets make the sum a sum of daily outcomes, with no overnight compounding.

The report compares identical dates across all ten accounts within each scenario. It includes a second sample restricted to intact recordings. Keep 19 October visible but quarantined due to the previously identified quote defect. The historical archive has seven truncated gzip endings. The overnight/weekend captures on 17, 18 and 20 October have no market packets. The open 21 December recording enters the inventory after close. An incomplete or unpriced date is never a zero-profit day.

### How to judge the results

1. Compare net, losing trades, red days, worst day and the change after removing the single best improvement. Check the standalone changes first and then their combinations. Flag any apparent advantage driven by a single day.
2. Check every matched opening-range trade, especially the five runners, with the original peak and the actual request and sale. Count how many entries lacked a reliable full-size basis. A missing sale estimate is a gap, never assumed profit.
3. Track the original 43 non-movers and 32 runners by exact contract and entry timestamp. A non-mover is a touch loss with less than 3% paper peak. A runner closes at least 20% above entry on original engine prices. Reaching the same trade and still closing it as a runner are different outcomes. Displaced winners belong in the comparison even if another trade replaces them.
4. Compare pressure alone against pressure plus the rebound check. Count actual exceptions and actual exit fills separately from permissions, armed locks, unfilled requests and displaced trades. Compare the archive to the independent same-pass control. Prefer that control for the causal comparison.
5. Treat all results here as historical research. Given the small number of eligible breakouts and repeated use of these recordings, later untouched sessions are needed to assess whether a difference persists.

[All scenarios](../research/audits/doc156/results/summary.csv) · [Daily accounts](../research/audits/doc156/results/daily.csv) · [Trades and quantities](../research/audits/doc156/results/trades.csv) · [Matched and displaced trades](../research/audits/doc156/results/pairs.csv) · [Rule decisions](../research/audits/doc156/results/events.csv) · [Recording checks](../research/audits/doc156/results/runs.csv)

## What has actually been verified

The [control test](../research/audits/doc156/control156.py) streamed the earlier Summit account from all 42 archived engine outputs. The [audit](../research/audits/doc156/control_check.json) matched 2,078 numeric fields. The original 41 scored sessions had 237 trades, 85 touch losses, 28 green and 13 red days, ₹1,713,839.34 modeled touch net, 43 non-movers, 32 runners and 33 opening-range trades including five runners. This is the **old control only**. It establishes no improvement.

The [isolated tests](../research/audits/doc156/check156.py) exercise the frozen configuration and all account types, partial and stale liquidity, the veto exception and a second refusal, delayed execution, recovery, missed observations, and the original hard and spot stops. The stored 09:58 put satisfies the numeric confirmation checks and the 09:59 call has the trigger pattern. Neither result proves the eventual fill or the full day's profit.

**Launch record, 21 December.** The older four-account worker finished 18 December at 14:45 IST. It processed 251,108 steps and 4,059,504 packets. All five Summit trades matched the historical control, two winners and three losers for −₹22,275.80 at touch or −₹22,308.29 with checked depth. This pass began before the three new rules were installed, so 18 December remains in the new queue. At 14:47 IST the serial launcher acquired the lock after the packet audit and started the ten-account experiment on 3 November. At launch there were 42 historical recordings with packets. See the progress report for subsequently completed comparisons.

The additional arithmetic check uses decimal prices and quantities, verifies the cost of the next larger whole lot, and reconstructs net cash and charges in each priced scenario. In the isolated group test the lock accounts closed while the original source and the control remained open. The example tested independence only and contributes no performance data.

## Operation

The [worker](../research/audits/doc156/worker156.py) calls the immutable Doc 151 worker with the same seeds and 100 ms replay step. Additional accounts consume the same recorded inputs after Summit has stepped. They remain outside the engine's book registry, crowd, controller and live application. The [launcher](../research/audits/doc156/bridge156.py) uses the existing single-driver lock. A date completed before these observers were added receives its own separate pass. One engine handles the whole chronological session for every account on that date. The new accounts have a separate [source manifest](../data/replay/batch/doc156/study.json).

### After-close acceleration

The previous [42-date batch](../data/replay/batch/doc150/events.txt) ran from 04:20:58 IST on 20 December to 02:07:36 on 21 December, roughly 21 hours 47 minutes for engine work. It used six concurrent workers for 21.52 hours. Their combined engine runtime was about 130 hours. This is a historical throughput benchmark. The new experiment adds ten private accounts, different background load and a weekday pause. The 114-hour estimate extrapolated the first serial session. Only measured elapsed time on the new queue can establish its speed.

The [after-close scheduler](../research/audits/doc151/afterclose.py) starts after 16:00 IST once the original driver hands over the lock and the recording is finalized. It permits up to six independent dates on this machine, spaced at least 30 seconds apart. It keeps the original executable, input hashes, dated seeds, 100 ms step, quote order, all-in sizing and fee calculations. Each date has a private directory and port. One writer performs both independent packet checks and interim publication while other dates run. The new schedule changes no policy and drops no replay steps.

Workers and the driver run at Idle priority. The first date waits above 82% host CPU and additional starts wait above 70%. The driver checks both the latest reading and a recent average. Before admitting another date it requires at least 3,600 MiB free and reserves 3,072 MiB after allowing up to 800 MiB per child. It checks roughly every four seconds. Above 800 MiB for one worker it stops that replay and flags an error. Below 2,304 MiB free it sheds a replay worker and allows one retry from the original seed after recovery. These are sampled safeguards. The launcher owns only its own replay processes.

On weekdays the after-close driver starts no new dates from 04:00 to 16:00 IST. If a replay is still processing at 08:00, it is stopped and requeued for a fresh pass. Incomplete attempts are excluded. The 21 December single-worker historical head start was already running before this change. See `data/replay/batch/doc151/afterclose_health.json` after the handoff for the current worker list, dates pending, CPU and available memory.

The [scheduler dry run](../research/audits/doc151/test_afterclose.py) passed five tests on 21 December. The simulated workers reached six concurrent dates. The real seed builder matched all 42 archived seed sets, used the 18 December profile for 21 December and assigned 43 distinct directories and ports. The tests also covered writer serialization, pauses, errors, memory pressure, time guards and retries. Both frozen source manifests passed verification. No market simulations were included in this timing test. Measure actual throughput using the first and last start and finish times in the event log, with weekday pauses reported separately.

[Driver events](../data/replay/batch/doc151/events.txt) · [Pre-close worker memory](../data/replay/batch/doc151/history_health.json) · [Post-close instructions](../research/audits/doc151/README.md)

The two checks are reproducible with `py -3.13 -B research/audits/doc156/check156.py` and `py -3.13 -B research/audits/doc156/control156.py`. The existing `research/audits/doc151/run.py --go` handles the combined queue after close, under the lock. The [report generator](../research/audits/doc156/results156.py) rebuilds the comparison from verified completed sessions. Its `--final` option requires the complete date set including 21 December.
