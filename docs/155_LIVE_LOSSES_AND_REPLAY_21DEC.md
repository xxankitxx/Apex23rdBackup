# 155 | Why all four accounts took the same two losses

**21 December 2026, intraday paper review.** The trade cutoff is 10:31:46 IST, immediately after the third exit. The 41-day archive below is a separate earlier experiment. The new four-policy replay is still running. No trading rule, position size, account selection, order route or running application was changed.

## Finding

The combined policy did nothing different on these three fills. The new entry check could decline an already eligible signal. It had no way to rescue an earlier signal rejected by Summit. The new exit plan applied only to selected pullback trades. All three positions used the original owner's exits. Pressure had no qualifying exit on any of them.

At 09:58:59 a below-last-sale restriction blocked a put that had current support. At 09:59:35 a short bounce protected an opposing call despite broad one-minute weakness. At 10:09:48 the put was finally bought at a higher premium and went from a substantial open gain to a stop. These are three separate decisions. The 29 accounts which took the earlier put were exposed to one shared opportunity.

[Live four-account results](../research/audits/doc155/first_three/accounts.csv) · [Individual trades](../research/audits/doc155/first_three/trades.csv) · [Entry readings and exits](../research/audits/doc155/first_three/decisions.json) · [Re-entry records](../research/audits/doc155/first_three/reentry.json) · [Quote reconstruction](../research/audits/doc155/first_three/quotes.json)

## The same three fills in all four accounts

The combined champion, Original Summit, Advanced Entry alone and Exits + Pressure each began with ₹1,00,000. Each produced one win and two losses. I matched the source, contract, exact entry and exit timestamps, fills and recorded ask/bid across all four.

| Entry → exit IST | Source and option, 22 Dec expiry | Paper fill → exit | Gross ₹ | Buy ask → sell bid | Units | Net ₹ |
|---|---|---:|---:|---:|---:|---:|
| 09:21:00 → 09:29:20 | noise_brk 25650 PE | 102.20 → 113.95 | +11,456.25 | 102.10 → 113.95 | 975 | +11,248.35 |
| 09:59:36 → 10:03:03 | ts_c20_9y 25600 CE | 102.00 → 86.10 | −16,536.00 | 102.50 → 86.70 | 1,040 | −16,700.38 |
| 10:09:48 → 10:31:46 | spot_orb45 25650 PE | 123.40 → 110.30 | −9,366.50 | 122.15 → 110.30 | 715 | −8,710.74 |
| **Total per account** | **3 trades** | | **−14,446.25** | | | **−14,162.77** |

The project pricing model independently spends the available balance on whole lots, allowing for the modeled buy fee. Net uses the recorded ask and bid and ₹811.77 in total modeled fees. Here the third recorded ask was below the paper trade print, so the modeled loss is smaller than gross. Repricing through available levels gave **−₹14,269.97** with all six recorded depth packets matched to the raw stream. Adding another 25 bp per side to the ask/bid case gave **−₹15,595.81**. These are estimates for paper decisions. No broker execution or queue position was observed.

### 1. The cheaper put was refused before Advanced Entry could affect the decision

The opening winner had closed at ₹113.95. At 09:58:59 the [Summit cheaper rule](../apex/engine/summit.py) compared the new 25650 PE reference price of ₹98.95 with that earlier exit. It refused the lower price. The new model logged “blocked upstream” with a keep reading. Bank Nifty, Fin Nifty and the weighted basket all supported the put. Its bid had improved by ₹4.70 over the earlier ask in 15 seconds and ₹12.05 in a minute. The opposite call had weakened over both intervals.

Twenty-nine other account books bought that contract at 09:59:00. The recorded alternative in conductor_m bought at a paper print of ₹99.50 and closed at ₹132.10 at 10:28:25. I checked the ₹99.75 ask and ₹132.10 bid independently in the [raw quote audit](../research/audits/doc155/first_three/alternative.json). On the same prior modeled balance, 1,105 units would have earned **₹35,369.57** after costs at those quotes. Full-size execution at those prices is unconfirmed.

The two later losing entries both occurred while the alternative was occupied. Those two lost ₹25,411.12 net together. The **₹60,780.70 local difference** compares mutually exclusive paths. It is not an incremental profit forecast. Twenty-six accounts reached the same ₹46,617.92 closed net total through the cutoff. Open risk and the rest of the day are excluded.

**Historical challenge.** Five earlier Summit rejections by this rule matched a recorded source fill. Their net results were −₹10,929.16, −₹11,235.44, +₹5,588.70, +₹9,734.73 and +₹5,469.39. Their sum was −₹1,371.78. None had overlapping Summit entries. This comparison does not regenerate later account decisions. Simply removing the restriction would depend heavily on today's single event. [Every match and overlap](../research/audits/doc155/screen/cheaper.csv)

### 2. The call was a failed bounce

