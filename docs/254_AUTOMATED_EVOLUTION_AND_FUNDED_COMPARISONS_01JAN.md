# 254 · From observations to funded decisions

1 January 2027 · Engineering handover for independent review

**Result.** The normal detached evidence worker now operates independent, all-in research accounts. The normal after-close review checks their transactions, learns from marked opportunities and freezes a policy for a later comparison. The first scheduled date is 4 January 2027. The production champion, existing eight observer books, Shadow 24, account size, entry hours, order routing, feed and engine are unchanged. No historical replays ran. No candidate has earned a recommendation from market observations in this implementation.

**What the owner will see.** Open **Progress → Evolution**. The six controls are All-in trial, Entry & exit, New setups, Book changes, Regimes and Decision. This panel reads the last published review. A previous-version report will show an availability explanation. It does not fill today's cells from yesterday's positions. The first actual numbers need a new completed session and review. There is no new intraday polling loop.

[Generated dashboard](evidence254/generated-evolution.png) · [Actual recorder and review output on generated inputs](evidence254/generated-payload.png) · [Generated ledger checks](evidence254/generated-ledgers.json) · [Observer timings](evidence254/timing.json) · [Concurrent account stress](evidence254/stress.json)

## 1. Where a new decision comes from

| Improvement | What executes | What can change |
|---|---|---|
| Entry economics | Each eligible event receives its own full-size probe. Later independent bids mark it. | An adequately supported negative cohort can veto that entry for C and D. Stronger estimates rank competing explanations and eligible contracts. |
| Protect open profit | The funded holding's own executable net peak, costs, futures retracement, evidence and short-term variability set an adaptive floor. | B and D can request a sale ahead of the source. A later full bid determines the actual research proceeds. |
| Find unused opportunities | Ten fixed families are checked while the pair is flat. | C and D may enter one additional opportunity when eligible. A subsequent pair signal can be displaced. |
| Improve individual books | Two lead sources and eight observer sources can each start a matched funded control and a one-change variant. | A failed or ineffective test can automatically rotate to another declared rule at a boundary. Existing Shadow 24 rules have a separate after-close review. |
| Adapt to conditions | A trailing futures path classifies the current regime. Local estimates borrow from other regimes within the same family. | The same setup can be treated differently depending on the market. Sparse samples fall back to the family. |
| Compare whole accounts | A plus B, C and D, with a separate A0 timing control. | Capital, conflicts, fees, unfilled decisions and exits all affect what trades remain possible. |
| Qualify and monitor changes | Consecutive independent blocks, version locks, cost and downside hurdles, and a manual adoption watch. | A passing candidate is recommended for owner review. There is no automatic replacement, route change, order or rollback. |

### The closed path

1. [session_evidence.cjs](../apex/session_evidence.cjs) starts the new modules inside the existing Node observer. It reads a previously closed plan once. The primary instance uses the nearby conductor/evolution directory. A secondary port has no access to that policy. A pending recovery cannot authorize it.
2. [learning254.js](../apex/static/learning254.js) receives the current accepted publication, evaluated candidate rows and actual source events. It submits eligible decisions to [accounts254.js](../apex/static/accounts254.js). The existing paper accounts have already observed this publication. No new exchange or engine subscription exists.
3. The worker writes event batches under data/evidence/evolution-YYYY-MM-DD.jsonl. A header fixes settings, build, method and prior policy. Decisions, purchases, sampled outcomes, dispositions, triggers and receipts have session, sequence and observation time. A terminal record closes the accounts. There is no per-tick raw copy.
4. [evolution_learning.py](../apex/conductor/evolution_learning.py) and [challenge254.py](../apex/conductor/challenge254.py) are reached by [evolution.publish](../apex/conductor/evolution.py) through the existing scorecard. They consume receipts and the reconciled official ledger. No strategy or price path is re-executed. The review reconstructs the normalized source fingerprint and checks current settings.
5. The private dated day record includes automation254, its observations, account comparison, branch summaries and plan. The public latest.json contains only the presentation under automation. The dated seal and nightly source witness cover the new review. The next primary worker reads the plan from the dated record for the last published day. The next review compares the header to the prior sealed plan. A discrepancy excludes the session. The worker's method check is compatibility checking, not authentication against an attacker who can replace local files.
6. Every close can update the descriptive estimates. Competition rules stay fixed within a scheduled block. When a candidate is nominated, the same policy continues for confirmation. Otherwise the close at the boundary can freeze new estimates and one proposed change per source. A different trading mark, settings, observer method, review implementation or applied policy cannot silently confirm the previous candidate.

