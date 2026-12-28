# 219 · LIVE card and today's paper ledger

28 December 2026 · IST · Three parallel UI reviews and an integration pass

**What was checked.** The two owner screenshots showed a 25,250 CALL after the sale and four closed trades. The live gateway reported a flat account at 11:52:34. At 11:53:14 I captured the four closed rows and the observer's S/R records. I compared the rows with the saved conductor book, then rendered the new ledger in a separate, network-blocked browser. The held-position preview uses labeled sample values. No historical replay or trading decision was run. I did not change sizing, execution, book selection, entry or exit rules, subscriptions or score weights.

## What the owner will see

| Area | Problem found | Change and boundary |
|---|---|---|
| Top of page | Looking at the held option and the current ATM could be confusing, especially after a strike change. | Spot stays in the main header. Futures LTP, its difference from fresh spot, strike, expiry, ATM CE and ATM PE are directly below. Two-sided bid and ask appear when valid. The Held badge requires the matching instrument. Quiet, reconnecting and snapshot values have separate labels. |
| Held price | An old 250 ms leading-edge limit could skip the last change in a burst. A cached LTP could displace a newer engine mark. | Record eligible extrema on receipt. On the next browser frame display the latest valid quote for that exact purchase. Discard queued quotes on reconnect or a different position. Show the price update time, bid, ask, observed premium high and low, and lock status. The gateway sends changed table samples about every 20 ms. This cannot depict every exchange print or establish zero tick loss. |
| Win probability | The main trade view did not carry the number. The old expanded trade section was the only place to see the basis. | The held card displays the source, time, sample and interval when available. A book reference, historical win rate in comparable cases, model estimate, and entry scenario have different labels. An explicit refusal, missing value or stale quote has a reason. A valid 0% remains visible. |
| Best and worst trade score | A small caption reused the chart's delayed starting point. It was easy to miss and could omit the first readings. | Two prominent values with IST times. A fresh, matching numeric score with sufficient answers can set an extreme before the chart's change baseline settles. The start of observation is shown. Equal values keep their first time. This is a record of observed signed scores, separate from the option's premium range and the day’s S/R record. |
| After selling | A final chart and score could dominate the current market until another trade. | While trading continues, switch back to the current candidate. If the previous held score arrives first, withhold it. Show the sale separately and keep the last observed range. An actual market close remains final. |
| Stock events | A breadth summary could hide a heavyweight reversing. | The most recent material reversal has priority over a continuing leader. Show the name, trade side, signed contribution and time. Hover for index weight and data basis. A fresh leader alone is never called a reversal. No extra score is added. |
| Paper ledger | The summary omitted fill prices, timing, costs, quantity and price path. | Seven columns, with an expandable Details button. The summary separates cash results from rule prices. Details show estimated fill basis, gross, fees, net, entry bid/ask, trigger timing, premium range, score observations and recorded entry scenario where present. |

### What the nine tiles mean

These are signed contributions to the displayed score. Positive supports the option shown, negative opposes it. The card reconciles FOR minus AGAINST with the displayed total. A zero can be neutral or a small contribution rounded to zero. A dash means no counted answer. An earlier reading awaiting refresh is identified and excluded. Select a tile, including by keyboard, for the reason. Escape closes the explanation.

| Tile | Meaning |
|---|---|
| Market evidence | Existing combined evidence from price levels, constituents and order activity. |
| Option forecast | Directional outlook for the particular premium. |
| Market push | Index, bank and heavyweight pressure relative to the trade. |
| Day direction | The session trend viewed for this option. |
| Other books | What the other books are holding. |
| Option chart | Call and put chart evidence. |
| Option holding up | A relative premium event. No active flag, missing scan, unmatched contract and stale data are distinct. Both sides active can neutralize each other. |
| Past patterns | Earlier comparisons of loss frequency. Equal opposing counts can contribute zero. |
| Next 2 minutes | Forecast direction relative to its uncertainty. A weak standardized move can be flat. A one-minute fallback is labeled. |

The screenshot alone cannot recover which branch produced the dash and two zeros. The new labels come from the underlying reading. They do not retroactively infer an event for HDFCBANK or any other stock.

### Probability and alert limits

The paired estimator uses the book's record for the first minute, then the comparable held sample through 1,800 seconds. The engine requires 25 observations and 15 days in the relevant band. Its premium input compares the top bid with the entry ask. It is not a guarantee of a full-size exit. A +20% before stop estimate is an entry scenario, including its own horizon and coverage warning. It is different from ending the trade in profit. For the 10:19:47 purchase, the held model's window ended around 10:49:47. The remaining 19 minutes 54 seconds were outside that window. The model and thresholds were left intact.

