# 157 · Reading a live trade

**ApexOptions · 21 December 2026 · Advisory dashboard**

**Current scoring** · [Document 161](161_LIVE_SCORE_AUDIT.md) supersedes the factor coverage and consolidated conflict accounting below and explains the LIVE points table and entry snapshots.

**Coverage update** · [Document 158](158_NIFTY50_AND_AVWAP_COVERAGE.md) describes the additional live candle connection, all 50 members, the dated weights and expanded AVWAPs. The examples and benchmarks below describe the original release.

Open **Panels** in the top bar. Pick **Conductor books** for the holdings behind the current trade or **Market evidence** for the six readings. **Use original view** hides the extension and remembers the preference in this browser. The original position, probability, account, sound and forecast controls remain in place. All-in sizing, trade selection, stops and exits are unchanged.

[Desktop example](../output/design/Apex_Live_Evidence_desktop.png) · [Phone example](../output/design/Apex_Live_Evidence_mobile.png) · [Seven-idea design](../output/pdf/Apex_Seven_Ideas.pdf)

The screenshots use a constructed example. The design PDF describes a broader target. This note records what the dashboard actually measures.

## What the other conductor books are doing

The source is the book behind the account fill. If Breakout gives a call, another book holding any call is **in favour**. A book holding a put is **against**. Flat books are **neutral**, with unfilled orders marked pending. For a put, the comparison reverses. The direction remains tied to the account fill even if Breakout itself closes earlier. A missing book or unresolved position is **unavailable**.

The strip shows current exposure. Two books holding calls can have different entry prices, strikes, expiry risk or exit plans. Agreement says nothing about whether either would initiate the same trade now. Counts cannot increase the six-factor score.

The backend intersects the running conductor members with its day-specific eligible roster, excludes the source, resolves the clock substitution when enabled and deduplicates instances. The reference set for this Summit configuration comprises Leader, Opening range, Pullback, Breakout and the conditional Filler. The four parallel accounts are reported separately. The older agreement panel includes observers and recent activity, so a different count there is expected.

## What to read before acting

When flat, compare the selected option with the opposite ATM contract. Use Call or Put and the strike selector to change focus. The menu spans the available two ITMs, ATM and at most one OTM on the selected side. While holding, the actual contract and quantity take priority. A shift in ATM cannot silently move a holding to another strike. If the contract leaves the published quote band, the grade can disappear.

Read the largest objection alongside the largest source of support. The headline gives a signed balance and evidence coverage. Expand each factor for observed quantities, confirmation steps, time windows and limitations. **Side Watch → Anchor confirmations & nearby levels** reuses the selected side. A high score is a description of these inputs. No probability of making money, achieving 20–30% or securing a particular fill has been established.

| Reading | Budget | What contributes | What remains uncertain |
|---|---:|---|---|
| AVWAP | 15 | Option location relative to previous-session anchors, the opposing 15-minute sample, an ordered 5-minute touch and recovery, then 1-minute extension | One-second samples can miss intrasecond wicks. A substitute or different held strike reduces coverage and leaves confirmation pending. |
| Nifty stocks | 20 | Matched cash returns over one minute, capped at ±0.10% per stock before applying Nifty weights | The new observer covers a dated basket of 50. The original primary-only fallback has 61.36% across 14 names. Stale names further reduce coverage. The 5- and 15-minute views, close comparison and sector totals add context only. |
| Order flow | 30 | Changes in quantity and order-count imbalance over about 10 seconds, confirmed by bid and midpoint movement | A posted order can be cancelled. These observations cannot identify a person or prove an execution. Target, opposite side and futures carry 55%, 20% and 25% of this budget. |
| Open interest | 12 | Net relative changes on at least three matched CE/PE strike pairs around the selected strike across distinct accepted chain receipts | Updates are intermittent. Changes may reflect rolls, new positions or closing activity. The direction assigned to relative changes is a hypothesis. |
| Support & resistance | 15 | Independent futures tests, reaction count, travel, delay, distance and decay. Strength on each side is compared over time. | Requires observed reactions on both sides in this tab. Option AVWAP and OI zones receive no second vote here. |
| Seller pressure | 8 | Roughly 60-second wing IV changes after subtracting the common ATM move and allowing for spread uncertainty. Relative stress is compared for a hypothetical short strangle and an iron condor. | Holdings and forced exits are unobservable. Missing protective wings halve the quality. Opposite conclusions cancel. This is a limited scenario model. |

Swing anchors on the watched option pair use up to 45 completed minutes, two confirming minutes to the right, prominence, subsequent displacement, volume and age. They provide context alongside the current session average and nearby strikes. The new observer adds futures swings and up to three session anchors when matching history exists. The previous-session confirmation still requires the existing nightly figures for the matching contract and expiry.

## How a mixed reading stays mixed

Each source has one slot. Its contribution equals budget × quality × signed reading / 100. A missing input contributes no points and leaves its budget unallocated. No copy of the book vote, sister-index move or result is added. Economically related inputs can still be correlated. These weights have no profitability calibration.