**Concrete forward test.** [test_python_plan_reaches_next_worker_without_changing_pair](../tests/test_learning254.py) generates a consistently negative source cohort on 15 separate days, creates the Python plan and starts the actual worker in a temporary directory. The worker still buys for A0 and B and withholds the source for C and D. The secondary instance, a pending review and a changed method all use the original behavior. The test also restarts the worker against its existing journal and checks that no second portfolio is created. This is evidence that a decision is altered by an earlier result. It establishes no market edge.

## 2. Entry economics, pricing and the meaning of a probability

An independent probe asks how a tradable option performed after a decision. It gets ₹100,000 of hypothetical buying power. The first verified all-in offer within five seconds must be after the signal on both quote and depth clocks. The purchase includes the buy fee. The verifier checks ascending ask levels, whole lots, slice terms and affordability of an additional lot. Cash left because another lot cannot be paid for stays in cash.

The path has 36 scheduled points at five-second intervals after purchase. Each needs a later full bid within three seconds of that horizon. The new verifier walks the saved levels, rechecks ordered timestamps, recalculates the charges in paise and compares net proceeds. A partial ladder, earlier depth, a wrong token or a missing bid cannot be filled from last price. A valid 60-second mark may remain even when 180 seconds are missing.

- The 60- and 180-second numbers are arithmetic averages of the corresponding funded observations. Independent probes can overlap. Summing them as account P&L would be wrong.
- The +5%, +10%, +20%, +30%, −5%, −10% and −15% readings count hits on complete sampled paths. Return is net proceeds less purchase debit, divided by that debit. A path can hit both a loss and a gain threshold. These are observed frequencies. They are neither mutually exclusive nor probabilities of the final sale.
- Stagnation means all sampled net returns were strictly within ±2%. Time to +5% is conditional on reaching it, measured on the five-second grid. A move between marks can be missed.
- The cheaper-entry test reprices the original quantity, including charges, at the 5-, 10- and 15-second offers. All three are required. This measures the availability of a lower offer. No purchase is retroactively moved to the best price.
- A prior 180-second win estimate is scored on the later outcome using mean squared probability error, or Brier score. The return forecast gets mean absolute error in percentage points. Missing forecasts remain unscored.

**What the model uses.** The current close takes compatible clean records from up to 60 recent reviews. It computes a mean per day, then gives each day equal weight. It requires five dates, twelve measured cases and at least 90% priced before fitting a cell. A burst of 1,000 readings from one date cannot satisfy that test.

For a family within a regime with n dates and a usable comparison group, the regime weight is n/(n+8). The remainder comes from the same family's other regimes. The estimate has a screening margin of the larger of 0.25 percentage points and 2.58 times the standard error across daily means. The band covers both raw and pooled means plus that margin. This is a heuristic research band. Serial dependence, repeated monitoring and non-normal returns preclude interpreting it as a guaranteed confidence interval.

A direct skip or prefer classification requires 15 dates, 30 priced cases, complete sampled paths and agreement in both chronological halves. Skipping requires a negative upper band and no observed +20% hit. Preference requires a lower band above 0.25 points. These are conservative research defaults I selected, separate from the champion. The ranked choice also uses available lower bands before a class qualifies for a veto. If evidence is thin the system cannot block a source based solely on that thin cell. A sufficiently measured broader family can still apply when a narrower cell is absent. The present model groups by family and regime. It does not claim a calibrated probability for every individual strike.

## 3. Exits and the problem of giving back a gain

The protective rule watches the full-size executable bid on the held contract. It compares net peak profit with friction estimated at purchase, including fees and spread. A fresh futures segment must have advanced in the option's direction and then retraced. A stale futures interval resets that segment. The underlying book can still mark an independently verified option quote.