For the stock alert I used an initial display threshold of 0.20 on each side of the existing 20 stock points, within 30 seconds of continuous evidence. The reversal can remain prominent up to 12 seconds while evidence stays current. A change to the source, number of intervals, weights, fill or connection breaks continuity. Local readings use matched names. While starting up, the observer table can supply only its top 12. These choices describe display behavior and have no claimed trading edge.

## What actually reached the account

Four exact joins on contract key, originating book and full-precision purchase time. The saved paper record matched the two fills, fees, quantity, times, premium excursions and net. Each net reconciles to (sell fill − buy fill) × units − fees to the paise. All are paper fills. The account reported five legs priced at the best quote and three based on depth.

| Bought → sold | Contract | Account buy → sell | Observed premium high / low | High at | Charges | Net ₹ |
|---|---|---:|---:|---|---:|---:|
| 09:45:32 → 09:54:17 | 25,350 PE | 124.45 → 145.40 | 145.80 / 118.45 | 09:54:16 | 308.72 | +16,032.28 |
| 10:05:26 → 10:09:23 | 25,300 PE | 137.60 → 123.25 | 139.50 / 123.70 | 10:06:00 | 280.16 | −11,473.16 |
| 10:14:54 → 10:15:59 | 25,300 PE | 113.05 → 98.30 | 110.80 / 98.60 | 10:14:59 | 265.33 | −13,687.83 |
| 10:19:47 → 11:09:41 | 25,250 CE | 137.35 → 173.20 | 192.30 / 130.05 | 10:51:48 | 303.61 | +22,998.89 |

**Booked total at the cutoff was +₹13,870.18.** The 10:14:54 buy at ₹113.05 was above even the highest sampled rule premium of ₹110.80. This is why mixing account fills and the rule's sampled price path can be misleading. The rule starts its peak at its own entry price. The samples do not establish that a particular price was executable for the whole order.

The old gateway snapshot had peak points and omitted both worst points and time of peak. The saved paper records contained them. The isolated ledger uses the two verified extra fields from the saved records exactly as the updated publication will. [The publication change](../apex/engine_main.py) adds only those existing two values per closed row, at most 25 rows. It requires a normal engine launch. No new calculation was introduced in the tick handler. There is no recorded low timestamp in that projection.

### Daily support and resistance

At 11:53:14 the observer had 16,379 eligible readings. Highest **+68.00 at 11:44:32.496** with spot **25,325.60** and futures **25,360.00**. Lowest **−51.45 at 11:10:45.768** with spot **25,346.00** and futures **25,392.00**. These are signed Nifty-direction readings in the requested 09:15–15:00 window. They are separate from the 25,250 CALL's chart high +54 and low −8 visible in the supplied image. The screenshot does not establish those two trade-score times.

## Verification and remaining uncertainty

- The saved browser range is keyed by instrument, source book and exact fill time. A bounded store keeps up to 48 recorded purchases. A legacy chart can contribute only when the receipt, precise fill and stored trade identity match. A fresh browser or missing local history cannot recover all past score times. The isolated browser correctly reports no saved score for earlier trades.
- [Card tests](../tests/live_card_25dec.cjs) cover 57 cases, including a warm-up extreme, paused data, the same strike bought again, book isolation, sale/closure, stale odds, a genuine 0%, and expiring stock events. [Trade-view tests](../tests/trade_view_25dec.cjs) cover 16 cases. [Ledger](../tests/trade_history219.cjs) and [stock event](../tests/live_events_219.cjs) tests check display semantics.
- The other passing Node suites were live_view_25dec, stocks_queue_25dec, ideas184_accounts, mend_page2_25dec, sold_receipt_25dec, mends_28dec and health_card_25dec. Two older page tests needed their timer and reconnect harnesses updated. The first new storage check exposed a cross-book legacy restore, corrected before the final run.
- [Offline layout test](../tests/live_ui219.cjs) uses Playwright, an isolated Chromium profile and no network calls. It checked 1,920, 1,366, 1,101, 860 and 390 pixel widths, a keyboard-accessible tile, the ledger disclosure and a sale returning to the market. I corrected narrow-screen title and stock-text clipping. The optional ledger check used a temporary local copy of the verified fields and the observer record. No tape or account data is built into that test.
- The front end applies on a page reload. I did not reload the owner's live tab or restart any running service. A real held-position update and subsequent sale in the newly loaded UI remain unverified. Neither a browser fixture nor this ledger snapshot proves live latency or zero dropped ticks.

Primary code paths are [trade and quotes](../apex/static/app.js), [card](../apex/static/live-card.js), [score trail](../apex/static/score-trail.js), [readings](../apex/static/insights.js), [constituents](../apex/static/insight-stocks.js), [header](../apex/static/quotes.css) and [ledger](../apex/static/trade-history.css). The request register is [Doc 218](218_LIVE_UI_ISSUE_REGISTER_28DEC.md).
