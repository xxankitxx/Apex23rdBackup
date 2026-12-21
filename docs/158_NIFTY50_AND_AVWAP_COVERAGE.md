# 158 · Nifty 50 and anchored VWAP coverage

**21 December 2026 · Dashboard implementation and offline checks**

**Follow-up** · [Document 159](159_EIGHT_OPTION_SWING_AVWAPS.md) extends swing AVWAPs to ATM, two ITMs and one OTM on both sides. It supersedes the two-second sampling cadence below. The figures here describe the earlier release.

The first release reused the trading basket. Of the latest 50 constituents, 18 had cash subscriptions and only 14 had positive Nifty weights. SHRIRAMFIN, BSE, BAJAJFINSV and SBILIFE had zero Nifty weight in that configuration. The 14 covered 61.36% of the old configured weight. An interface labelled “Nifty” could therefore miss the contribution of 36 constituents. I left that limitation in the first release.

This update adds an independent 50-name input to the **LIVE market evidence** display. The original Heavyweights strip, engine features, four books, all-in sizing, orders, entries and exits are unchanged. Nothing in the new display changes a trade. There is no profitability claim.

## What to look for on the next normal live start

1. In **LIVE → Market evidence**, read **Nifty x/50 fresh** as the number with recent prices. **x/50 scored** means that many names have comparable observations one minute apart. A fresh tab needs about a minute to build its first comparisons. A missing name can be an important heavyweight, so check covered weight as well as count.
2. Open **Nifty 50**. Check mapped names, fresh candles, primary fallbacks, missing names, 1-, 5- and 15-minute breadth, supporting and opposing contributions, sectors and concentration. One basis point is 0.01% of the index. Contributions are estimates signed for the selected call or put. The previous-close comparison only uses stocks with a matching previous-close change.
3. Go to **Panels → Anchor & level detail** under Side Watch or open **AVWAP** within Market evidence. Read across the selected contract from today's opening anchor to the two earlier trading sessions. The dates above the last two columns are day/month. The highlighted option is the current selection or held strike. A dash withholds a value. Swing rows give both the origin and the first confirmation time.
4. If the broker does not deliver one-second candles, the display can show a smaller count. Check the feed status before interpreting the score. Existing trading quotes remain in use even if the observer exits. `APEX_NIFTY50=0` at the next launch disables this observer and its extra anchors.

## Basket, sources and scoring