- Retracement is the fraction of the favorable futures move surrendered, capped at one.
- Pressure takes the strongest adverse reading or deterioration across the available combined score, flow, structure, weighted stocks and anchor evidence. It does not add all correlated scores as independent votes. OI and seller evidence can enter through the combined score.
- The retained fraction is 0.35 + 0.35 × retracement + 0.15 × pressure. The adaptive floor is the larger of zero and peak net × retained fraction − 0.25 × noise. Noise smooths absolute net changes with a 0.2 update weight.
- Crossing the floor creates an intent. A later full bid must be observed and priced. A decline through the floor can still lose money. The floor is never booked as a fill. Normal source sells and required flattening keep precedence.

The post-close verifier checks the peak and decision quantities, prices, charges, trigger calculation and sale clocks. It can only check supplied event witnesses. It cannot reconstruct every intrasecond state or prove the reported peak was the global tick maximum. The booked runner hurdle uses a realized +20% net outcome relative to purchased premium. The sampled peak-touch statistic is a different measure.

## 4. Finding opportunities during silence

The existing source has priority. No extra entry can begin while it owns a position, has a pending order, or signals ownership. The research books use existing buy and expiry windows. A 180-second repeat guard applies only to the same additional contract study. The champion has no new time wall.

| Family | Observable condition |
|---|---|
| Failed breakout / failed breakdown | Existing failed-break decision from the separate Doc 253 observer, assigned PUT / CALL respectively. Its strict AVWAP and breadth rules are unchanged. |
| Possible writer covering | A covering event from the existing 234 detector with dated OI receipts and supporting market action. Trader identity and intent remain unknown. |
| S/R reversal | Directional structure improves from neutral or negative to at least 20 with a favorable futures move. |
| Offer depletion | Displayed supply at least halves while the offer rises, traded volume covers the earlier queue and futures agree. Cancellations can still occur. |
| Heavyweight acceleration | Quality-weighted stock evidence reaches 25 and improves by 15 with price agreement. |
| Premium expansion | The fresh bid clears the earlier offer by 2% with no opposing futures move. |
| AVWAP confirmation | The full setup flips from unconfirmed to confirmed with a favorable move. A line touch alone is insufficient. |
| Cross-index divergence | Nifty moves at least three favorable points while a fresh Bank Nifty future moves the other way. This is an experiment, not a claim that divergence is favorable. |
| Continuation | Five favorable futures points in an aligned directional regime. |

The seven locally derived patterns use the nearest spot strike, matching token, a roughly ten-second earlier observation, a bid through the earlier ask, increased traded quantity, positive signed buying and positive flow. There is no assumption that all missing variables mean zero. The existing covering and failed-break events retain their own selected strike. The extra layer requires a valid quote, positive flow and an offer-relative spread at most 2%. Same-contract overlaps retain multiple tags and one economic probe. Conflicting directions cannot generate an eligible entry. Idle opportunities suppressed by a busy candidate are still visible as displacements.

Regime uses a trailing minute of sampled futures. Less than five points of absolute travel is quiet. Absolute displacement below half of total travel is two-way. Otherwise the sign gives rising or falling. A break or a stale futures print restarts the history. Incomplete history has its own category.

## 5. Individual source experiments and existing shadow books

The ten sources consist of apex_edge, spot_orb45, raw and coverage-weighted S/R, level, agreement, trap, expansion, continuation and protection. Each starts its own paired control and test on demand. The observed source decision is the input. A delayed first sighting of a pair position or an already pending sale cannot be turned into an attractive fresh entry. Both sides are funded independently and use the same standard research purchase and exit rules, with one change for the test.

The first proposed change is the adaptive exit. The alternative requires positive contemporaneous flow and stock support. The review considers valid funded pairs, requires at least eight changed dates and 90% coverage to judge a difference, removes the best improvement day and checks losses, realized runners and drawdown. A failed test or at least eight valid dates with no net difference can rotate the next experiment. A successful one is retained for independent repetition. Confirmation holds the registered plan fixed. Invalid controls and unresolved accounts stay visible. A source experiment never qualifies itself for deployment.

These are comparisons of two standardized policies acting on source signals. They do not reproduce all native exit logic of each source. The 24 pre-existing native/variant comparisons continue under their existing registered rules. Their separate after-close review uses distinct changed days, the same trading mark and the lead without the best day. The dashboard distinguishes those 24 reviews from the ten new sources. **34 book rows do not mean 34 new live strategies.** There is no automatic rewrite of the 24 engine books or unrestricted parameter search.

