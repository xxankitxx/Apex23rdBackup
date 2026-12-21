# 160 · LIVE AVWAP scoring across eight options and Nifty futures

**21 December 2026 · Advisory dashboard**

**Follow-up** · [Document 161](161_LIVE_SCORE_AUDIT.md) covers all six factors and the updated conflict measure. Opposing lines on a single chart now remain visible within that chart's existing allocation.

The earlier release displayed the expanded charts but still evaluated the two Side Watch reference contracts. It discounted the reading for a different selected strike and forced a pending grade. In LIVE the score now uses the eight specified options and the Nifty future. The selected contract determines which confirmation is explained. The original Side Watch badges remain available as a separate reference.

## Reading the panel

Open **LIVE → Market evidence → AVWAP** or **Panels → Anchor & level detail**. The new table shows the signed contribution of each option for the selected side, four 15/5/1 tests and the futures contribution. A dash indicates missing evidence. A zero means an observed neutral or unconfirmed result.

![Generated example of the new points table](../output/design/Apex_AVWAP_Score_Example.png)

In this generated call example, the ATM pair supplies +3, first ITM +2 and second ITM +1. The OTM pair opposes the call by 3. Futures add 3. That makes **+9 in favour, 3 against, net +6 of 15**. The broader evidence calculation preserves both sides of that disagreement. The 8/8 count measures fresh option prices. It can reach eight before every swing or candle is available.

The commentary reports the net points, supporting, opposed and balanced premiums, opposing pairs, futures position, the selected strike's previous-session line and closest confirmed swing where available. It explains which event is still missing or which side has completed the sequence. The entry journal saves that text from the matching pre-trigger observation. Future price movements and P&L cannot rewrite it. A new version of the tab-local journal keeps older pair-only grades separate.

## Allocation and safeguards

| Input | Maximum | Rule |
|---|---:|---|
| Four calls and four puts | 8 | Each gets 0.5 for session anchors and 0.5 for distinct confirmed swing anchors. |
| Four matched call/put pairs | 4 | Each complete ordered sequence gets one signed point at most. |
| Nifty future | 3 | Session anchors get 1.5 and confirmed swings get 1.5. |
| Total | **15** | The same AVWAP budget as before. No reallocation to available charts. |

These allocations are design choices, with no historical optimization or claim of improved returns. The four pairings use the same distance from ATM in opposite strike directions. At an example ATM of 25,600, the pairs are 25,600 CE / 25,600 PE, 25,550 CE / 25,650 PE, 25,500 CE / 25,700 PE and 25,650 CE / 25,550 PE. Extras such as a held strike outside the band stay visible without another vote. Their own sequence is unavailable until the strike lies within the eight.

**Location.** The observer supplies last-traded prices and timestamps from the same read as the anchors. Compare each price with today's session, previous session and second previous session AVWAPs, then the confirmed high and low swing lines. Use a ₹0.05 comparison grid with a one-grid-step neutral band. Within one instrument, ignore a repeated level on this grid, giving the opening family first use. Average the signs of the remaining comparisons within each family. A missing family contributes neither points nor coverage. The same price on two different instruments is not a duplicate.

For a call, strength in calls and futures supports the reading, while strength in puts opposes it. For a put, invert all signs. If calls and puts strengthen equally on both sides, those location contributions cancel. This is a bounded directional model. Correlation between market inputs still exists. There is no claim of nine statistically independent predictions.

**Confirmation.** For each pair, require the opposing contract's complete 15-minute sampled bar to stay below its moving previous-session AVWAP, including its high against the ending line. This bar must have finished before the candidate's 5-minute bounce began. The latest completed opposing 15-minute bar must still pass. The candidate must begin above its line, touch or cross it, reclaim it and finish higher over the five minutes. Its following minute must stay above and extend the close. The pair must still be aligned now. The reverse sequence contributes negatively. Stages and repeat checks never earn separate points. The first complete sequence can appear at 09:36 after a full 09:15 start. Restarts, gaps and stale quotes require fresh complete windows.

**Grade and uncertainty.** The normalised factor reading is 100 × net points ÷ covered AVWAP points. Quality is covered points ÷ 15. The combined model applies quality once, so its AVWAP contribution is precisely the signed net. Support and opposition are split for conflict reporting without increasing coverage. For example, +9 and −3 consume 12 points of directional evidence and contribute +6 to the score. A missing selected sequence, an absent or neutral future, or disagreement with the selected sequence prevents a strong directional grade. The existing 75-point coverage and order-flow requirements still apply. This affects the advisory grade only.