- The [dated basket](../apex/rules/nifty50_20261125.csv) contains 50 unique symbols and ISINs. Reference weights sum to 100.00%. They are the [25 November Taurus Nifty index allocation](https://taurusmutualfund.com/sites/default/files/2026-11/nifty-index-constituent-as-on-25_11_2026.pdf). The [constituent list](https://www.quantsapp.com/nifty-50-stocks) was cross-checked on 21 December. Weights can drift. They require a dated refresh after rebalancing. Sector names are display groups.
- The [ICICI security master](https://directlink.icicidirect.com/MotherAppMaster/SecurityMaster.zip) resolved 50 distinct NSE cash tokens and 50 matching ISINs. All 18 common tokens agreed with the saved primary registry. This validates identities. Only the authenticated live session can establish actual delivery.
- [Breeze candle streaming](https://api.icicidirect.com/breezeapi/documents/index.html) supplies one-second cash candles via a separate connection. These aggregated bars cannot reconstruct every constituent tick. The main feed keeps its original subscriptions and packet recorder. The new candles are transient dashboard data and do not extend historical engine tapes.
- The browser accepts a report from the current session at or before engine publication. After 3.5 seconds without a timely report it ignores the candle feed. Individual observations expire after five seconds. Each name has one weight. A fallback quote uses that same weight where the full basket is available. A one-minute return cannot cross a change in source, weight or socket generation. The original 14-stock path remains available if the entire basket report is missing.
- Only the matched one-minute return votes. For each member, divide the return by 0.10%, cap to ±1, multiply by its share of Nifty, and reverse the sign for puts. Add these and multiply by the 20-point stock budget. The component display normalizes within covered weight. The consolidated score applies coverage once, leaving missing weight unallocated. Sectors, concentration and longer windows add no votes.

## What the AVWAPs measure

For a session leg, use exchange average traded price × cumulative quantity as the estimate of turnover. Add turnover across the requested legs and divide by their combined quantity. For the oldest anchor this is `(A₂Q₂ + A₁Q₁ + A₀Q₀) / (Q₂ + Q₁ + Q₀)`. A missing intermediate day invalidates that anchor. Exchange day averages can include trades outside the exact first chart candle and are rounded. These are session-based proxies for the 09:15 lines.

| Instrument | Display and safeguards |
|---|---|
| Nifty futures | Current session, preceding session and two sessions back. Existing completed 1-minute journals provide a historical fallback using (high + low + close) / 3 weighted by volume. Require 375 consecutive minutes to 15:30. This omits later trading and is labelled as an estimate. Older journals lack an expiry field so the configured monthly expiry is inferred for each date. Suppress cross-month rolls. |
| Futures swings | Use up to 90 contiguous completed minutes. Require a strict local extreme against two minutes on each side and positive pivot volume. Rank by separation, retreat relative to typical range, volume and age. One high and one low at most. The line starts at the pivot and becomes visible after both confirming minutes finish. |
| Calls and puts | Show the selected strike, watched references, ATM, two ITMs and one OTM on both sides where subscribed. Match exact weekly expiry, strike and side in the nightly `fall_levels.json` summaries. Never stitch a different strike into a missing leg. Prioritize the existing nightly records. A best-effort closing snapshot can fill missing contracts, including next week around expiry. It samples the final 35 seconds and can precede the last trade. |
| Existing chart confirmation | Watched option swing lines keep their 45-minute sample window. The opposing 15-minute condition, own 5-minute recovery and 1-minute continuation still require their own observations. The new lines provide context without a duplicate score. A one-second sample can miss an intrasecond wick. |

For **22 December**, the saved 21 December summary contained 58 options in that weekly expiry. Fifty also had matching 18 December records. The 25,500 CE had daily averages of ₹135.79 and ₹245.60 respectively. The 25,700 PE had ₹144.75 and ₹109.02. These are historical inputs. The next live price and quantity are still required for each displayed line. The two futures journals covered all 375 minutes and the configured expiry was 29 December.

## Engine isolation and measured limits

The [live launcher](../apex/feed_breeze.py) hands the existing session fields and already-loaded NSE master to an [idle-priority child](../apex/breadth_live.py) through a private pipe. No new credentials are stored, no second login is made and no per-packet code was added to the trading callback. The child runs a separate candle client, clears its data on disconnect and backs off on errors. It publishes one local dashboard JSON report per second. The gateway exposes it read-only.

The [anchor reader](../apex/dashboard_anchors.py) takes one read-only pass over the registered portion of the table roughly every two seconds. It compares row sequence numbers before and after the copy. A row being written is skipped without retrying or waiting. Other stable rows survive. There is no new engine timer or per-tick calculation. The child exits on parent pipe closure. The display still uses shared resources including CPU time, network and local storage.

### Synthetic pressure test

The [test harness](../research/design157/observer_check.py) uses mock authentication, the public security master, an isolated table with a random name, a temporary recorder and generated events. It also checks that the observer actually publishes all 50 names and reads synthetic future and option values. A separate 10 Hz reader calls the normal table snapshot method. It does not run the strategy. No recorded market day was replayed and no live trading process was started or restarted.

The final run used two 50,000-packet control batches, four with the observer running, and two more controls. Every generated sequence was checked against the compressed recorder output. Values for callback medians and p99 are medians of the respective batch statistics.

| Final synthetic run | Observer off | Observer on |
|---|---:|---:|
| Ordered packets retained | 200,000 / 200,000 | 200,000 / 200,000 |
| Dropped or malformed packets | 0 | 0 |
| Median callback | 32.2 µs | 28.6 µs |
| p99 callback | 141.75 µs | 100.4 µs |
| Independent reader wake delay, median / p95 | 0.649 / 2.113 ms | 0.699 / 2.756 ms |
| Snapshot time, median / p95 | 390.7 / 2,883.5 µs | 422.8 / 2,492.4 µs |
| Reader samples with an overlapping write still present after retries | 10 / 99 | 7 / 71 |

**Interpretation.** The recorder retained every generated packet. Repeated writes to one synthetic cash row also produced occasional inconsistent snapshots under both conditions. An overlapping snapshot and a missing recorded tick are distinct failures. The observer discards an inconsistent row. The independent reader's p95 wake delay was 0.643 ms higher with the observer. An earlier below-normal priority build also showed slower median callbacks at 39.9 versus 34.9 µs and higher p99 at 372.75 versus 356.3 µs. After switching to idle priority, callback comparisons reversed. Scheduling noise, different sample counts and the lack of real network traffic preclude a claim of either a speedup or zero overhead.

For the first real session, compare the existing feed callback p99, recorder drop and bad-packet counts, torn rows, engine loop timing and feed age under similar message rates. Check the broker connection, the live coverage count, and whether current anchors continue updating. A broker-side omission cannot be detected from local recorder counts alone.

### Offline regression checks

99 focused Python tests passed, including read-only gateway delivery, quote freshness, disconnects, mismatched registries, busy rows, quantity weighting, missing minutes, trading-day and expiry handling, position panels and burst handling. JavaScript checks cover the stock and level calculations, stale and future-dated reports, duplicate names, contract mismatches and six-factor scoring.

The [browser harness](../research/design157/live_ui.cjs) uses synthetic data with intercepted requests. Position and account dimensions matched the original interface at all 17 tested widths from 320 to 1,920 pixels. The top bar varied by one pixel at three widths. The expanded anchor table and 50-stock detail passed the overflow checks. The test also removes stale readings while the main feed remains healthy. In the final run, updating 61 synthetic frames with the expanded displays took 1.3 ms at the median and 3.6 ms at p95. This measures synchronous browser work, excluding final layout, paint and network delay.

To repeat the offline checks, use `node research/design157/live_coverage.cjs` for stock and AVWAP cases. For the generated packet test run `py -3.13 -B research/design157/observer_check.py "<path to public SecurityMaster.zip>" --repeat` from the project root. The burst test deliberately creates high local load, so reserve it for outside trading hours.