## 6. Whole accounts, qualification and adoption

| ID | Role | What may differ |
|---|---|---|
| A | Official all-in paper pair | Existing actual recorded decisions, cash and fills. |
| A0 | Timing control | Observes the purchase and buys again on a later executable quote. A price difference from A is expected. |
| B | Exit challenger | Same observed purchases as A0 with the adaptive sale. |
| C | Entry challenger | Learned source decisions and extra idle entries. |
| D | Combined | Both changes. |

Each starts at ₹100,000 for the session, carries its own realized cash to the next trade and buys the maximum affordable full lots after charges. A0 is an additional control. It does not fund the other accounts. A pair purchase identifies the source after the official entry. Consequently a C or D veto is a prospective decision on the later observation. It does not demonstrate that the feature was available before A's original purchase.

Every released candidate has a reconciliation against A and A0. Additional trades contribute their actual net. Omitted originals contribute the negative of their original net. Shared source trades contribute the difference in net, split into protected sales and other shared sales. These components sum to the measured difference, with changes in cash, quantity, timing and charges included. This is accounting attribution, not independent causal identification.

**Qualification.** Fixed 20-session calendar blocks start 4 January. A missing date consumes a slot. The comparison requires at least 15 clean matching days and at least eight differing days. An incomplete candidate on a matching day fails its test. It must beat both references after charges, have more days ahead than behind, positive net, a sufficient rupee lead, remain ahead excluding the best day and under extra turnover cost, and pass the full-depth and adjusted paired-sign checks. The existing review policy supplies the 25 bp stress and 5% adjusted test threshold. The gate rejects cut or displaced realized runners, a shared non-loser converted to a loss, more losing trades or losing days, larger closed-cash drawdown, or a worse worst day.

One passing candidate is nominated for another full independent block. No competitor can substitute mid-confirmation. Changes of version or registration block confirmation. The earliest scheduled discovery close is 1 February 2027, with 1 March the earliest subsequent confirmation close on the installed calendar. Those dates promise no pass. The adjusted evidence is a safeguard across the three named accounts, not a statistical guarantee over unlimited future searches.

**After approval.** An optional local data/conductor/evolution/adoptions254.json records an actual owner-approved deployment. Its adoptions list contains book, approved (the sealed confirmation date), since (the first deployed date), and version (the new comparison SHA-256). It never executes a deployment. The watcher checks the first twenty scheduled post-change dates against the preceding window. A worse daily loss or drawdown can trigger immediate review. Once sufficient closes exist it also compares net, losses and runners per day. Unmatched approval, coverage and changed versions are flagged. No rollback is executed.

## 7. Evidence for independent challenge

[Verification record, commands and SHA-256 fingerprints](evidence254/verification.json)

- 345 targeted Python regressions passed in the final run. The scope includes 53 new account tests and 31 new learning tests, older round and after-close checks, feed continuity, publication, observer wake and live-price tests. This is a selected suite.
- 16 JavaScript accounting scenarios and 29 learning scenarios passed. The learning suite processed 12,484 generated publications. Some Python tests call the same JavaScript fixtures. These counts must not be added as independent market observations.
- The offline Chromium check passed six new views at twelve widths. The legacy check passed six earlier views at eleven widths. Early iterations found a sticky-header obstruction and a display test issue. The final passes include refresh recovery, keyboard use, escaping, sealed results and the generated recorder-to-review payload.
- The recorded method digest matches the enabled runs in the timing file and the generated ledger file. The manifest contains local byte digests for the implementation, tests and evidence. A different checkout newline convention can change individual file digests.

### Generated economics case

The following prices and events were deliberately constructed to demonstrate a reversal followed by a new opportunity. **None of these amounts are live results, historical performance or a forecast.** The two extra trades differ in size because C and D have different realized balances. Each account uses the available full lots.

| Account | Trades | Losses | Charges | Net |
|---|---:|---:|---:|---:|
| A | 1 | 1 | ₹256.00 | −₹12,199.75 |
| A0 | 1 | 1 | ₹256.05 | −₹12,318.55 |
| B | 1 | 0 | ₹291.31 | +₹6,002.44 |
| C | 2 | 1 | ₹551.99 | +₹13,369.26 |
| D | 2 | 0 | ₹644.64 | +₹37,629.11 |