Let P be the sum of positive contributions, N the magnitude of negative contributions and C the sum of budget × quality. The balance is P − N. The displayed range extends by 100 − C in each direction. This is a worst-case missing-data range. Conflict equals twice the smaller side divided by P + N when activity exists.

- Below 75 covered points the score is withheld. A fresh target queue response and bid large enough for the full quantity are also essential. Quote and depth must agree on price within ₹0.011 and the smaller of their visible best-bid quantities must cover the trade. A visible quantity gives no execution guarantee.
- When gross evidence reaches 30 points and conflict reaches 50%, mark the reading mixed. Keep it mixed if a missing component could produce that conflict or the chart sequence remains pending.
- A directional grade requires the entire range to reach +35 or higher, or −35 or lower. Exact comparisons use unrounded inputs.
- In the synthetic all-input case with the configured stock coverage, 87.772 points were covered. With no anchor at all, even maximum coverage from the other sources reaches only 74.272. A blank score in that case is intentional. Individual readings remain inspectable.

## Review without hindsight

Each live browser tab retains a short rolling set of contract observations while flat. The account trigger must have a matching contract observation at or before its time, no more than 1.25 seconds earlier. The browser pins that prior observation when a matching trade is reported. This approximates conditions at the decision instant. Candidate size is an all-in estimate from the ask, available paper capital and configured lot size. The held view uses actual quantity. The two may differ.

An entry record preserves the estimate, timestamp, grade, commentary and factor contributions. Changes in coverage are separated from movement in the remaining factors. Gross paper results appear separately after close. A later loss cannot rewrite a supportive observation, and a profitable reversal cannot repair an unsupported one. Recovery adjustments are excluded.

The session journal retains up to 32 records in browser session storage per live day and account, with memory fallback. The UI can match the current position and the 25 recent trades published by the engine. Opening a new tab mid-trade, losing an update or missing the trigger window can leave the entry unavailable. Reconnects, stale data, blackouts, expiry changes and completed positions invalidate candidate history. A current grade never substitutes for a missing entry reading. The feature does not persist a complete research tape.

## Integration and verification

- `apex/engine/alignment.py` and `apex/engine/dashboard_evidence.py` add the bounded comparison, quote/depth and freshness metadata to the existing state publication. The original release used only the existing state and Side Watch poll. Document 158 added a separate observer to the live feed startup.
- `apex/engine/sidewatch_samples.py` runs in the existing minute worker. The original Side Watch decision remains separate. `apex/static/insight-*.js` calculate the six readings and journal in the browser. `insights.js` and `insights.css` handle display and the panel menu.
- State publication stalls suppress directional readings even if the gateway still sends healthy process heartbeats. Closed reviews remain separate. The next normal engine start loads the additional server fields. Reload the dashboard to load the static files. No running engine was restarted for this work.
- A local microbenchmark of the additional quote helper alone, using 10 options, 23 cash rows and one future, measured a median batch mean of 0.405 ms over five batches of 250 and about 2 KB extra JSON for that example. This omits networking, scheduling, the other panels and a real market burst. Zero latency impact and zero missed ticks have not been established.
- Synthetic checks covered the six-source arithmetic, opposing sides, quote depth, stale clocks, aliases, missing members, late tabs, repeated contracts, closed results, and the interaction between all four paper accounts. Chrome comparisons covered 17 widths from 320 to 1920 pixels against the pre-change UI. Original position and account dimensions matched, with up to one pixel change in the measured header height. The checks use local fixtures, no recorded sessions. No profitability comparison was run.

### Verification results

The 76 Python checks passed, including the four-account synthetic integration and existing dashboard tests. The JavaScript checks compared 1,476 scoring cases with the design, exercised 2,500 futures observations and ran 3,640 stock-window evaluations. The browser checks included a loss after a supportive entry, a switch to a put, a gap, a hidden original-view extension, and healthy process heartbeats with no fresh state. In one run across 91 constructed flat snapshots, the browser update took 0.7 ms at the median and 2.1 ms at the 95th percentile. This measures synchronous panel work only. Browser layout and paint, feed load and end-to-end timing are separate.

### Reproduce with synthetic inputs only

Use the project's Python environment and Node with Playwright and Chrome available. Use a new scratch directory for the generated test fixture. The optional `before` directory inside it may contain a pre-change copy of dashboard static files for layout comparison.

```powershell
py -3.13 -B -m pytest -p no:cacheprovider -q tests/test_dashboard_evidence.py tests/test_live_alignment.py tests/test_sidewatch_16dec.py tests/test_sidewatch_samples.py tests/test_summit_live_21dec.py tests/test_ui_layout.py
node research/design157/live_levels.cjs
node research/design157/live_stocks.cjs
node research/design157/live_flows.cjs
node research/design157/live_model.cjs
$fixture = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ("apex-evidence-" + [guid]::NewGuid()))
py -3.13 -B research/audits/doc152/ui_probe.py $fixture.FullName --with-history
node research/design157/live_ui.cjs $fixture.FullName
node research/audits/doc152/view.cjs $fixture.FullName original-ui-check
```