**Data integrity.** Use a same-day report at or before publication, the same feed reconnect count and matching option expiry. A report older than 3.5 seconds or a stale price over five seconds old cannot contribute. Previous-session summaries require exact expiry, strike and side. Missing or invalid minutes break the confirmation history. Swing anchors are available only after two confirming minutes. A single reference swing for the same contract, direction and clock can replace the corresponding observer line, with no second vote. The legacy pair-only formula remains for simulated views. A missing LIVE observer cannot fall back to its full 15 points.

One-second sampling can miss short wicks. Day averages are rounded and prior futures history can include one-minute typical-price estimates as explained in [Document 158](158_NIFTY50_AND_AVWAP_COVERAGE.md). The previous-session chart requirement uses sampled observations, not certified exchange OHLC.

## Implementation and verification

- [Observer](../apex/dashboard_anchors.py) and [minute summaries](../apex/option_swings.py) reuse the same read-only snapshot and one-second publication. No new subscription, engine calculation, feed callback, recorder task, polling interval or separate process was added. Up to 45 minute summaries are retained per contract. Calculations and JSON serialization in the observer have a nonzero cost.
- [Chart scoring](../apex/static/insight-levels.js), [combination and entry journal](../apex/static/insight-model.js) and [presentation](../apex/static/insights.js) run in the browser. Candidate entries share the calculation for a side within each frame. No sizing, routing, order, stop or exit change was made.
- **108 focused Python tests passed.** [New cases](../tests/test_option_swings.py) compare the timing windows against the original sample calculation across all eight legs for 61 generated minutes. Additional cases cover the first eligible minute, a brief opposing breach, stale/busy rows and a removed previous-session input.
- [Browser calculation checks](../research/design157/live_avwap.cjs) reverse each leg independently, remove inputs, duplicate levels, change the held strike, reverse futures and check that the net, uncertainty, confirmation and conflict remain bounded. Six JavaScript suites passed. The synthetic integrated case reached 89.272 covered points. The journal retained its pre-trigger futures price when the current quote reversed.
- [Headless dashboard checks](../research/design157/live_ui.cjs) used intercepted requests and generated observations. Position and account dimensions matched their baseline at 17 widths from 320 to 1,920 pixels. The top bar varied by one pixel at three widths. The last run took 1.0 ms median and 2.4 ms p95 for the synchronous 50-stock and anchor UI update, excluding layout, paint and external network time.

### Generated packet checks

[The isolated harness](../research/design157/observer_check.py) used a mock broker, temporary recorder, private shared table, 58 generated near-week option histories, 50 synthetic stock candles and a separate 10 Hz table reader. Each run split four observer-off control batches around four observer-on batches. Each batch fed 50,000 generated cash packets through the real callback and verified their recorded order. Both runs exercised a minute close with eight timing records, nine price marks and 16 swing lines. The comparison disables the entire observer for the controls. It does not isolate the incremental cost relative to Document 159.

| Measure | Run 1 off | Run 1 on | Run 2 off | Run 2 on |
|---|---:|---:|---:|---:|
| Recorded in order | 200,000 | 200,000 | 200,000 | 200,000 |
| Dropped or malformed | 0 | 0 | 0 | 0 |
| Median callback, µs | 23.25 | 23.40 | 24.10 | 25.00 |
| Callback p99, µs | 59.35 | 67.15 | 66.50 | 63.90 |
| Reader wake delay p95, ms | 2.339 | 2.744 | 3.222 | 1.991 |
| Reader snapshot p95, µs | 3,791.0 | 2,143.6 | 1,916.9 | 2,069.9 |
| Overlapping writes still present after reader retries | 4/59 | 1/63 | 1/63 | 3/62 |

The callback statistics are medians of the corresponding batch measurements. All 800,000 generated packets were recorded in order. A read overlapping a write can yield an unusable sample even when the recorder has every update. The observer skips unstable rows. Median callback time was slightly higher in both runs. Tail timing moved both ways. Neither a zero-latency guarantee nor live tick integrity can be established from these tests. Engine loop time, feed age, broker delivery and recorder health still require real-session observation.

No recorded market replay ran. No live system was started or restarted. The new observer payload and dashboard take effect together at the next normal live start and page load.
