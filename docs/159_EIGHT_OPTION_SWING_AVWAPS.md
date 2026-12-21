# 159 · Swing AVWAPs across eight Nifty option contracts

**21 December 2026 · LIVE and Side Watch · Display only**

**Scoring update** · [Document 160](160_LIVE_AVWAP_SCORE.md) supersedes the earlier reference-pair scoring restriction described below. LIVE now scores all eight contracts and Nifty futures within the same 15-point allocation.

The original [Side Watch worker](../apex/engine/sidewatch_samples.py) computed pivots only inside the two reference-leg calculations. Its nearby strike loop returned current and previous-session levels. The [session table added in Document 158](158_NIFTY50_AND_AVWAP_COVERAGE.md) extended the opening anchors and futures swings, leaving this gap in the option swing coverage.

## Where the additional lines appear

Open **Panels → Anchor & level detail** in Side Watch or open **AVWAP** inside LIVE market evidence. Below the opening levels, **Option swing AVWAP** shows an independent high anchor and low anchor for each premium. The highlighted row is the selected or held contract. Each time pair shows the origin minute and the later time when both confirming minutes had finished. The count above the table refers to contracts with at least one confirmed line.

[Desktop example](../output/design/Apex_Option_Swings_desktop.png) · [Mobile example](../output/design/Apex_Option_Swings_mobile.png) · Both examples use generated inputs.

| At an example ATM of 25,600 | Calls | Puts |
|---|---:|---:|
| ATM | 25,600 CE | 25,600 PE |
| First ITM | 25,550 CE | 25,650 PE |
| Second ITM | 25,500 CE | 25,700 PE |
| First OTM | 25,650 CE | 25,550 PE |

The original watched pair and a selected or held strike are included as extra rows when outside those eight and on the same expiry. The live score still uses the established reference pair for the 15-minute clearance, 5-minute recovery and 1-minute continuation. Additional swing levels carry no extra vote. No trading book, sizing, signal, stop or exit was changed.

## How the observer handles the data

- The existing idle-priority 50-stock observer reads the already subscribed front-week options from the shared quote table. It now samples once per second, aligned to a fixed offset in the second, using the existing once-per-second publication. No extra process, broker subscription, per-tick work or browser request was added in this change.
- [Option history](../apex/option_swings.py) follows each exact expiry, strike, call/put side and instrument token. It keeps up to 45 completed minute summaries per active contract, including neighbours that might move into view as ATM changes. It does not depend on a previous-session option observation.
- A valid minute requires all 60 one-second samples. A stale price, invalid volume, decreasing quantity, failed row consistency check or changed token interrupts the affected contract. A missed observer second, expiry change or feed reconnect resets the affected history. A restart needs fresh minutes. No tape or backfill is used.
- Each pivot requires two complete minutes on **each** side and positive pivot-minute volume. Strict highs and lows are ranked independently by separation from neighbours, subsequent displacement, typical range, relative volume and age. Flat, tied or unconfirmed extremes cannot create a line. At the earliest, a 09:17 pivot becomes visible at 09:20.
- At each completed minute, the line is **(latest turnover − turnover just before the pivot minute) ÷ (latest cumulative quantity − cumulative quantity just before the pivot minute)**. Each turnover comes from exchange day average × cumulative quantity. This includes the pivot minute. The result can reflect rounding in the exchange average. The one-second samples used to locate a pivot can miss shorter wicks.
- The dashboard preserves a valid original reference reading for the same contract, minute and swing direction. Otherwise it uses the observer's independent reading. It withholds expired or future-dated observations. Waiting for samples, fewer than five complete minutes and no confirmed swing are different states. A dash marks a missing direction when the other direction is available.

## Evidence from isolated tests

**106 Python checks passed.** [The new cases](../tests/test_option_swings.py) exercised eight distinct generated price and volume series over 55 minutes, including the 45-minute rolling boundary. For every eligible minute they checked the existing watched-pair pivot calculation and independently weighted the generated individual prices from each pivot. They also covered clock gaps, counter resets, instrument changes, stale and busy rows, feed reconnection, expiry rollover and missing previous-day history.

JavaScript tests checked both option directions, ATM changes, invalid timestamps, exact contract matching and reference precedence. The browser test displayed eight rows with 16 confirmed values on generated inputs. It checked stale-data removal and overflow across 17 widths from 320 to 1,920 pixels. The original position and account dimensions remained unchanged.

### Paired load checks

[The synthetic harness](../research/design157/observer_check.py) created a private shared table, 58 generated front-week histories, 50 simulated stock candles, a temporary compressed recorder and a separate 10 Hz table reader. Each completed run used four observer-off control batches split before and after four observer-on batches, each with 50,000 generated cash updates. Both runs published both swing directions on all eight contracts at the minute boundary while recording the cash updates. The comparison is with the **whole observer disabled**. It cannot isolate the marginal cost of this feature from the rest of the observer.

| Metric | Run 1 off | Run 1 on | Run 2 off | Run 2 on |
|---|---:|---:|---:|---:|
| Packets recorded in order | 200,000 | 200,000 | 200,000 | 200,000 |
| Dropped or malformed packets | 0 | 0 | 0 | 0 |
| Median callback, µs | 22.10 | 22.00 | 22.15 | 22.15 |
| p99 callback, µs | 35.10 | 32.00 | 34.65 | 32.45 |
| Reader wake delay p95, ms | 3.529 | 4.061 | 4.020 | 3.002 |
| Reader snapshot p95, µs | 2,043.6 | 2,048.9 | 2,126.7 | 2,119.9 |
| Reader samples with overlapping writes after retries | 0/57 | 0/54 | 3/57 | 1/55 |

Callback statistics are medians of the respective batch statistics. One additional attempt ended before the observer-on measurement because Windows briefly denied the test reader access during a file swap. The test reader now mirrors the gateway's short retry. That interrupted attempt is excluded from the completed-run totals.

**Limits.** These tests verified local recorder ordering and the new calculations. The callback timings were similar. Reader wake delay moved both ways. This does not establish zero end-to-end engine latency impact or prove that a broker will deliver every market tick. Live engine loop time, feed age, recorder drops and callback p99 still need observation at comparable message rates during a real session. No live process was started or restarted, and no market replay was run.