The [entry model](../apex/engine/summit_entry.py) protected the call after a ₹4.55 improvement over the previous 15-second ask. Over 60 seconds the call had weakened ₹9.80, the opposite put had improved ₹7.35 and the future had moved 22.75 points against the call. All three current peer readings were adverse. Only 3 of 13 earlier paths reached the modeled target, yet 9 cleared the modeled friction. The latter exceeds the weak-path cutoff. Removing the runner safeguard alone still would not make this a veto. Neither the short reversal test nor the absorption test fired.

The best qualifying bid was ₹102.20, below the ₹102.50 buy ask. The position never offered a profitable sale at the sampled bids. The Council rules recorded a 15% stop at ₹86.70. The account ultimately received a paper print of ₹86.10. The new pressure check needs a new opposite summit_turn position and agreement at that moment. It does not continuously close a trade just because peers turn against it.

**Historical challenge.** I measured a related trigger pattern in the earlier archive. It required negative directional one-minute futures and basket moves, falling own premium over one and five minutes, a rising opposite premium over one minute, and a positive directional basket move over ten seconds. The ts_c20_9y subset had **30 entries, 18 wins, 12 losses, eight stalled losses and one 20% runner**, net +₹1,12,946.85 at the original modeled quantities. This is a diagnostic proxy using the stored weather fields, not an exact reconstruction of the new peer series. A blanket veto would discard valuable trades. [Screen definitions and counts](../research/audits/doc155/screen.py) · [237 original trades](../research/audits/doc155/screen/archived_trades.csv)

### 3. The last put missed the profit lock by ₹0.312

The [exit plan selector](../apex/engine/summit_policy.py) assigned source management to this opening-range breakout. The [original premium lock](../apex/engine/paper.py) arms at 18% above the paper entry, then trails 10% below the best. ₹123.40 × 1.18 = ₹145.612. The highest qualifying print and the saved peak were ₹145.30, about **+17.75%**. The lock never armed. The high bid of ₹144.85 was **+18.58%** relative to the ₹122.15 entry ask. The two price bases straddled the threshold. At the sole opposing turn at 10:12:41, the ₹123.10 bid exceeded the ₹122.15 paid reference and the peers did not agree with a reversal. The position eventually reached the 10% hard stop.

**Quote-path experiment.** I preserved the 18% arm and 10% trail and changed the reference to the all-in buy ask and a sellable bid for 715 units. The captured entry depth supported those units at ₹122.15. The arm was ₹144.137. The observed bid armed it at 10:23:46.775. The trail was ₹130.37. The first qualifying decline was at 10:28:23.744. Requiring a later eligible quote at least one second after the signal produced a modeled exit at 10:28:25.708, about ₹132.09 through visible bids. Estimated net was **+₹6,836.59**. Ten alignments of a 100 ms grid produced **+₹4,763.83 to +₹6,836.59**. Holding the first two trades fixed, this leaves **−₹688.20 to +₹1,384.56** for the three trades. It does not guarantee a green day.

The diagnostic samples qualifying fresh packets and visible levels, waits up to five seconds for a later quote, and does not model queue priority, actual scheduling, partial execution or new signals after exiting. The raw recorder prefix was read only through five seconds after the last exit. This is a retrospective, event-level test constructed after observing the losses. The frozen comparison does not include this experimental rule.

**A failed alternative.** An early close after 60 seconds, if the best full-size bid gain had been under 1% and the current loss reached 5%, would have cut the call to −₹5,691.06. It also changed the opening winner from +₹11,248.35 to **−₹7,338.39**. The first two trades together would be worse by about ₹7,577. Do not infer from one stalled trade that a general timeout is profitable.

## Other accounts and the earlier full-engine archive

The [live closed-trade screen](../research/audits/doc155/screen/closed_through_103146.csv) contains 99 books with a closed trade by the cutoff. Forty-seven were net positive and 52 were nonpositive. Of 38 account books with closed activity, 29 were positive. These are correlated accounts. It would be misleading to treat them as independent votes or count them as 29 separate opportunities.

I separately repriced 36 account books stored in the Doc 150 engine output, with 41 scored dates and 19 October excluded. Thirty-five accounts had 41 usable dates. conductor_fo had 40 because of an unavailable or stale price on 9 December. The scoring script matches the published Summit daily net within two paise on every date. Each day starts with ₹1 lakh. Totals are sums of daily P&L. Drawdown uses cumulative day closes. All figures use the project's modeled fee schedule and observed asks and bids. They do not assume full depth.

| Account | Green/red days | Trades | Losing trades | Net ₹ | Worst ₹ | Drawdown ₹ |
|---|---:|---:|---:|---:|---:|---:|
| Earlier Summit | 28/13 | 237 | 85 | 17,13,839 | −29,831 | 66,581 |
| conductor_s17 | 28/13 | 239 | 85 | 17,23,841 | −29,831 | 66,581 |
| conductor_alpha | 24/17 | 286 | 116 | 11,97,227 | −32,714 | 1,08,146 |
| conductor_m | 20/21 | 389 | 182 | 4,06,486 | −77,133 | 2,19,525 |
| conductor_sl | 18/23 | 306 | 143 | 3,37,581 | −39,033 | 1,79,314 |
| conductor_wp60 | 21/20 | 365 | 168 | 4,64,074 | −66,018 | 1,88,158 |
| conductor_rg | 20/21 | 324 | 148 | 4,36,303 | −37,617 | 1,01,894 |

