# 252 · Why the LIVE amount lagged and what the system is learning

1 January 2027 · IST · Local working tree · Dashboard and gateway repair

[Saved paper observations](evidence252/session.json) · [Read-only counting script](evidence252/session.py) · [Browser and gateway measurements](evidence252/browser.json) · [Earlier accounting review](251_DOC250_VERIFICATION_AND_REPAIRS_01JAN.md)

## What failed

The earlier speed test checked the small NOW price. The much larger IF SOLD · AFTER FEES number answers a different question. It needs the bids and quantities that would cover the entire holding, the booked purchase debit and the estimated selling charges. The fast message could tell the browser that a bid had changed, but it carried no deeper bids to replace the old valuation. The panel then had to wait for a slower publication or display the last valid estimate. The ordinary engine state interval is about half a second, with separate event updates. Observer work and market data age can add more time.

A second delay happened inside the browser. In the earlier comparison Chromium attributed 165 ms and 118 ms of forced layout to the visibility check in dashboard-health.js on the old page. Checking all the boxes before the price frame could hold up presentation. A separate development run took about 362 ms to reach one animation callback. There is no trace proving the entire delay in that run came from layout.

## What 1 January actually recorded

The recorder held 2,955 observations across three purchases. **1,657 (56.1%)** had a full estimate in heldExit.netRs. Of the other 1,298, the matching prices row said “Depth missing, stale or changed” in 1,289. For priced observations, the older of the quote and depth at publication was 1.124 seconds old at the median, 1.623 at p95 and 2.886 at the maximum.

| Entry | Option | Units | Priced / observed | Longest gap | Highest saved after-fee estimate | Booked paper net | Buy / sell |
|---|---|---:|---:|---:|---:|---:|---|
| 09:33:10 | 25150 CE | 650 | 525 / 941 | 9.039 s | +₹19,378.21 | +₹20,773.02 | touch / touch |
| 10:08:21 | 25250 CE | 845 | 117 / 199 | 7.214 s | +₹21,131.13 | +₹7,491.12 | sweep / sweep |
| 14:18:24 | 25300 PE | 1,105 | 1,015 / 1,815 | 8.943 s | +₹7,040.02 | −₹7,589.33 | touch / sweep |

The gap is the interval between priced observations including either trade boundary. These are saved observer samples. They cannot establish which numbers were on the screen, how long the tab froze, or whether an exchange tick was lost. A touch uses a best-price assumption. A sweep uses the visible levels. The first trade's booked result even exceeds the highest sampled estimate. The peaks cannot be added to booked profit or treated as guaranteed exits. The paper day closed at **+₹20,674.81** after modeled charges.

Recount with `py -3.13 -B docs/evidence252/session.py` on the machine holding the two 1 January journals. This only groups and counts saved rows. The journals remain local.

## Change in the working tree

| Component | Behavior |
|---|---|
| [Gateway](../apex/gateway.py) | The existing dashboard socket can select one held row by registry version and instrument ID. For a changed held row the gateway copies up to five bid and ask levels and independent quote and depth times from the same verified private copy. No second read of the shared row, polling loop, feed subscription or engine task. |
| [Tick handler](../apex/static/app.js) | Bind on registry and position changes, clear after exit and process the held row first. Keep the true quote time on a depth-only change. Apply the latest bid size before pricing the position. |
| [Valuation](../apex/static/insight-research.js) and [freshness checks](../apex/static/insight-model.js) | Verify the purchase, clocks, quote, ordered depth and full quantity. Reuse the existing fee, debit and bid-walk calculation. A changed or diminished top cannot borrow obsolete deeper size. A clock correction is limited to the millisecond rounding boundary between browser and packet time. It cannot turn a post-sample book into a qualifying bid. |
| [Insight bridge](../apex/static/insights.js) and [LIVE card](../apex/static/live-card.js) | Write the large amount, matching sale tile, mark and giveback directly for the displayed purchase. Keep a queued refresh from restoring an older amount. A missing full bid leaves a dated LAST BID if one exists. Before the first full bid, the estimate is unknown. Last-price P&L includes the booked purchase cost and excludes selling fees. |
| [Browser health](../apex/static/dashboard-health.js) | Defer held-panel layout checks to a task after the frame callback. Track the visible purchase's updates, full bids, dated bids, price-only updates, maximum gateway sample to text update and oldest input used for a live bid. |

**Reading the screen.** An LTP change by itself can change the last-price figure while the large amount holds steady. Conversely, in a 520-unit test the last trade stayed at ₹107.10 and the first 130 units stayed bid at ₹107. A ₹1 drop on the next 390 units took the headline from +₹3,072 to +₹2,683 after charges. High and low capture uses accepted held observations and the panel repaints them by frame. Probabilities, scores and account state retain their own source times. No price tick makes them newer.

## What was tested

[Browser test](../tests/live_money252.cjs) · [Gateway tests](../tests/test_gateway252.py) · [Regression entry point](../tests/test_live_price236.py)