D minus A0 is ₹49,947.66 in this example. The protected shared sale contributed ₹18,320.99 and the new purchase contributed ₹31,626.67. The mirror itself finished ₹118.80 below A. The Python reviewer independently checks these receipts. The same suite deliberately changes quantities, clocks, fees, bids, fills, peaks, protective thresholds, eligibility, runner outcomes and version identities to verify rejection behavior. The generated path does not establish how often a protection rule will cut a subsequent winner.

### Timing and isolation

The benchmark uses the real observer and temporary journal files, a generated pipe and simulated one-second publication times. Each width uses off, on, on, off order with 232 accepted publications per block. The first ten are excluded from warm figures. The control removes the new learner after startup. The observer step figures exclude its outer journal writes, while whole-worker timings include the simulated pipe and disk work.

| Option rows | Whole worker off, warm p95 range | Whole worker on, warm p95 range | New calculation warm p95 range | Largest warm calculation |
|---|---:|---:|---:|---:|
| 8 | 8.156–10.819 ms | 8.471–10.077 ms | 0.356–0.450 ms | 2.709 ms |
| 150 | 17.890–19.384 ms | 14.164–18.908 ms | 0.513–0.675 ms | 4.155 ms |

All 1,856 generated publications were accepted, 928 with the change enabled. No reported gaps, skips or failures occurred. All eight earlier book snapshots, existing opportunity and decision summaries matched controls. Each enabled run exercised the four observer accounts and two independent source branches at 975 units, plus all 36 path marks. A separate generated stress case exercised 20 and 24 simultaneously funded accounts. Its largest measured account-only step was 7.600 ms. It excludes detection, engine, disk and IPC.

The ranges overlap. Neither improvement nor zero overhead can be inferred from these small runs. The new work uses CPU and event writes in the detached observer, which can contend with other tasks. There are no changes to market subscriptions, tick handling, strategy execution, trading queues or live order logic in this patch. An accepted observer publication can cover many ticks. The benchmark cannot certify live feed completeness, engine latency or broker execution.

### Failure handling and limitations

- The worker rejects duplicate session files and withholds a partial portfolio after restart. It cannot recover an unobserved path. Other observer ledgers retain their existing recovery logic.
- A missing terminal row, broken sequence, wrong method, inconsistent account, bad depth, unpriced close or failed settings check prevents the corresponding claim. An independently valid price study and a failed account can have different eligibility.
- At most 24 independent probes can be open at once. Overflow is recorded and disqualifies coverage. The worker bounds the market history and batch size. The nightly reader caps input bytes, rows and line size. Oversize sections are withheld.
- The forecasts depend on the observed sample, freshness, coverage and price model. A print, signed-flow proxy or OI decline alone cannot identify a specific participant. No claim is made for hidden liquidity, true queue position or an exchange fill.
- No claim of a profitable day, no-loss strategy, confirmed champion improvement or perfectly tick-by-tick performance follows from these tests.

### Reproduction

Run from the repository root in a disposable test environment. The Python tests below use generated cases. Browser checks require local Playwright and a Chromium executable. Scripts use temporary directories. The evidence export writes only to docs/evidence254.

```powershell
py -3.13 -B -m pytest -p no:cacheprovider -q tests/test_learning254.py tests/test_challenge254.py
node tests/learning254.cjs
node tests/accounts254.cjs
py -3.13 -B tests/evidence254.py
node tests/timing254.cjs
node tests/accounts254.cjs --bench
$env:UI_BROWSER_EVO = '1'
node tests/evolution254.cjs
node tests/evolution_223.cjs
```

Independent reviewers should start with the observer's actual accepted state and verify the link to the two original source identities. Check one rejected offer and one funded multi-level execution by hand. Recalculate the three components of the protective floor and try to book a sale at the trigger price. Challenge the release with a missing day, a changed method, a runner cut, an incomplete account and a replacement candidate in confirmation. Inspect both the local seal and the public JSON. The strongest remaining empirical question is whether protected proceeds and additional opportunities outweigh missed runners and all-in displacement under new market conditions.