The s17 advantage came from 6 November and 3 December alone. It took the same two losses today. The accounts that selected today's earlier put generally traded more and incurred larger historical drawdowns. Today's result identifies a missed opportunity but provides insufficient evidence for a controller switch. The historical studies also used this archive for development.

[All historical accounts](../research/audits/doc155/screen/archived_accounts.csv) · [1,476 account-days and missing evidence](../research/audits/doc155/screen/archived_daily.csv) · [Matched rule events](../research/audits/doc155/screen/cheaper.csv) · [Repricing code](../research/audits/doc155/accounts.py)

For archived quotes I used the captured buy observation at the exact same time and contract where available. Otherwise I used the stored fill observation age from fill_ev, which is the same field the engine captures rounded to milliseconds. Exchange last-trade time can be ahead of the receipt clock. An unavailable observation was left unpriced. The two observations agreed within 0.51 ms in 6,534 checks, including repeated checks of identical fills. The screen cannot infer entry capacity at the visible ask for every historical account.

## What to test next, in order

1. **Align the breakout profit lock with execution.** Compare the original 18/10 lock to exactly the same thresholds using the full-size cost at entry and a fresh liquidation estimate for the original units. Keep paper decisions independent of dashboard updates. Log the basis, peak, remaining liquidity and the next eligible exit. Report missing depth and compare all 33 archived opening-range trades, including five runners. Seven of the nine breakouts peaking between 10% and 18% already closed profitably. Lowering every threshold may damage those trades.
2. **Test one narrow re-entry exception.** For an otherwise blocked Breakout, record whether a fresh break in the underlying is confirmed by both 15- and 60-second gains in the own bid relative to the old ask, a fall across the opposite spread on both horizons, and at least two supporting peers. A cheaper premium alone cannot distinguish decay from a renewed move. Require unchanged affordability, source and account checks. Compare the original and modified account paths including displaced trades, subsequent all-in balances and realized exits. The five older matches are too few for a reliable success rate.
3. **Challenge rebounds by source.** For the Council pullback, measure whether the bid remains above its initial ask after the first bounce and whether participation persists. Compare this to the original source stop and pressure checks. Count losses, displaced winners and changes in the 32 original runners. Never turn a historical outcome or a later mark into an entry input. Evidence here argues against a broad peer veto and against the tested timeout.

These experiments remain separate from the frozen four-account test. No live strategy was changed.

## Live latency and replay status

The [matched latency window](../research/audits/doc155/first_three/performance.json) covers 09:16 inclusive to noon exclusive. Friday recorded 372 steps above 300 ms and two above one second in 93,349 steps. Monday recorded 128 and zero in 93,132 steps. Different tapes and host conditions prevent a causal performance claim. The call trigger still took 431 ms, including 147 ms of save preparation. The step recording its exit lasted 797 ms, including 425 ms of save work. That step's duration includes work after the trading decision. It cannot by itself explain the 15% loss. The earlier latency work preserved the decision rules.

**New study underway.** The preflight verified all 42 historical seeds, the archived 237 scored Summit trades, 43 non-movers and 32 runners. The [historical driver](../research/audits/doc151/history.py) started at 12:02 IST with one Idle-priority worker and isolated outputs, under the same lock as the post-close run. At 12:35 IST it had processed 115,000 engine steps on 18 December. Sampled worker RSS had peaked at 377 MiB. These are progress observations only. See [events](../data/replay/batch/doc151/events.txt) and [worker memory](../data/replay/batch/doc151/history_health.json) for updates. The latest health record may outlive the process.

The scheduled 16:00 IST task should report the closed live accounts separately, wait for the serial worker to release the lock, include the new finalized recording and resume pending dates. The post-close launcher permits one worker while the other above-normal Python systems are running, two at most when there is headroom. This can take multiple days. The [handoff](../research/audits/doc151/README.md) explains checks and outputs. The complete study must pass independent packet checks, after-cost arithmetic, source hashes and control comparisons before it can answer whether Advanced Entry improves results. Do not count unfinished dates as zero or treat these archive tables as the new study.

**Recorder correction.** The earlier Doc 154 probe redirected book data but the recorder had its own output location. I identified all 171,300 synthetic packets in 16 pre-market files by their exact generated rows and timestamps and moved only those test files into a [separate archive](../data/replay/batch/doc154/synthetic/manifest.json). The production tape reader did not include these suffixes. I also restricted the batch inventory and redirected both test recorder processes. This changes the probe file hash from the earlier evidence snapshot. No production tape, strategy or live process was modified.

**Reproduction.** Run `py -3.13 -B research/audits/doc155/intraday.py` for the first three trades, `py -3.13 -B research/audits/doc155/screen.py` for the archived trigger screen and live closed books, and `py -3.13 -B research/audits/doc155/accounts.py` for the earlier account and rule comparisons. Each runs independently at Idle priority. Use the original local data and archived ledgers. The intraday script reads only the required prefix of the main recording. No credentials or broker calls are needed.