Offline Chromium used generated quotes, a simulated socket and the real application scripts. The comparison substitutes the seven affected front-end files from Git `19acc0ff` for the baseline. Both pages received the same test design with the held row last. The small price tile was correct at the next frame on 80/80 baseline cases. The new test also reads the headline, basis label and sale tile in the message handler and checks the next frame after competing refreshes.

| Options | Correct immediately, old → updated | Updated headline at next frame | Handler to headline median / p95 / max | Dispatch to next animation callback median / p95 / max |
|---|---|---|---|---|
| 8 | 0/40 → 40/40 | 40/40 | 0.5 / 1.1 / 4.9 ms | 11.2 / 16.7 / 32.9 ms |
| 150 | 0/40 → 40/40 | 40/40 | 0.7 / 1.2 / 4.9 ms | 10.6 / 18.7 / 22.4 ms |

The earlier passing comparison had headline maxima of 8.5 and 7.9 ms. The final page-wide trace still includes long frames up to 446.5 ms around initialization. The 80 targeted updates exclude startup and measure text assignment and callback timing. Neither captures pixels reaching a monitor, broker delay or operating-system scheduling under market load. All 80 passed without a detected rollback. Checks also covered stale, malformed, partial, future, unrelated and pre-purchase depth, a blackout, exit, re-entry, unchanged bids and deeper levels moving alone.

The isolated gateway test alternated the existing pump with and without the opt-in field for 400 measured pairs at each width after 40 warmups. It used the private numeric table and JSON sink in test_gateway252. All 800 pairs retained the original fields and rows. Median time including serialization and test decoding rose from 0.1191 to 0.1706 ms at 8 rows and 0.9183 to 0.9848 ms at 150. Additional data was 208 and 210 bytes in these cases. This is a small measurable cost in the gateway. There is no measured live engine latency or no-loss guarantee here.

The final run passed 97 tests across 14 Python modules, including the actual amount test, plus 11 standalone JavaScript checks. For the focused comparison use `node tests/live_money252.cjs --compare` with local Playwright, Chromium and that Git object. For the current build use `py -3.13 -B -m pytest -q tests/test_gateway252.py tests/test_live_price236.py` and verify the optional browser checks ran.

## Why evolution has stalled

The [registered round](../apex/conductor/rounds.py) compares the all-in Pullback and Opening Range account to five alternatives. PP varies Opening Range exits, P4 adds entry sources, PL tests removing late Opening Range buys, PF tests a profit floor and FD adds counter-move setups. These describe already registered comparisons. No new filter or rule was applied.

**Four of 20 sessions elapsed. Zero qualify toward the required 15.** The local evolution report for 1 January gives the following reasons.

| Session | Reason excluded |
|---|---|
| 29 Dec | A 631.5-second journal gap and about 9.76 minutes of guard blackout. The first valid version stamp was established before the lead account failed coverage. |
| 30 Dec | The stamped code differed from the first day. The engine_main.py source fingerprint had changed. |
| 31 Dec and 1 Jan | Both shared a newer fingerprint, still different from the round's starting stamp. |

[The comparison code](../apex/conductor/evolution_round.py) checks the version before account coverage. A changed fingerprint establishes a difference in the recorded inputs. It does not demonstrate that a specific trade changed. Repeating the latest build alone would still fail the original version check. Sixteen dates remain and the dated report has no next round registered. The [confirmation logic](../apex/conductor/evolution.py) excludes a round with an explicit change of baseline from confirmation. No past session was rewritten or relabeled. Today's gateway and static files fall outside the trading source list.

The six-session paper review in Doc 251 gives PP a ₹23,372.33 lead, with 13 losses apiece on 26 purchases each. Changing exit cash changed some later lot counts. That is evidence to study exits further. It does not demonstrate fewer losses, reproducibility or safe full-size execution.

### The next evidence that matters

1. **Preserve a stable comparison.** A prospective round on one deliberately frozen trading version can produce comparable days. Keep the failed dates in the record. The rules require 15 clean days, 8 days of differing behavior per challenger, six checks, a confirming round and an execution review. Neither the current account nor the baseline was changed here.
2. **Separate silence from blocked trades.** On 1 January the report identified three eligible moments and three fills, zero blocked and zero occupied. It counted 273.5 flat minutes without a recorded eligible trigger inside buying hours. Internal refusals can be invisible. Count pre-filter candidates and rejection reasons before attributing the silence to routing. The failed-break study in Doc 251 is an untested entry hypothesis.
3. **Separate giveback from an obtainable exit.** Check the first full-size bid actually observed at or after a prospectively specified exit condition. Include missing coverage, fees, lost runners and the subsequent all-in cash path. Compare the two givebacks above with days on which early protection would have cut a winner short.
4. **Measure the next visible trade.** Start the updated gateway through the normal launch and reload the dashboard. Expand the LIVE diagnostics and inspect “LIVE price updates in this tab”. A rising dated-bid count with short page delays points to unavailable matching size or freshness. Large page delays with fresh inputs point to delivery or UI work. The gateway samples the latest table, so multiple feed events can share a packet and multiple DOM writes can share a screen refresh.

No trading logic, sizing, feed, subscriptions, routing, live account or trial decisions changed. No historical replay, deployment or live-market test was run.
